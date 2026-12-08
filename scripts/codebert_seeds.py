"""CodeBERT CE and CodeBERT label smoothing (epsilon 0.1), three seeds, FlakeBench.

For every model (detection head `<name>`, six-way head `<name>_sixway`) and seed, the test predictions of
folds 1-4 (results/runs/<run>/fold<k>_seed<s>/) are pooled, with the primary calibration refitted per fold on
that fold's validation ids only: Platt for the detection head, BCTS for the six-way head (ADR 0002). Per seed:

* detection, from P(flaky) (the six-way head's P(flaky) = 1 - P(non-flaky)): raw AUPRC with a 95% project
  interval, Brier skill and resolution raw and calibrated, ECE flaky-class (reported, never a verdict alone);
* raw AUPRC minus each FlakeBench length baseline (length-only, length + surface features), by project-clustered
  paired bootstrap (1,000 resamples);
* six-way head: macro-F1 pooled and the mean of per-fold values, raw and BCTS;
* label smoothing minus CE on the same seed and tests (raw AUPRC, calibrated Brier skill), reported only.

Across seeds: mean, SD (ddof 1), min and max. Best epochs are tabulated for the patience question (left open
when these runs were planned). These runs are not the gated three-seed Laya and Kev sweeps.

    python scripts/codebert_seeds.py      # writes results/codebert_seeds/codebert_seeds.{json,md}
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data.datasets import load_flakebench
from src.data.folds import load_folds, project_key
from src.eval.bootstrap import cluster_bootstrap, paired_bootstrap
from src.eval.metrics import multiclass_metrics, report
from src.pipeline import BASELINES, CATEGORIES, RUNS, LENGTH_BASELINES_DIR as BASELINE_DIR, _lean, calibrate, read_predictions

OUT = ROOT / "results" / "codebert_seeds"
MODELS = ("codebert_ce", "codebert_ls")
SEEDS = (42, 43, 44)
HEADS = {"detection": ("", "platt"), "sixway": ("_sixway", "bcts")}   # {head: (run-name suffix, primary method)}


def pooled_probs(run, by_id, seed, primary):
    """test ids, {raw, primary: (n, k) probabilities}, fold of each test, best epoch per fold; folds 1-4."""
    ids, probs, fold_of, best = [], {"raw": [], primary: []}, [], {}
    for k in range(1, 5):
        d = RUNS / run / f"fold{k}_seed{seed}"
        val, test = read_predictions(d / "predictions_val.jsonl"), read_predictions(d / "predictions_test.jsonl")
        zv = np.array([r["logits"] for r in val], float)
        zt = np.array([r["logits"] for r in test], float)
        cfg = {"task": "binary" if zt.shape[1] == 2 else "sixway", "model": "", "calibration": ["raw", primary]}
        p, _ = calibrate(cfg, [by_id[r["test_id"]] for r in val], zv, [by_id[r["test_id"]] for r in test], zt, [])
        for m in probs:
            probs[m].append(p[m])
        ids += [r["test_id"] for r in test]
        fold_of += [k] * len(test)
        best[k] = json.loads((d / "train_info.json").read_text(encoding="utf-8"))["best_epoch"]
    return ids, {m: np.concatenate(v) for m, v in probs.items()}, np.array(fold_of), best


def p_flaky(probs):
    return probs[:, 1] if probs.shape[1] == 2 else 1.0 - probs[:, 0]


def ci(d):
    return {k: d[k] for k in ("point", "lo", "hi", "dropped")}


def score_seed(run, primary, seed, by_id, base):
    ids, probs, fold_of, best = pooled_probs(run, by_id, seed, primary)
    y = np.array([by_id[t]["label_binary"] for t in ids])
    cat = np.array([by_id[t]["category"] for t in ids], dtype=object)
    groups = np.array([project_key(by_id[t]["project"]) for t in ids])
    pr, pc = p_flaky(probs["raw"]), p_flaky(probs[primary])
    rep_raw, rep_cal = report(pr, y, cat)["overall"], report(pc, y, cat)["overall"]
    s = {"n": len(ids), "n_flaky": int(y.sum()), "best_epoch": best,
         "auprc": rep_raw["auprc"],
         "auprc_ci": [cluster_bootstrap(lambda i: _lean(pr[i], y[i])["auprc"], groups)[k] for k in ("lo", "hi")],
         "brier_skill_raw": rep_raw["brier_skill"], "brier_skill_cal": rep_cal["brier_skill"],
         "brier_resolution_cal": rep_cal["brier_resolution"],
         "ece_flaky_class_raw": rep_raw["ece_flaky_class"], "ece_flaky_class_cal": rep_cal["ece_flaky_class"],
         "vs": {n: ci(paired_bootstrap(lambda i: _lean(pr[i], y[i])["auprc"],
                                       lambda i: _lean(b.loc[ids].to_numpy(float)[i], y[i])["auprc"], groups))
                for n, b in base.items()}}
    if probs["raw"].shape[1] > 2:
        for m in ("raw", primary):
            mm = multiclass_metrics(probs[m], list(cat), CATEGORIES, folds=fold_of)
            s[f"macro_f1_{m}"] = mm["macro_f1"]["pooled"]
            s[f"macro_f1_per_fold_mean_{m}"] = mm["macro_f1"]["per_fold_mean"]
    return s, (ids, y, groups, pr, pc)


def spread(values):
    v = np.asarray(values, float)
    return {"mean": float(v.mean()), "sd": float(v.std(ddof=1)) if len(v) > 1 else 0.0,
            "min": float(v.min()), "max": float(v.max())}


def summarise(seeds):
    keys = [k for k, v in next(iter(seeds.values())).items() if isinstance(v, float)]
    out = {k: spread([s[k] for s in seeds.values()]) for k in keys}
    for n in next(iter(seeds.values()))["vs"]:
        out[f"vs_{n}"] = spread([s["vs"][n]["point"] for s in seeds.values()])
        out[f"vs_{n}_seeds_excluding_zero_above"] = sum(s["vs"][n]["lo"] > 0 for s in seeds.values())
    return out


def ls_minus_ce(a, b):
    """Label smoothing minus CE on the same seed and tests: raw AUPRC and calibrated Brier skill."""
    ids_a, y, groups, pr_a, pc_a = a
    ids_b, _, _, pr_b, pc_b = b
    assert ids_a == ids_b
    return {"auprc": ci(paired_bootstrap(lambda i: _lean(pr_a[i], y[i])["auprc"],
                                         lambda i: _lean(pr_b[i], y[i])["auprc"], groups)),
            "brier_skill_cal": ci(paired_bootstrap(lambda i: _lean(pc_a[i], y[i])["brier_skill"],
                                                   lambda i: _lean(pc_b[i], y[i])["brier_skill"], groups))}


def main(models=MODELS, seeds=SEEDS):
    records = load_flakebench()
    by_id = {r["test_id"]: r for r in records}
    load_folds("flakebench")                                   # checks the fold file's SHA-256
    base = {n: pd.read_csv(BASELINE_DIR / f.format(dataset="flakebench")).set_index("test_id")["p_flaky"]
            for n, f in BASELINES.items()}
    out = {"seeds": list(seeds), "heads": {}}
    for head, (suffix, primary) in HEADS.items():
        h = out["heads"][head] = {"primary": primary, "models": {}, "ls_minus_ce": {}}
        kept = {}
        for name in models:
            per_seed = {}
            for seed in seeds:
                per_seed[seed], kept[name, seed] = score_seed(name + suffix, primary, seed, by_id, base)
            h["models"][name] = {"per_seed": per_seed, "over_seeds": summarise(per_seed)}
        if len(models) == 2:
            h["ls_minus_ce"] = {seed: ls_minus_ce(kept[models[1], seed], kept[models[0], seed]) for seed in seeds}
        first = next(iter(kept.values()))
        h["baseline_auprc"] = {n: _lean(b.loc[first[0]].to_numpy(float), first[1])["auprc"] for n, b in base.items()}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "codebert_seeds.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8")
    lines = md_lines(out, models)
    (OUT / "codebert_seeds.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return out


def md_lines(out, models):
    def ms(d, digits=3, signed=False):
        f = f"{{:{'+' if signed else ''}.{digits}f}}"
        return f"{f.format(d['mean'])} ± {d['sd']:.{digits}f} ({f.format(d['min'])} to {f.format(d['max'])})"

    def c(d):
        return f"{d['point']:+.3f} [{d['lo']:+.3f}, {d['hi']:+.3f}]"

    n_seeds = len(out["seeds"])
    lines = [f"Mean ± SD (min to max) over seeds {', '.join(map(str, out['seeds']))}; each seed pools folds 1-4. "
             "Calibration is refitted per fold on validation ids only."]
    for head, h in out["heads"].items():
        cal = h["primary"].upper() if h["primary"] == "bcts" else h["primary"].capitalize()
        lines += ["", f"## {'Detection head' if head == 'detection' else 'Six-way head'} (calibration: {cal})", "",
                  f"| Model | AUPRC | vs length-only | vs length + surface features | Brier skill raw | Brier skill {cal} | "
                  f"Resolution {cal} | ECE flaky-class raw / {cal} |" + (" Macro-F1 raw | Macro-F1 BCTS |"
                                                                          if head == "sixway" else ""),
                  "|---|---|---|---|---|---|---|---|" + ("---|---|" if head == "sixway" else "")]
        for name in models:
            o = h["models"][name]["over_seeds"]
            row = (f"| {name} | {ms(o['auprc'])} | {ms(o['vs_length'], signed=True)} "
                   f"({o['vs_length_seeds_excluding_zero_above']}/{n_seeds} seeds above, interval excludes zero) | "
                   f"{ms(o['vs_length+boundary'], signed=True)} ({o['vs_length+boundary_seeds_excluding_zero_above']}/"
                   f"{n_seeds}) | {ms(o['brier_skill_raw'])} | {ms(o['brier_skill_cal'])} | "
                   f"{ms(o['brier_resolution_cal'], 4)} | {o['ece_flaky_class_raw']['mean']:.4f} / "
                   f"{o['ece_flaky_class_cal']['mean']:.4f} |")
            if head == "sixway":
                row += f" {ms(o['macro_f1_raw'])} | {ms(o['macro_f1_bcts'])} |"
            lines.append(row)
        lines += ["", f"Baselines on the same tests: length-only AUPRC {h['baseline_auprc']['length']:.3f}, "
                      f"length + surface features {h['baseline_auprc']['length+boundary']:.3f}.", "",
                  "Per seed (raw AUPRC [95% CI]; differences by project-clustered paired bootstrap):", "",
                  "| Model | Seed | AUPRC [95% CI] | vs length-only | vs length + surface features | Best epoch, folds 1-4 |"
                  + (" Macro-F1 raw / BCTS (pooled; per-fold mean) |" if head == "sixway" else ""),
                  "|---|---|---|---|---|---|" + ("---|" if head == "sixway" else "")]
        for name in models:
            for seed, s in h["models"][name]["per_seed"].items():
                row = (f"| {name} | {seed} | {s['auprc']:.3f} [{s['auprc_ci'][0]:.3f}, {s['auprc_ci'][1]:.3f}] | "
                       f"{c(s['vs']['length'])} | {c(s['vs']['length+boundary'])} | "
                       f"{' / '.join(str(e) for e in s['best_epoch'].values())} |")
                if head == "sixway":
                    row += (f" {s['macro_f1_raw']:.3f} / {s['macro_f1_bcts']:.3f}; "
                            f"{s['macro_f1_per_fold_mean_raw']:.3f} / {s['macro_f1_per_fold_mean_bcts']:.3f} |")
                lines.append(row)
        if h["ls_minus_ce"]:
            lines += ["", f"Label smoothing minus CE, same seed and tests (reported only):", "",
                      f"| Seed | Raw AUPRC | Brier skill {cal} |", "|---|---|---|"]
            for seed, d in h["ls_minus_ce"].items():
                lines.append(f"| {seed} | {c(d['auprc'])} | {c(d['brier_skill_cal'])} |")
    return lines


if __name__ == "__main__":
    main()
