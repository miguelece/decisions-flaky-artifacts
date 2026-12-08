"""Score and compare every model on ReproFlake's four-way task.

Inputs (all saved; nothing is retrained or re-queried):
* trained models, 3 seeds x 4 folds: `results/runs/<run>/fold<k>_seed<s>/predictions_{val,test}.jsonl` (logits in
  `REPROFLAKE_CATEGORIES` order; Kev's rows come from `scripts/kev_run_4bit.py` in the same format);
* hosted zero-shot models (`scripts/reproflake_zeroshot.py`): `results/reproflake/zeroshot/main/<model>.jsonl` (probabilities; logits = log p, clipped below
  per model as ADR 0002's hosted-model amendment: 1e-6 for Clef and Clef-flash, 0.005 for Jev);
* baselines (`scripts/reproflake_baselines.py`): `results/reproflake/baselines/predictions_length.csv` and the floors in `results/reproflake/baselines/baselines.json`.

Per (model, seed), the four test folds pooled (each test once), raw and BCTS. BCTS is refitted per fold on that
fold's validation ids only, with `fix_absent=True`: a class with no validation test keeps bias 0 (NIO in fold 1;
2026-10-26). Hosted models are reported after BCTS; their raw numbers go to the appendix table.

Metrics: four-way macro-F1 (pooled), accuracy, per-category AUPRC (base rate beside it), multi-class Brier skill
(reference: a constant forecast at the fold's training shares), resolution (sum over classes of the one-vs-rest
Murphy resolution), class-wise ECE, and an ID/OD/TD column (macro-F1 on the ID, OD and TD tests, argmax over
their three probabilities; 2026-10-20). NIO is flagged: fold 1 tests 100 of its 105 tests with 5 in training.

Comparisons: paired bootstrap clustered by project (1,000 resamples, 95%) of macro-F1, four-way and ID/OD/TD,
model minus length-only and model minus the better floor (all-ID; the draws at training shares give the same
0.209 four-way). A difference counts only if its interval excludes zero; trained models report k/3 seeds.

Sensitivities: without the 651 tests that overlap IDoFT (`results/reproflake/checks/overlap.json`), and
the three iDoFT-sourced categories only (ID, OD, NIO on iDoFT-sourced tests; argmax over those three columns).
Across datasets: FlakeBench flaky-only macro-F1 and its margin over the better floor (0.181), from
the category tables, `results/category_metrics/`, next to ReproFlake's margin; rankings and margins, not raw numbers.

    python scripts/reproflake_scores.py          # -> results/reproflake/scores/scores.{json,md}
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np
from scipy.special import softmax

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.calibration.posthoc import BiasCorrectedTS
from src.data.datasets import load_reproflake
from src.data.folds import load_folds, project_key
from src.eval.bootstrap import cluster_bootstrap, paired_bootstrap
from src.eval.metrics import brier_decomposition, brier_multiclass, classwise_ece, flaky_only_macro_f1, macro_f1
from src.pipeline import REPROFLAKE_CATEGORIES as CATS

RUNS = ROOT / "results/runs"
HOSTED_DIR = ROOT / "results/reproflake/zeroshot/main"
CHECKS, BASELINES, OUT = ROOT / "results/reproflake/checks", ROOT / "results/reproflake/baselines", ROOT / "results/reproflake/scores"
TRAINED = {"codebert_ce_reproflake": "CodeBERT CE", "codebert_focal_reproflake": "FlakyLens focal",
           "laya512_rlcd_advnone_reproflake": "RLCD Laya-512", "laya512_ce_reproflake": "CE-only Laya-512",
           "kev4b_reproflake": "Kev-4B"}
HOSTED = {"clef": "Clef", "clef-flash": "Clef-flash", "jev": "Jev"}
SEEDS = (42, 43, 44)
# Hosted log-probabilities are clipped below as ADR 0002 "Amendment: hosted models" (scripts/hosted_zeroshot_score.py::CLIP):
# Jev rounds to 0.01, so its 0.00 means below 0.005.
CLIP = {"clef": 1e-6, "clef-flash": 1e-6, "jev": 0.005}
# FlakeBench flaky-only macro-F1, raw / BCTS (the category tables, `results/category_metrics/`; better floor 0.181 there).
FLAKEBENCH = {"Kev-4B": (0.640, 0.500), "Clef": (0.688, 0.490), "Jev": (0.659, 0.531), "Clef-flash": (0.589, 0.401),
              "RLCD Laya-512": (0.411, 0.296), "CE-only Laya-512": (0.398, 0.270), "CodeBERT CE": (0.221, 0.144),
              "FlakyLens focal": (None, None)}
FLAKEBENCH_FLOOR = 0.181


# ---------------------------------------------------------------- data

class Data:
    """The frozen folds' 941 tests in test_id order, with labels, folds, projects, splits and subsets."""

    def __init__(self):
        frozen = load_folds("reproflake")
        recs = {r["test_id"]: r for r in load_reproflake()}
        self.ids = sorted(frozen["fold_of"])
        self.pos = {t: i for i, t in enumerate(self.ids)}
        self.fold = np.array([frozen["fold_of"][t] for t in self.ids])
        self.y_lab = np.array([recs[t]["category"] for t in self.ids], dtype=object)
        self.y = np.array([CATS.index(c) for c in self.y_lab])
        self.groups = np.array([project_key(recs[t]["project"]) for t in self.ids])
        self.source = np.array([recs[t]["source"] for t in self.ids], dtype=object)
        self.val = {k: set(frozen["validation"][str(k)]) for k in range(1, 5)}
        self.train_share = {}
        for k in range(1, 5):
            tr = [i for i, t in enumerate(self.ids) if self.fold[i] != k and t not in self.val[k]]
            self.train_share[k] = np.bincount(self.y[tr], minlength=len(CATS)) / len(tr)
        overlap = set(json.loads((CHECKS / "overlap.json").read_text(encoding="utf-8"))["idoft"]["overlap_ids"])
        self.no_overlap = np.array([t not in overlap for t in self.ids])
        self.idoft_three = np.array([s == "iDoFT" and c != "TD" for s, c in zip(self.source, self.y_lab)])


def _read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def trained_logits(run, seed):
    """{split: {test_id: logits}} over the run's four folds, or None if a fold is missing."""
    out = {"val": {}, "test": {}}
    for k in range(1, 5):
        d = RUNS / run / f"fold{k}_seed{seed}"
        if not (d / "predictions_test.jsonl").exists():
            return None
        for split in ("val", "test"):
            for r in _read_jsonl(d / f"predictions_{split}.jsonl"):
                out[split].setdefault(k, {})[r["test_id"]] = np.asarray(r["logits"], float)
    return out


def hosted_logits(model, data):
    """The same shape from one zero-shot answer file: each answer is a test's for the fold that tests it and a
    validation item for the fold that validates on it."""
    path = HOSTED_DIR / f"{model}.jsonl"
    if not path.exists():
        return None
    z = {r["test_id"]: np.log(np.clip([r["probs"][c] for c in CATS], CLIP[model], None)) for r in _read_jsonl(path)}
    if set(data.ids) - set(z):
        return None
    out = {"val": {}, "test": {}}
    for k in range(1, 5):
        out["test"][k] = {t: z[t] for t, f in zip(data.ids, data.fold) if f == k}
        out["val"][k] = {t: z[t] for t in data.val[k]}
    return out


def probabilities(logits, data):
    """(raw, bcts, bcts params per fold): pooled test probabilities in data.ids order."""
    raw, cal = np.zeros((len(data.ids), len(CATS))), np.zeros((len(data.ids), len(CATS)))
    params = {}
    for k in range(1, 5):
        vt = sorted(logits["val"][k])
        zv = np.stack([logits["val"][k][t] for t in vt])
        yv = np.array([data.y[data.pos[t]] for t in vt])
        tt = sorted(logits["test"][k])
        zt = np.stack([logits["test"][k][t] for t in tt])
        bc = BiasCorrectedTS(fix_absent=True).fit(zv, yv, vt)
        rows = [data.pos[t] for t in tt]
        raw[rows] = softmax(zt, axis=1)
        cal[rows] = bc.apply(zt, tt)
        params[k] = bc.params()
    return raw, cal, params


# ---------------------------------------------------------------- metrics

def f1_four(P, y, idx):
    return macro_f1(y[idx], P[idx].argmax(1), list(range(len(CATS))))["pooled"]


def f1_three(P, y_lab, idx):
    keep = idx[y_lab[idx] != "NIO"]
    return flaky_only_macro_f1(P[keep], y_lab[keep], CATS, nonflaky="NIO")["pooled"] if len(keep) else None


def f1_idoft_three(P, y_lab, idx):
    keep = idx[y_lab[idx] != "TD"]
    return flaky_only_macro_f1(P[keep], y_lab[keep], CATS, nonflaky="TD")["pooled"] if len(keep) else None


def metrics(P, data, idx=None):
    from sklearn.metrics import average_precision_score
    idx = np.arange(len(data.ids)) if idx is None else np.nonzero(idx)[0]
    p, y = P[idx], data.y[idx]
    ref = np.stack([data.train_share[k] for k in data.fold[idx]])
    b, b_ref = brier_multiclass(p, y), brier_multiclass(ref, y)
    au = {c: (float(average_precision_score(y == j, p[:, j])) if 0 < (y == j).sum() < len(y) else None)
          for j, c in enumerate(CATS)}
    return {"n": int(len(idx)), "macro_f1": f1_four(P, data.y, idx), "macro_f1_three_way": f1_three(P, data.y_lab, idx),
            "accuracy": float((p.argmax(1) == y).mean()), "per_category_auprc": au,
            "base_rate": {c: float((y == j).mean()) for j, c in enumerate(CATS)},
            "brier_multiclass": b, "brier_skill": 1 - b / b_ref,
            "resolution": float(sum(brier_decomposition(p[:, j], y == j)["resolution"] for j in range(len(CATS)))),
            "ece_classwise": classwise_ece(p, y)}


def comparisons(P, data, length_P, floor_P):
    out = {}
    for name, stat in (("four_way", lambda Q, i: f1_four(Q, data.y, i)),
                       ("three_way", lambda Q, i: f1_three(Q, data.y_lab, i))):
        for ref, Q in (("length", length_P), ("floor", floor_P)):
            d = paired_bootstrap(lambda i: stat(P, i), lambda i: stat(Q, i), data.groups)
            out[f"{name}_minus_{ref}"] = {k: d[k] for k in ("point", "lo", "hi", "excludes_zero")}
    return out


def baselines(data):
    """Length-only probabilities and the all-ID floor, as probability matrices in data.ids order."""
    L = np.zeros((len(data.ids), len(CATS)))
    with open(BASELINES / "predictions_length.csv", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            L[data.pos[r["test_id"]]] = [float(r[f"p_{c}"]) for c in CATS]
    floor = np.zeros_like(L)
    floor[:, CATS.index("ID")] = 1.0
    return L, floor


def score_model(P_by_seed, data, L, F):
    """{seed: {raw, bcts: metrics + comparisons + sensitivities}} and the seed summary."""
    per_seed = {}
    for seed, (raw, cal, params) in P_by_seed.items():
        per_seed[seed] = {"bcts_params": params}
        for m, P in (("raw", raw), ("bcts", cal)):
            per_seed[seed][m] = {
                "all": metrics(P, data), "comparisons": comparisons(P, data, L, F),
                "without_idoft_overlap": metrics(P, data, data.no_overlap),
                "idoft_three_way_macro_f1": f1_idoft_three(P, data.y_lab, np.nonzero(data.idoft_three)[0])}
    summary = {}
    for m in ("raw", "bcts"):
        s = {}
        for key in ("macro_f1", "macro_f1_three_way", "accuracy", "brier_skill", "resolution", "ece_classwise"):
            v = [per_seed[sd][m]["all"][key] for sd in per_seed]
            s[key] = {"mean": float(np.mean(v)), "sd": float(np.std(v, ddof=1)) if len(v) > 1 else None}
        s["per_category_auprc"] = {c: float(np.mean([per_seed[sd][m]["all"]["per_category_auprc"][c] for sd in per_seed]))
                                   for c in CATS}
        s["k_excluding_zero"] = {c: sum(per_seed[sd][m]["comparisons"][c]["excludes_zero"] and
                                        per_seed[sd][m]["comparisons"][c]["point"] > 0 for sd in per_seed)
                                 for c in next(iter(per_seed.values()))[m]["comparisons"]}
        s["without_idoft_overlap_macro_f1"] = float(np.mean([per_seed[sd][m]["without_idoft_overlap"]["macro_f1"]
                                                             for sd in per_seed]))
        s["idoft_three_way_macro_f1"] = float(np.mean([per_seed[sd][m]["idoft_three_way_macro_f1"] for sd in per_seed]))
        summary[m] = s
    return {"seeds": sorted(per_seed), "per_seed": per_seed, "summary": summary}


def main():
    data = Data()
    L, F = baselines(data)
    out = {"n": len(data.ids), "by_category": {c: int((data.y_lab == c).sum()) for c in CATS},
           "baselines": {"length": metrics(L, data), "floor_all_id": metrics(F, data),
                         "length_without_idoft_overlap": metrics(L, data, data.no_overlap),
                         "floor_without_idoft_overlap": metrics(F, data, data.no_overlap),
                         "length_idoft_three_way": f1_idoft_three(L, data.y_lab, np.nonzero(data.idoft_three)[0]),
                         "floor_idoft_three_way": f1_idoft_three(F, data.y_lab, np.nonzero(data.idoft_three)[0])},
           "subsets": {"without_idoft_overlap": int(data.no_overlap.sum()), "idoft_three_way": int(data.idoft_three.sum())},
           "models": {}, "missing": []}
    for run, name in TRAINED.items():
        P = {}
        for seed in SEEDS:
            lg = trained_logits(run, seed)
            if lg is None:
                out["missing"].append(f"{run} seed {seed}")
                continue
            P[seed] = probabilities(lg, data)
        if P:
            out["models"][name] = {"kind": "fine-tuned", **score_model(P, data, L, F)}
    for model, name in HOSTED.items():
        lg = hosted_logits(model, data)
        if lg is None:
            out["missing"].append(model)
            continue
        out["models"][name] = {"kind": "zero-shot", **score_model({"zero-shot": probabilities(lg, data)}, data, L, F)}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "scores.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8")
    (OUT / "scores.md").write_text(report(out) + "\n", encoding="utf-8")
    print(report(out))


# ---------------------------------------------------------------- report

def _f(x, nd=3):
    return "—" if x is None else f"{x:.{nd}f}"


def _ms(s):
    return _f(s["mean"]) + (f" ± {s['sd']:.3f}" if s.get("sd") is not None else "")


def report(out):
    primary = lambda m: "bcts"
    k = lambda name: len(out["models"][name]["seeds"])
    L = ["# ReproFlake four-way scores", "",
         f"{out['n']} tests (" + ", ".join(f"{c} {n}" for c, n in out["by_category"].items()) + "). NIO: fold 1 tests "
         "100 of 105 with 5 in training. BCTS fitted per fold on validation ids, absent-class bias 0.", ""]
    if out["missing"]:
        L += [f"**Missing (not scored yet):** {', '.join(out['missing'])}", ""]
    L += ["## Main table (BCTS; trained models mean ± SD over seeds)", "",
          "| Model | Macro-F1 four-way | ID/OD/TD | Accuracy | AUPRC ID / OD / NIO / TD | Brier skill | Resolution | "
          "Class-wise ECE | 4-way vs length | 4-way vs floor | 3-way vs length | 3-way vs floor |", "|---" * 12 + "|"]
    for name, m in out["models"].items():
        s = m["summary"][primary(name)]
        au = " / ".join(_f(s["per_category_auprc"][c]) for c in CATS)
        kk = s["k_excluding_zero"]
        cmp = [f"{kk[c]}/{k(name)}" for c in ("four_way_minus_length", "four_way_minus_floor", "three_way_minus_length",
                                               "three_way_minus_floor")]
        if m["kind"] == "zero-shot":
            c0 = m["per_seed"]["zero-shot"]["bcts"]["comparisons"]
            cmp = [f"{c0[c]['point']:+.3f} [{c0[c]['lo']:+.3f}, {c0[c]['hi']:+.3f}]" for c in
                   ("four_way_minus_length", "four_way_minus_floor", "three_way_minus_length", "three_way_minus_floor")]
        L.append(f"| {name} | {_ms(s['macro_f1'])} | {_ms(s['macro_f1_three_way'])} | {_ms(s['accuracy'])} | {au} | "
                 f"{_ms(s['brier_skill'])} | {_f(s['resolution']['mean'], 4)} | {_f(s['ece_classwise']['mean'], 4)} | "
                 + " | ".join(cmp) + " |")
    b = out["baselines"]
    for name, r in (("length-only", b["length"]), ("floor: all ID", b["floor_all_id"])):
        L.append(f"| {name} | {_f(r['macro_f1'])} | {_f(r['macro_f1_three_way'])} | {_f(r['accuracy'])} | "
                 + " / ".join(_f(r["per_category_auprc"][c]) for c in CATS) + f" | {_f(r['brier_skill'])} | "
                 f"{_f(r['resolution'], 4)} | {_f(r['ece_classwise'], 4)} | | | | |")
    L.append("| base rate | | | | " + " / ".join(_f(b["length"]["base_rate"][c]) for c in CATS) + " | | | | | | | |")
    L += ["", "Comparisons: trained models give k/3 seeds whose 95% project-cluster interval excludes zero with the model "
          "ahead; zero-shot models give the difference [95% CI].", "",
          "## Raw (appendix for zero-shot models)", "", "| Model | Macro-F1 four-way | ID/OD/TD | AUPRC ID / OD / NIO / TD |",
          "|---|---|---|---|"]
    for name, m in out["models"].items():
        s = m["summary"]["raw"]
        L.append(f"| {name} | {_ms(s['macro_f1'])} | {_ms(s['macro_f1_three_way'])} | "
                 + " / ".join(_f(s["per_category_auprc"][c]) for c in CATS) + " |")
    L += ["", f"## Sensitivities (BCTS; without IDoFT overlap: {out['subsets']['without_idoft_overlap']} tests; "
          f"iDoFT-sourced ID/OD/NIO: {out['subsets']['idoft_three_way']} tests)", "",
          "| Model | Macro-F1 four-way, all | Without IDoFT-overlap tests | iDoFT-sourced three-way (ID/OD/NIO) |",
          "|---|---|---|---|"]
    for name, m in out["models"].items():
        s = m["summary"]["bcts"]
        L.append(f"| {name} | {_f(s['macro_f1']['mean'])} | {_f(s['without_idoft_overlap_macro_f1'])} | "
                 f"{_f(s['idoft_three_way_macro_f1'])} |")
    L.append(f"| length-only | {_f(b['length']['macro_f1'])} | {_f(b['length_without_idoft_overlap']['macro_f1'])} | "
             f"{_f(b['length_idoft_three_way'])} |")
    L.append(f"| floor: all ID | {_f(b['floor_all_id']['macro_f1'])} | {_f(b['floor_without_idoft_overlap']['macro_f1'])} | "
             f"{_f(b['floor_idoft_three_way'])} |")
    floor = b["floor_all_id"]["macro_f1"]
    L += ["", "## Across datasets (raw; margins over the better floor)", "",
          f"FlakeBench: flaky-only macro-F1 over five categories, floor {FLAKEBENCH_FLOOR} (the category tables, `results/category_metrics/`). "
          f"ReproFlake: four-way macro-F1, floor {floor:.3f}.", "",
          "| Model | FlakeBench (margin) | ReproFlake (margin) | FlakeBench rank | ReproFlake rank |", "|---|---|---|---|---|"]
    rf = {n: m["summary"]["raw"]["macro_f1"]["mean"] for n, m in out["models"].items()}
    fb = {n: FLAKEBENCH[n][0] for n in rf if FLAKEBENCH.get(n, (None,))[0] is not None}
    rank = lambda d: {n: i + 1 for i, n in enumerate(sorted(d, key=lambda x: -d[x]))}
    rfr, fbr = rank({n: rf[n] for n in fb}), rank(fb)
    for n in rf:
        fbv = FLAKEBENCH.get(n, (None,))[0]
        L.append(f"| {n} | {_f(fbv)} ({'—' if fbv is None else f'{fbv - FLAKEBENCH_FLOOR:+.3f}'}) | {_f(rf[n])} "
                 f"({rf[n] - floor:+.3f}) | {fbr.get(n, '—')} | {rfr.get(n, '—')} |")
    return "\n".join(L)


if __name__ == "__main__":
    main()
