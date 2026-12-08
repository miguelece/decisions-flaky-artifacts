"""Calibration as a function of flaky share, on FlakeBench's resampled test sets.

Models (2026-10-19: the two highest FlakeBench detection AUPRCs over all trained models, Kev-4B (three seeds) and
CodeBERT CE, not the pair first planned), trained at the natural mix, seeds 42-44; plus the zero-shot hosted models with
one detection score since 2026-11-01: six-way P(flaky) = 1 - P(non-flaky) for all three (Clef's binary answer was the
earlier choice), calibrated as a binary score (Platt; project decision, 2026-11-02).

Test sets: the resampler's draws (`data/processed/resamples/flakebench.npz`, `scripts/resample_sets.py`):
200 draws per fold and flaky share {1.5, 3, 4.6, 10, 50, 85}%, each the fold's own test count, flaky and non-flaky
tests sampled separately with replacement. At 50% and 85% each fold's ~70 flaky tests repeat 14-25 times per draw.
Draw d of folds 1-4 together is one pooled draw (8,210 tests at the exact share).

Calibration, per fold, fitted on that fold's validation ids only (design: none, TS, BCTS; also none, Platt,
Platt + EM; for a binary head BCTS is Platt, so all four are reported): raw, TS, Platt (binary) or BCTS (six-way),
and Platt / BCTS + EM. EM runs on each fold's draw (its unlabelled scores), from the calibrator's mean validation
prediction, so it is the only method whose probabilities depend on the draw; its estimated prior is reported.
Balanced training: the same two models trained on a balanced subsample of each training fold (`<run>_balanced`; validation stays
at the natural mix) add known-prior correction: raw probabilities reweighted from the 50% training share to the
draw's known share.

Per pooled draw: flaky-only ECE (ECE on the flaky tests alone, `report()["flaky_only"]`), flaky-class ECE over all
tests, Brier skill (reference: the draw's own share), signed gap (mean P(flaky) - share), raw AUPRC. Per share: mean
and the 2.5-97.5 percentile interval over the 200 draws. Robustness (doc, "Prevalence experiments"): a model is
robust if its ECE stays within its 85%-share interval at every share. The deciding ECE is the flaky-class ECE over
all tests (2026-10-19): with draw-independent probabilities (raw, TS, Platt) the ECE on flaky tests alone
cannot move with the share except by resampling noise, so that check is reported only.

    python scripts/prevalence.py           # writes results/prevalence/prevalence.{json,md}
"""
import json
import sys
from pathlib import Path

import numpy as np
from sklearn.metrics import average_precision_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from src.calibration.posthoc import BiasCorrectedTS, make, reweight, saerens_em
from src.data.folds import load_folds
from src.data.resample import RESAMPLE_DIR, load
from src.eval.metrics import brier_skill_score, ece
from src.pipeline import LOADERS, RUNS, class_prior, fold_splits, read_predictions, training_rows
import laya_sweeps as laya_sweeps
import hosted_zeroshot_score as zeroshot

OUT = ROOT / "results" / "prevalence"
RUN_MODELS = {"codebert_ce": "CodeBERT CE", "kev4b": "Kev-4B",
              "codebert_ce_balanced": "CodeBERT CE, balanced", "kev4b_balanced": "Kev-4B, balanced"}
HOSTED = {"clef": ("category", "Clef"), "clef-flash": ("category", "Clef-flash"), "jev": ("category", "Jev")}
SEEDS = (42, 43, 44)
FOLDS = (1, 2, 3, 4)
METHODS = ("raw", "ts", "cal", "cal_em")
METHOD_NAMES = {"raw": "raw", "ts": "TS", "cal": "Platt/BCTS", "cal_em": "Platt/BCTS + EM", "known_prior": "known prior"}
METRICS = ("flaky_only_ece", "ece_flaky_class", "brier_skill", "signed_gap", "auprc")
ROBUST = ("ece_flaky_class", "flaky_only_ece")     # the first decides (2026-10-19); the second is reported


def p_flaky(probs):
    return probs[:, 1] if probs.shape[1] == 2 else 1.0 - probs[:, 0]


def fold_source(zv, yv, val_ids, zt, test_ids, k, train_prior=None):
    """{method: (n, k) test probabilities} for raw / TS / Platt-or-BCTS, the EM source prior, and (balanced runs) the training
    share known-prior correction starts from."""
    cal_name = "platt" if zt.shape[1] == 2 else "bcts"
    out = {}
    for m, name in (("raw", "raw"), ("ts", "ts"), ("cal", cal_name)):
        c = BiasCorrectedTS(fix_absent=True) if name == "bcts" else make(name)   # ADR 0002 fit
        c.fit(zv, yv, val_ids)
        out[m] = c.apply(zt, test_ids)
        if m == "cal":
            source = c._apply(zv).mean(axis=0)
    return {"ids": list(test_ids), "probs": out, "em_source": source, "train_prior": train_prior}


def run_folds(run, seed, by_id, task):
    """Per fold: test ids, calibrated probabilities and EM source prior for a local run."""
    from src.pipeline import target
    out = {}
    for k in FOLDS:
        d = RUNS / run / f"fold{k}_seed{seed}"
        val, test = read_predictions(d / "predictions_val.jsonl"), read_predictions(d / "predictions_test.jsonl")
        zv, zt = np.array([r["logits"] for r in val], float), np.array([r["logits"] for r in test], float)
        yv = np.array([target(by_id[r["test_id"]], task) for r in val])
        prior = None
        if run.endswith("_balanced"):
            cfg = {"train_subsample": "balanced", "seed": seed}
            prior = class_prior(training_rows(cfg, fold_splits(k)["train"], k), task)
        out[k] = fold_source(zv, yv, [r["test_id"] for r in val], zt, [r["test_id"] for r in test], k, prior)
    return out


def hosted_folds(name, question, by_id, folds):
    ans, _ = zeroshot.answers(name, zeroshot.OUT)
    out = {}
    for k in FOLDS:
        val = sorted(folds["validation"][str(k)])
        test = sorted(t for t, f in folds["fold_of"].items() if f == k)
        # The detection score as a binary one (project decision, 2026-11-02): the six-way P(flaky) gets Platt, like a binary head.
        zv = zeroshot.detection_logits(np.array([ans[t, question] for t in val], float), zeroshot.CLIP[name])
        zt = zeroshot.detection_logits(np.array([ans[t, question] for t in test], float), zeroshot.CLIP[name])
        yv = np.array([by_id[t]["label_binary"] for t in val])
        out[k] = fold_source(zv, yv, val, zt, test, k)
    return out


def draw_metrics(p, y):
    flaky = y == 1
    return {"flaky_only_ece": ece(p[flaky], y[flaky]), "ece_flaky_class": ece(p, y),
            "brier_skill": brier_skill_score(p, y), "signed_gap": float(p.mean() - y.mean()),
            "auprc": float(average_precision_score(y, p))}


def score_source(src, labels, drawn, shares):
    """{share: {method: {metric: [per-draw values]}, em_prior: [...]}} over pooled draws."""
    # each fold's draw indexes its sorted test ids; map them to the source's test order
    where = {k: {t: i for i, t in enumerate(src[k]["ids"])} for k in FOLDS}
    pos = {k: np.array([where[k][t] for t in drawn[k][0]]) for k in FOLDS}
    y_of = {k: np.array([labels[t] for t in src[k]["ids"]]) for k in FOLDS}
    out = {}
    for i, share in enumerate(shares):
        known = src[FOLDS[0]]["train_prior"] is not None
        methods = METHODS + (("known_prior",) if known else ())
        vals = {m: {x: [] for x in METRICS} for m in methods}
        em_prior = []
        for d in range(drawn[FOLDS[0]][1].shape[1]):
            idx = {k: pos[k][drawn[k][1][i, d]] for k in FOLDS}
            y = np.concatenate([y_of[k][idx[k]] for k in FOLDS])
            ps = {m: np.concatenate([p_flaky(src[k]["probs"][m][idx[k]]) for k in FOLDS]) for m in ("raw", "ts", "cal")}
            em, pri = [], []
            for k in FOLDS:
                q, prior, _ = saerens_em(src[k]["probs"]["cal"][idx[k]], src[k]["em_source"])
                em.append(p_flaky(q))
                pri.append(1.0 - prior[0] if len(prior) > 2 else prior[1])
            ps["cal_em"] = np.concatenate(em)
            if known:
                ps["known_prior"] = np.concatenate([p_flaky(reweight(src[k]["probs"]["raw"][idx[k]], src[k]["train_prior"],
                                                                     [1.0 - share, share])) for k in FOLDS])
            em_prior.append(float(np.mean(pri)))
            for m in methods:
                for x, v in draw_metrics(ps[m], y).items():
                    vals[m][x].append(v)
        out[share] = {"methods": vals, "em_prior": em_prior}
    return out


def interval(v):
    v = np.asarray(v, float)
    return {"mean": float(v.mean()), "lo": float(np.percentile(v, 2.5)), "hi": float(np.percentile(v, 97.5))}


def summarise(scored, shares):
    top = max(shares)
    summ = {str(s): {"methods": {m: {x: interval(v) for x, v in d.items()} for m, d in scored[s]["methods"].items()},
                     "em_prior": interval(scored[s]["em_prior"])} for s in shares}
    robust = {}
    for m in summ[str(top)]["methods"]:
        robust[m] = {}
        for x in ROBUST:
            ref = summ[str(top)]["methods"][m][x]
            outside = [s for s in shares if not ref["lo"] <= summ[str(s)]["methods"][m][x]["mean"] <= ref["hi"]]
            robust[m][x] = {"robust": not outside, "shares_outside": outside}
    return {"per_share": summ, "robust": robust}


def main(run_models=RUN_MODELS, hosted=HOSTED, seeds=SEEDS, out_dir=OUT, drawn=None):
    rows = LOADERS["flakebench"]()
    by_id = {r["test_id"]: r for r in rows}
    labels = {t: r["label_binary"] for t, r in by_id.items()}
    shares, drawn = drawn or load(ROOT / RESAMPLE_DIR / "flakebench.npz")
    out = {"shares": list(shares), "n_draws": int(drawn[1][1].shape[1]), "models": {}, "missing": []}
    for run, label in run_models.items():
        for seed in seeds:
            if not laya_sweeps.complete(run, seed):
                out["missing"].append(f"{run} seed {seed}")
                continue
            src = run_folds(run, seed, by_id, "binary")
            out["models"].setdefault(run, {"label": label, "kind": "trained", "per_seed": {}})
            out["models"][run]["per_seed"][str(seed)] = summarise(score_source(src, labels, drawn, shares), shares)
    folds = load_folds("flakebench")
    for name, (question, label) in hosted.items():
        src = hosted_folds(name, question, by_id, folds)
        out["models"][name] = {"label": label, "kind": "zero-shot", "question": question,
                               "per_seed": {"zero-shot": summarise(score_source(src, labels, drawn, shares), shares)}}
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    (Path(out_dir) / "prevalence.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    lines = md_lines(out)
    (Path(out_dir) / "prevalence.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return out


def _over_seeds(m, share, method, metric):
    v = [s["per_share"][share]["methods"][method][metric]["mean"] for s in m["per_seed"].values()]
    return f"{np.mean(v):.3f}" if len(v) == 1 else f"{np.mean(v):.3f} ± {np.std(v, ddof=1):.3f}"


def _methods(m):
    return list(next(iter(m["per_seed"].values()))["robust"])


def md_lines(out):
    shares = [str(s) for s in out["shares"]]
    head = "| Model | Method | " + " | ".join(f"{100 * float(s):g}%" for s in shares) + " |"
    sep = "|---|---|" + "---|" * len(shares)
    lines = ["# Calibration vs flaky share (natural-mix and balanced training)", "",
             f"FlakeBench folds 1-4, {out['n_draws']} pooled resampled draws per share (each fold's own test count; at "
             "50% and 85% each fold's ~70 flaky tests repeat 14-25 times per draw). Calibration fitted per fold on "
             "validation ids only; EM on each fold's draw. Mean over draws; trained models: mean ± SD over seeds.", ""]
    if out["missing"]:
        lines += [f"Not scored (unfinished): {', '.join(out['missing'])}.", ""]
    for metric, title in (("ece_flaky_class", "Flaky-class ECE, all tests (the robustness metric)"),
                          ("flaky_only_ece", "Flaky-only ECE (flaky tests alone; reported only)"),
                          ("brier_skill", "Brier skill"),
                          ("signed_gap", "Signed gap: mean P(flaky) − share")):
        lines += [f"## {title}", "", head, sep]
        for m in out["models"].values():
            for method in _methods(m):
                lines.append(f"| {m['label']} | {METHOD_NAMES[method]} | "
                             + " | ".join(_over_seeds(m, s, method, metric) for s in shares) + " |")
        lines.append("")
    lines += ["## EM estimated prior (Platt/BCTS + EM)", "", head.replace("| Method ", ""), "|---|" + "---|" * len(shares)]
    for m in out["models"].values():
        v = {s: [p["per_share"][s]["em_prior"]["mean"] for p in m["per_seed"].values()] for s in shares}
        lines.append(f"| {m['label']} | " + " | ".join(f"{np.mean(v[s]):.4f}" for s in shares) + " |")
    lines += ["", "## Robust to prevalence (mean at every share inside the 85%-share draw interval; seeds robust)", "",
              "| Model | Method | Flaky-class ECE, all tests (verdict) | Flaky-only ECE (reported only) |",
              "|---|---|---|---|"]
    for m in out["models"].values():
        n = len(m["per_seed"])
        for method in _methods(m):
            cells = [f"{sum(p['robust'][method][x]['robust'] for p in m['per_seed'].values())}/{n}" for x in ROBUST]
            lines.append(f"| {m['label']} | {METHOD_NAMES[method]} | {cells[0]} | {cells[1]} |")
    return lines + [""]


if __name__ == "__main__":
    main()
