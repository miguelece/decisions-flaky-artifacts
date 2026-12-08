"""RLCD Laya-512 and CE-only Laya-512, three seeds, FlakeBench and IDoFT.

Three tables: FlakeBench detection (`<model>`), FlakeBench six-way (`<model>_sixway`)
and IDoFT detection (`<model>_idoft_xfb`; the `_xfb` runs differ from the IDoFT detection configs only by also
scoring FlakeBench, so seeds 42-44 are one set). The original seed-42 IDoFT detection runs (`<model>_idoft`) are scored
beside them as a reference, with the `_xfb` seed 42 minus original difference (run-to-run noise).

For every model and seed, the test predictions of folds 1-4 (results/runs/<run>/fold<k>_seed<s>/) are pooled
with the primary calibration refitted per fold on that fold's validation ids only: Platt for detection, BCTS for
the six-way head (ADR 0002). A seed is scored only when all four folds have finished (`metrics.json` written);
missing seeds are listed, so the script can run while the queue is still writing. Per seed, as in
`scripts/codebert_seeds.py`:

* detection, from P(flaky) (six-way: 1 - P(non-flaky)): raw AUPRC with a 95% project interval, Brier skill and
  resolution raw and calibrated, ECE flaky-class (reported, never a verdict alone); on IDoFT also AUPRC with
  non-flaky as the positive class (the flaky-class floor is about 0.85);
* raw AUPRC minus length-only and length + surface features by project-clustered paired bootstrap (1,000 resamples);
* six-way head, raw and BCTS: macro-F1 (pooled and per-fold mean), flaky-only macro-F1, per-category AUPRC and
  its mean (project decision, 2026-10-15), with the flaky-only floors;
* RLCD minus CE-only on the same seed and tests (raw AUPRC, calibrated Brier skill), reported only.

Across seeds: mean, SD (ddof 1), min and max.

    python scripts/laya_sweeps.py          # writes results/laya_sweeps/laya_sweeps.{json,md}
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data.folds import load_folds, project_key
from src.eval.bootstrap import cluster_bootstrap, paired_bootstrap
from src.eval.metrics import category_prior_baselines, multiclass_metrics, report
from src.pipeline import BASELINES, CATEGORIES, LOADERS, RUNS, LENGTH_BASELINES_DIR, _lean, calibrate, fold_splits, read_predictions

OUT = ROOT / "results" / "laya_sweeps"
MODELS = ("laya512_rlcd_advnone", "laya512_ce")          # (RLCD, CE-only ablation arm)
SEEDS = (42, 43, 44)
FOLDS = (1, 2, 3, 4)
# {table: (dataset, run-name suffix, primary calibration)}
TABLES = {"flakebench_detection": ("flakebench", "", "platt"),
          "flakebench_sixway": ("flakebench", "_sixway", "bcts"),
          "idoft_detection": ("idoft", "_idoft_xfb", "platt")}
# {table: (run-name suffix, seeds)}: runs scored beside a table, not part of its seed set.
REFERENCE = {"idoft_detection": ("_idoft", (42,))}
TITLES = {"flakebench_detection": "FlakeBench, detection head", "flakebench_sixway": "FlakeBench, six-way head",
          "idoft_detection": "IDoFT, detection head"}


def complete(run, seed):
    return all((RUNS / run / f"fold{k}_seed{seed}" / "metrics.json").exists() for k in FOLDS)


def pooled_probs(run, by_id, seed, primary):
    """test ids, {raw, primary: (n, k) probabilities}, fold of each test, best epoch per fold; folds 1-4."""
    ids, probs, fold_of, best = [], {"raw": [], primary: []}, [], {}
    for k in FOLDS:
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
        # Kev-4B trains a fixed number of epochs without validation-based selection: "final"
        best[k] = json.loads((d / "train_info.json").read_text(encoding="utf-8")).get("best_epoch", "final")
    return ids, {m: np.concatenate(v) for m, v in probs.items()}, np.array(fold_of), best


def p_flaky(probs):
    return probs[:, 1] if probs.shape[1] == 2 else 1.0 - probs[:, 0]


def ci(d):
    return {k: d[k] for k in ("point", "lo", "hi", "dropped")}


def score_seed(run, dataset, primary, seed, by_id, base):
    ids, probs, fold_of, best = pooled_probs(run, by_id, seed, primary)
    y = np.array([by_id[t]["label_binary"] for t in ids])
    cat = np.array([by_id[t]["category"] for t in ids], dtype=object) if dataset == "flakebench" else None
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
    if dataset == "idoft":
        s["auprc_nonflaky_positive"] = _lean(pr, y)["auprc_nonflaky_positive"]
    if probs["raw"].shape[1] > 2:
        for m in ("raw", primary):
            mm = multiclass_metrics(probs[m], list(cat), CATEGORIES, folds=fold_of)
            s[f"macro_f1_{m}"] = mm["macro_f1"]["pooled"]
            s[f"macro_f1_per_fold_mean_{m}"] = mm["macro_f1"]["per_fold_mean"]
            s[f"flaky_only_macro_f1_{m}"] = mm["flaky_only_macro_f1"]["pooled"]
            s[f"mean_category_auprc_{m}"] = mm["per_category_auprc"]["mean"]
            s[f"category_auprc_{m}"] = {c: v["auprc"] for c, v in mm["per_category_auprc"]["per_category"].items()}
        s["category_base_rate"] = {c: v["base_rate"] for c, v in mm["per_category_auprc"]["per_category"].items()}
    return s, (ids, y, groups, pr, pc)


def spread(values):
    v = np.asarray(values, float)
    return {"mean": float(v.mean()), "sd": float(v.std(ddof=1)) if len(v) > 1 else 0.0,
            "min": float(v.min()), "max": float(v.max()), "n": len(v)}


def summarise(seeds):
    first = next(iter(seeds.values()))
    out = {k: spread([s[k] for s in seeds.values()]) for k, v in first.items() if isinstance(v, float)}
    for k, v in first.items():
        if k.startswith("category_auprc_"):
            out[k] = {c: spread([s[k][c] for s in seeds.values()]) for c in v}
    for n in first["vs"]:
        out[f"vs_{n}"] = spread([s["vs"][n]["point"] for s in seeds.values()])
        out[f"vs_{n}_seeds_excluding_zero_above"] = sum(s["vs"][n]["lo"] > 0 for s in seeds.values())
    return out


def a_minus_b(a, b):
    """a minus b on the same seed and tests: raw AUPRC and calibrated Brier skill."""
    ids_a, y, groups, pr_a, pc_a = a
    ids_b, _, _, pr_b, pc_b = b
    assert ids_a == ids_b
    return {"auprc": ci(paired_bootstrap(lambda i: _lean(pr_a[i], y[i])["auprc"],
                                         lambda i: _lean(pr_b[i], y[i])["auprc"], groups)),
            "brier_skill_cal": ci(paired_bootstrap(lambda i: _lean(pc_a[i], y[i])["brier_skill"],
                                                   lambda i: _lean(pc_b[i], y[i])["brier_skill"], groups))}


def flaky_only_floors():
    """The floors for flaky-only macro-F1 on FlakeBench folds 1-4: each test fold uses its own training set."""
    ids, fold_of, train = [], [], {}
    for k in FOLDS:
        s = fold_splits(k)
        ids += [r["category"] for r in s["test"]]
        fold_of += [k] * len(s["test"])
        train[k] = [r["category"] for r in s["train"]]
    out = category_prior_baselines(ids, train, CATEGORIES, folds=np.array(fold_of))
    return {k: out[k] for k in ("majority", "prior_shares", "prior_shares_sd")}


def main(models=MODELS, seeds=SEEDS, tables=TABLES, reference=None, out_dir=None, stem="laya_sweeps",
         title="Laya three-seed sweeps", diff_label="RLCD minus CE-only"):
    """`reference`, `out_dir`, `stem`, `title` and `diff_label` let other tables (Kev-4B's, `scripts/kev_tables.py`) reuse
    the tables; the defaults are this script's. With two models, the per-seed difference is models[0] minus models[1]."""
    reference = REFERENCE if reference is None else reference
    out_dir = OUT if out_dir is None else out_dir
    out = {"seeds": list(seeds), "models": list(models), "tables": {}}
    title_and_label = {"title": title, "diff_label": diff_label}
    data = {}
    for table, (dataset, suffix, primary) in tables.items():
        if dataset not in data:
            by_id = {r["test_id"]: r for r in LOADERS[dataset]()}
            load_folds(dataset)                                # checks the fold file's SHA-256
            base = {n: pd.read_csv(LENGTH_BASELINES_DIR / f.format(dataset=dataset)).set_index("test_id")["p_flaky"]
                    for n, f in BASELINES.items()}
            data[dataset] = by_id, base
        by_id, base = data[dataset]
        t = out["tables"][table] = {"dataset": dataset, "primary": primary, "models": {}, "missing": [],
                                    "rlcd_minus_ce": {}, "reference": {}}
        kept = {}
        for name in models:
            per_seed = {}
            for seed in seeds:
                if complete(name + suffix, seed):
                    per_seed[seed], kept[name, seed] = score_seed(name + suffix, dataset, primary, seed, by_id, base)
                else:
                    t["missing"].append(f"{name + suffix} seed {seed}")
            if per_seed:
                t["models"][name] = {"run": name + suffix, "per_seed": per_seed, "over_seeds": summarise(per_seed)}
        if len(models) == 2:
            t["rlcd_minus_ce"] = {s: a_minus_b(kept[models[0], s], kept[models[1], s])
                                  for s in seeds if (models[0], s) in kept and (models[1], s) in kept}
        first = next(iter(kept.values()), None)
        if table in reference:
            ref_suffix, ref_seeds = reference[table]
            for name in models:
                for seed in ref_seeds:
                    if not complete(name + ref_suffix, seed):
                        t["missing"].append(f"{name + ref_suffix} seed {seed} (reference)")
                        continue
                    s, ref = score_seed(name + ref_suffix, dataset, primary, seed, by_id, base)
                    if (name, seed) in kept:
                        s["table_run_minus_reference"] = a_minus_b(kept[name, seed], ref)
                    t["reference"][f"{name + ref_suffix} seed {seed}"] = s
                    first = first or ref
        if first:
            t["baseline_auprc"] = {n: _lean(b.loc[first[0]].to_numpy(float), first[1])["auprc"]
                                   for n, b in base.items()}
            if dataset == "idoft":
                t["baseline_auprc_nonflaky_positive"] = {
                    n: _lean(b.loc[first[0]].to_numpy(float), first[1])["auprc_nonflaky_positive"]
                    for n, b in base.items()}
        if suffix == "_sixway" and kept:
            t["flaky_only_floors"] = flaky_only_floors()
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{stem}.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8")
    lines = md_lines(out, **title_and_label)
    (out_dir / f"{stem}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return out


def md_lines(out, title="Laya three-seed sweeps", diff_label="RLCD minus CE-only"):
    def ms(d, digits=3, signed=False):
        f = f"{{:{'+' if signed else ''}.{digits}f}}"
        if d["n"] == 1:
            return f"{f.format(d['mean'])} (one seed)"
        return f"{f.format(d['mean'])} ± {d['sd']:.{digits}f} ({f.format(d['min'])} to {f.format(d['max'])})"

    def sd(d):
        return f"{d['mean']:.3f}" if d["n"] == 1 else f"{d['mean']:.3f} ± {d['sd']:.3f}"

    def c(d):
        return f"{d['point']:+.3f} [{d['lo']:+.3f}, {d['hi']:+.3f}]"

    lines = [f"# {title}", "",
             f"Mean ± SD (min to max) over the scored seeds of {', '.join(map(str, out['seeds']))}; each seed pools "
             "folds 1-4. Calibration is refitted per fold on validation ids only. Differences: project-clustered "
             "paired bootstrap, 1,000 resamples, 95% intervals."]
    for table, t in out["tables"].items():
        cal = t["primary"].upper() if t["primary"] == "bcts" else t["primary"].capitalize()
        six, idoft = table.endswith("sixway"), t["dataset"] == "idoft"
        lines += ["", f"## {TITLES.get(table, table)} (calibration: {cal})", ""]
        if t["missing"]:
            lines += [f"Not yet complete, not scored: {'; '.join(t['missing'])}.", ""]
        if not t["models"] and not t["reference"]:
            lines.append("No complete seed.")
            continue
        if t["models"]:
            lines += [f"| Model | Seeds | AUPRC | vs length-only | vs length + surface features | Brier skill raw | "
                      f"Brier skill {cal} | Resolution {cal} | ECE flaky-class raw / {cal} |"
                      + (" AUPRC, non-flaky positive |" if idoft else ""),
                      "|---|---|---|---|---|---|---|---|---|" + ("---|" if idoft else "")]
        else:
            lines.append("No complete seed in the table's set; reference runs only.")
        for name, m in t["models"].items():
            o, n_seeds = m["over_seeds"], len(m["per_seed"])
            row = (f"| {m['run']} | {', '.join(map(str, m['per_seed']))} | {ms(o['auprc'])} | "
                   f"{ms(o['vs_length'], signed=True)} ({o['vs_length_seeds_excluding_zero_above']}/{n_seeds} seeds "
                   f"above, interval excludes zero) | {ms(o['vs_length+boundary'], signed=True)} "
                   f"({o['vs_length+boundary_seeds_excluding_zero_above']}/{n_seeds}) | {ms(o['brier_skill_raw'])} | "
                   f"{ms(o['brier_skill_cal'])} | {ms(o['brier_resolution_cal'], 4)} | "
                   f"{o['ece_flaky_class_raw']['mean']:.4f} / {o['ece_flaky_class_cal']['mean']:.4f} |")
            if idoft:
                row += f" {ms(o['auprc_nonflaky_positive'])} |"
            lines.append(row)
        base = t["baseline_auprc"]
        lines += ["", f"Baselines on the same tests: length-only AUPRC {base['length']:.3f}, "
                      f"length + surface features {base['length+boundary']:.3f}"
                  + (f"; non-flaky positive {t['baseline_auprc_nonflaky_positive']['length']:.3f} and "
                     f"{t['baseline_auprc_nonflaky_positive']['length+boundary']:.3f}." if idoft else ".")]
        if six:
            cats = list(next(iter(t["models"].values()))["over_seeds"]["category_auprc_raw"])
            br = next(iter(next(iter(t["models"].values()))["per_seed"].values()))["category_base_rate"]
            fl = t["flaky_only_floors"]
            lines += ["", "Category metrics (per-category AUPRC: P(category), that category's flaky tests against "
                          "all other tests; flaky-only macro-F1: argmax over the five flaky categories, flaky tests only):",
                      "", "| Model | Method | Macro-F1 pooled | Macro-F1 per-fold mean | Flaky-only macro-F1 | "
                          + " | ".join(f"AUPRC {x}" for x in cats) + " | Mean category AUPRC |",
                      "|---|---|---|---|---|" + "---|" * len(cats) + "---|"]
            for name, m in t["models"].items():
                o = m["over_seeds"]
                for meth in ("raw", t["primary"]):
                    lines.append(f"| {m['run']} | {meth} | {ms(o[f'macro_f1_{meth}'])} | "
                                 f"{ms(o[f'macro_f1_per_fold_mean_{meth}'])} | {ms(o[f'flaky_only_macro_f1_{meth}'])} | "
                                 + " | ".join(sd(o[f"category_auprc_{meth}"][x]) for x in cats)
                                 + f" | {ms(o[f'mean_category_auprc_{meth}'])} |")
            lines.append("| base rate | — | — | — | — | " + " | ".join(f"{br[x]:.4f}" for x in cats)
                         + f" | {np.mean(list(br.values())):.4f} |")
            lines += ["", f"Flaky-only macro-F1 floors (each test fold uses its own training set): most common "
                          f"training category {fl['majority']:.3f}; categories drawn at the training shares "
                          f"{fl['prior_shares']:.3f} ± {fl['prior_shares_sd']:.3f}."]
        lines += ["", "Per seed (raw AUPRC [95% CI]):", "",
                  "| Run | Seed | AUPRC [95% CI] | vs length-only | vs length + surface features | Best epoch, folds 1-4 |"
                  + (" Macro-F1 raw / BCTS | Flaky-only macro-F1 raw / BCTS |" if six else ""),
                  "|---|---|---|---|---|---|" + ("---|---|" if six else "")]
        rows = [(m["run"], seed, s) for m in t["models"].values() for seed, s in m["per_seed"].items()]
        rows += [(label.rsplit(" seed ", 1)[0] + " (reference)", label.rsplit(" seed ", 1)[1], s)
                 for label, s in t["reference"].items()]
        for run, seed, s in rows:
            row = (f"| {run} | {seed} | {s['auprc']:.3f} [{s['auprc_ci'][0]:.3f}, {s['auprc_ci'][1]:.3f}] | "
                   f"{c(s['vs']['length'])} | {c(s['vs']['length+boundary'])} | "
                   f"{' / '.join(str(e) for e in s['best_epoch'].values())} |")
            if six:
                row += (f" {s['macro_f1_raw']:.3f} / {s['macro_f1_bcts']:.3f} | "
                        f"{s['flaky_only_macro_f1_raw']:.3f} / {s['flaky_only_macro_f1_bcts']:.3f} |")
            lines.append(row)
        if t["rlcd_minus_ce"]:
            lines += ["", f"{diff_label}, same seed and tests (reported only):", "",
                      f"| Seed | Raw AUPRC | Brier skill {cal} |", "|---|---|---|"]
            for seed, d in t["rlcd_minus_ce"].items():
                lines.append(f"| {seed} | {c(d['auprc'])} | {c(d['brier_skill_cal'])} |")
        diffs = {k: s["table_run_minus_reference"] for k, s in t["reference"].items() if "table_run_minus_reference" in s}
        if diffs:
            lines += ["", "Rerun minus the original IDoFT run, same config and seed (run-to-run noise):", "",
                      f"| Original run | Raw AUPRC | Brier skill {cal} |", "|---|---|---|"]
            for label, d in diffs.items():
                lines.append(f"| {label} | {c(d['auprc'])} | {c(d['brier_skill_cal'])} |")
    return lines


if __name__ == "__main__":
    main()
