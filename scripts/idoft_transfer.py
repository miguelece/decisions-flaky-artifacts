"""IDoFT-trained models scored on FlakeBench, before and after prior correction.

Every `_xfb` run (an IDoFT fold model) also scored all 8,210 FlakeBench tests (`predictions_extra_flakebench.jsonl`).
For each fold model and transfer test set, the calibrations of the run's config are fitted on that fold's IDoFT
validation ids only (`src/pipeline.py::calibrate`): raw, TS, Platt, known prior (the training share, or uniform for
a class-weighted loss, reweighted to the evaluated set's flaky share) and Platt + EM (Saerens EM from Platt's
validation prior; the estimated FlakeBench prior is reported). IDoFT is about 85% flaky and FlakeBench about 3%:
class mix and projects change together, and no column here separates the two.

Test sets (2026-10-16), from `scripts/overlap.py`:

* primary: FlakeBench tests in repositories IDoFT does not have, minus any test whose model input equals an
  IDoFT test's;
* all: all 8,210 tests;
* no_identical: all tests minus those whose model input equals an IDoFT test's (192).

Pooling (2026-10-19): the four fold models of a seed score the same tests, so every metric is computed per
fold model and averaged over the four; across seeds, mean, SD (ddof 1), min and max. On the primary set the
fold-mean raw AUPRC and each method's fold-mean Brier skill get a 95% project-cluster interval (one resample
applies to all four fold models). The JSON holds every method's AUPRC; the tables show raw AUPRC.

Reference rows (reported only, no tests; 2026-10-19): the in-domain FlakeBench models' out-of-fold raw
AUPRC and Platt Brier skill on the same tests (the three-seed runs), and the length-only and length + surface features
baselines. In-domain and transfer models differ in training data, so the two are not compared by a test.

    python scripts/idoft_transfer.py             # writes results/idoft_transfer/transfer.{json,md}
"""
import json
import sys
from pathlib import Path

import numpy as np
from sklearn.metrics import average_precision_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from src.data.folds import project_key
from src.eval.bootstrap import cluster_bootstrap
from src.eval.metrics import binary_metrics, brier_skill_score
from src.pipeline import RUNS, baseline_predictions, calibrate, extra_test_rows, fold_splits, load_config
import laya_sweeps
from kev_metrics import RUN_CONFIG as KEV_RUNS, aligned_logits, kev_config
from overlap import overlap, repo_key

OUT = ROOT / "results" / "idoft_transfer"
# {transfer run: (label, in-domain FlakeBench run or None)}
MODELS = {"codebert_ce_idoft_xfb": ("CodeBERT CE", "codebert_ce"),
          "codebert_focal_idoft_xfb": ("FlakyLens (CodeBERT, focal)", None),
          "laya512_rlcd_advnone_idoft_xfb": ("Laya-512 RLCD", "laya512_rlcd_advnone"),
          "laya512_ce_idoft_xfb": ("Laya-512 CE-only", "laya512_ce"),
          "kev4b_idoft_xfb": ("Kev-4B", "kev4b")}
SEEDS = (42, 43, 44)
FOLDS = (1, 2, 3, 4)
SETS = ("primary", "all", "no_identical")
METHODS = ("raw", "ts", "platt", "known_prior", "platt_em")
KEYS = ("auprc", "brier_skill", "brier_resolution", "brier_reliability", "ece_flaky_class", "signed_gap_flaky_class",
        "mcc")
SET_TITLES = {"primary": "Primary: repositories IDoFT does not have, identical-input tests removed",
              "all": "Sensitivity: all FlakeBench tests", "no_identical": "Sensitivity: identical-input tests removed"}
METHOD_NAMES = {"raw": "raw", "ts": "TS", "platt": "Platt", "known_prior": "known prior", "platt_em": "Platt + EM"}


def transfer_sets(fb, idoft):
    """{set name: FlakeBench rows}, in `fb` order."""
    ov = overlap(fb, idoft)
    shared = set(ov["projects"]["shared"])
    same_input = {h["test_id"] for h in ov["identical_code"]["tests"]}
    return {"primary": [r for r in fb if repo_key(r) not in shared and r["test_id"] not in same_input],
            "all": list(fb),
            "no_identical": [r for r in fb if r["test_id"] not in same_input]}


def run_config(run, seed):
    if run in KEV_RUNS:
        return kev_config(run, seed)
    return {**load_config(ROOT / "configs" / f"{run}.yaml"), "seed": seed}


def complete(run, seed):
    """All four fold models finished (metrics.json is written last) and scored FlakeBench."""
    return all((RUNS / run / f"fold{k}_seed{seed}" / f).exists() for k in FOLDS
               for f in ("metrics.json", "predictions_extra_flakebench.jsonl"))


def fold_probs(run, seed, fold, fb, sets):
    """{set: ({method: P(flaky)}, calibration info)} for one fold model; calibration fitted on IDoFT validation."""
    cfg = run_config(run, seed)
    d = RUNS / run / f"fold{fold}_seed{seed}"
    s = fold_splits(fold, "idoft")
    zv = aligned_logits(d / "predictions_val.jsonl", s["val"], "binary")
    ze = aligned_logits(d / "predictions_extra_flakebench.jsonl", fb, "binary")
    pos = {r["test_id"]: i for i, r in enumerate(fb)}
    out = {}
    for name, rows in sets.items():
        probs, info = calibrate(cfg, s["val"], zv, rows, ze[[pos[r["test_id"]] for r in rows]], s["train"])
        out[name] = ({m: probs[m][:, 1] for m in METHODS}, info)
    return out


def _fold_mean_ci(stat, ps, y, groups, n_resamples):
    b = cluster_bootstrap(lambda i: float(np.mean([stat(p[i], y[i]) for p in ps])), groups, n_resamples=n_resamples)
    return [b["lo"], b["hi"]]


def _auprc(p, y):
    return average_precision_score(y, p) if 0 < y.sum() < len(y) else None


def score_seed(run, seed, fb, sets, n_resamples=1000):
    folds = [fold_probs(run, seed, k, fb, sets) for k in FOLDS]
    res = {}
    for name, rows in sets.items():
        y = np.array([r["label_binary"] for r in rows])
        per = {m: [binary_metrics(f[name][0][m], y) for f in folds] for m in METHODS}
        s = {"n": len(y), "n_flaky": int(y.sum()), "flaky_rate": float(y.mean()),
             "methods": {m: {k: float(np.mean([pm[k] for pm in per[m]])) for k in KEYS} for m in METHODS},
             "auprc_per_fold": [pm["auprc"] for pm in per["raw"]]}
        infos = [f[name][1] for f in folds]
        s["platt_em_source_prior"] = float(np.mean([i["platt_em"]["source_prior"][1] for i in infos]))
        s["em_estimated_prior"] = float(np.mean([i["platt_em"]["em"]["estimated_prior"][1] for i in infos]))
        s["em_estimated_prior_per_fold"] = [i["platt_em"]["em"]["estimated_prior"][1] for i in infos]
        s["em_converged"] = all(i["platt_em"]["em"]["converged"] for i in infos)
        s["known_prior_source"] = infos[0]["known_prior"]["source_prior"][1]
        if name == "primary":
            groups = np.array([project_key(r["project"]) for r in rows])
            ps = {m: [f[name][0][m] for f in folds] for m in METHODS}
            s["ci"] = {"auprc_raw": _fold_mean_ci(_auprc, ps["raw"], y, groups, n_resamples),
                       **{f"brier_skill_{m}": _fold_mean_ci(brier_skill_score, ps[m], y, groups, n_resamples)
                          for m in METHODS}}
        res[name] = s
    return res


def summarise(seeds):
    """Across seeds: every per-method metric, the EM prior, and seeds whose Brier-skill interval is above zero."""
    out = {}
    for name in SETS:
        per = [s[name] for s in seeds.values()]
        o = {"methods": {m: {k: laya_sweeps.spread([p["methods"][m][k] for p in per]) for k in KEYS} for m in METHODS},
             "em_estimated_prior": laya_sweeps.spread([p["em_estimated_prior"] for p in per]),
             "platt_em_source_prior": laya_sweeps.spread([p["platt_em_source_prior"] for p in per])}
        if name == "primary":
            o["brier_skill_seeds_ci_above_zero"] = {m: sum(p["ci"][f"brier_skill_{m}"][0] > 0 for p in per)
                                                    for m in METHODS}
        out[name] = o
    return out


def references(sets, fb, seeds=SEEDS):
    """In-domain FlakeBench runs and the length baselines on each transfer set (reported only)."""
    by_id = {r["test_id"]: r for r in fb}
    out = {"in_domain": {}, "baselines": {}}
    for run, (_, ind) in MODELS.items():
        if ind is None:
            continue
        per = {name: {"auprc": [], "brier_skill_platt": []} for name in sets}
        done = [s for s in seeds if laya_sweeps.complete(ind, s)]
        for seed in done:
            ids, probs, _, _ = laya_sweeps.pooled_probs(ind, by_id, seed, "platt")
            pos = {t: i for i, t in enumerate(ids)}
            for name, rows in sets.items():
                idx = [pos[r["test_id"]] for r in rows]
                y = np.array([r["label_binary"] for r in rows])
                per[name]["auprc"].append(_auprc(probs["raw"][idx, 1], y))
                per[name]["brier_skill_platt"].append(brier_skill_score(probs["platt"][idx, 1], y))
        out["in_domain"][ind] = {"seeds": done, **({name: {k: laya_sweeps.spread(v) for k, v in d.items()}
                                                   for name, d in per.items()} if done else {})}
    for name, rows in sets.items():
        y = np.array([r["label_binary"] for r in rows])
        base = baseline_predictions([r["test_id"] for r in rows], "flakebench")
        out["baselines"][name] = {b: {"auprc": _auprc(p, y), "brier_skill": brier_skill_score(p, y)}
                                  for b, p in base.items()}
    return out


def main(models=MODELS, seeds=SEEDS, out_dir=OUT, n_resamples=1000):
    fb, idoft = extra_test_rows("flakebench"), extra_test_rows("idoft")
    sets = transfer_sets(fb, idoft)
    out = {"sets": {n: {"n": len(r), "n_flaky": sum(x["label_binary"] for x in r),
                        "flaky_rate": sum(x["label_binary"] for x in r) / len(r)} for n, r in sets.items()},
           "methods": list(METHODS), "models": {}, "missing": []}
    for run in models:
        done = {}
        for seed in seeds:
            if complete(run, seed):
                done[str(seed)] = score_seed(run, seed, fb, sets, n_resamples)
            elif (RUNS / run).exists() and any((RUNS / run).glob(f"fold*_seed{seed}")):
                out["missing"].append(f"{run} seed {seed}")
        if done:
            out["models"][run] = {"label": MODELS[run][0], "per_seed": done, "over_seeds": summarise(done)}
    out["reference"] = references(sets, fb, seeds)
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    (Path(out_dir) / "transfer.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8")
    lines = md_lines(out)
    (Path(out_dir) / "transfer.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return out


def _ms(s, d=3):
    return f"{s['mean']:.{d}f}" if s["n"] == 1 else f"{s['mean']:.{d}f} ± {s['sd']:.{d}f}"


def md_lines(out):
    lines = ["# Cross-dataset transfer, IDoFT → FlakeBench", "",
             "IDoFT-trained fold models scored on FlakeBench, binary. Calibration fitted on each fold's IDoFT "
             "validation ids only. Metrics per fold model, averaged over its four folds; mean ± SD over seeds. "
             "IDoFT is about 85% flaky and FlakeBench about 3%: class mix and projects change together.", ""]
    if out["missing"]:
        lines += [f"Not scored (unfinished): {', '.join(out['missing'])}.", ""]
    for name in SETS:
        st = out["sets"][name]
        lines += [f"## {SET_TITLES[name]}", "",
                  f"{st['n']} tests, {st['n_flaky']} flaky ({100 * st['flaky_rate']:.2f}%).", "",
                  "| Model | Seeds | Raw AUPRC | Brier skill: " + " / ".join(METHOD_NAMES[m] for m in METHODS)
                  + " | Mean P(flaky) − share: raw / known prior / Platt + EM | EM prior (Platt prior) |",
                  "|---|---|---|---|---|---|"]
        for run, m in out["models"].items():
            o, n = m["over_seeds"][name], len(m["per_seed"])
            auprc = _ms(o["methods"]["raw"]["auprc"])
            if name == "primary" and n == 1:
                lo, hi = next(iter(m["per_seed"].values()))["primary"]["ci"]["auprc_raw"]
                auprc += f" [{lo:.3f}, {hi:.3f}]"
            bs = " / ".join(_ms(o["methods"][k]["brier_skill"]) for k in METHODS)
            if name == "primary":
                bs += " (CI > 0: " + "/".join(str(o["brier_skill_seeds_ci_above_zero"][k]) for k in METHODS) + f" of {n})"
            gap = " / ".join(_ms(o["methods"][k]["signed_gap_flaky_class"]) for k in ("raw", "known_prior", "platt_em"))
            lines.append(f"| {m['label']} | {n} | {auprc} | {bs} | {gap} | "
                         f"{_ms(o['em_estimated_prior'], 4)} ({_ms(o['platt_em_source_prior'], 3)}) |")
        lines += ["", "Reference (reported only, no tests): in-domain FlakeBench runs, out-of-fold, on the same tests; "
                      "length baselines.", "", "| Reference | Seeds | Raw AUPRC | Brier skill (Platt) |", "|---|---|---|---|"]
        for ind, r in out["reference"]["in_domain"].items():
            if r["seeds"]:
                lines.append(f"| {ind} (in-domain) | {len(r['seeds'])} | {_ms(r[name]['auprc'])} | "
                             f"{_ms(r[name]['brier_skill_platt'])} |")
        for b, r in out["reference"]["baselines"][name].items():
            lines.append(f"| {b} | — | {r['auprc']:.3f} | {r['brier_skill']:.3f} |")
        lines.append("")
    return lines


if __name__ == "__main__":
    main()
