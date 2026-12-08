"""Backfill the category metrics on every saved six-way output.

Metrics (`src/eval/metrics.py`, project decision 2026-10-15): per-category AUPRC (one category's flaky tests against all
other tests, base rate beside it; and the mean over the five categories) and flaky-only macro-F1 (argmax over
the five flaky categories, flaky tests only), beside six-way macro-F1. Raw and BCTS (the six-way primary,
ADR 0002), BCTS refitted per fold on validation ids only. Floors for flaky-only macro-F1: the most common
training category, and categories drawn at the training shares (`category_prior_baselines`), each test fold
using its own training set.

Saved six-way outputs (FlakeBench):
* CodeBERT CE six-way, seeds 42-44, folds 1-4 (seed 42 is Stage 1; seeds 43-44 are the three-seed runs);
* CodeBERT label smoothing six-way, seeds 42-44, folds 1-4 (dropped 2026-10-15; reported for completeness);
* CE-only Laya-512 six-way, Stage 1, seed 42, fold 1 only;
* the zero-shot six-way question for Clef, Clef-flash and Jev, folds 1-4 (zero-shot, no seed).

    python scripts/category_metrics.py     # -> results/category_metrics/category_metrics.{json,md}
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.api.systemone import MODELS
from src.data.folds import load_folds
from src.eval.metrics import category_prior_baselines, multiclass_metrics
from src.pipeline import CATEGORIES, LOADERS, RUNS, calibrate, fold_splits, read_predictions

OUT = ROOT / "results" / "category_metrics"
FLAKY = CATEGORIES[1:]
TRAINED = {"codebert_ce_sixway": ((42, 43, 44), (1, 2, 3, 4)),
           "codebert_ls_sixway": ((42, 43, 44), (1, 2, 3, 4)),
           "laya512_ce_sixway": ((42,), (1,))}

_spec = importlib.util.spec_from_file_location("hosted_zeroshot_score", ROOT / "scripts" / "hosted_zeroshot_score.py")
hosted_zeroshot = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hosted_zeroshot)


def run_probs(run, seed, folds, by_id):
    """test ids, {raw, bcts: (n, 6)}, fold of each test; BCTS fitted per fold on validation ids only."""
    ids, probs, fold_of = [], {"raw": [], "bcts": []}, []
    for k in folds:
        d = RUNS / run / f"fold{k}_seed{seed}"
        val, test = read_predictions(d / "predictions_val.jsonl"), read_predictions(d / "predictions_test.jsonl")
        zv = np.array([r["logits"] for r in val], float)
        zt = np.array([r["logits"] for r in test], float)
        cfg = {"task": "sixway", "model": "", "calibration": ["raw", "bcts"]}
        p, _ = calibrate(cfg, [by_id[r["test_id"]] for r in val], zv, [by_id[r["test_id"]] for r in test], zt, [])
        for m in probs:
            probs[m].append(p[m])
        ids += [r["test_id"] for r in test]
        fold_of += [k] * len(test)
    return ids, {m: np.concatenate(v) for m, v in probs.items()}, np.array(fold_of)


def score(ids, probs, fold_of, by_id):
    cats = [by_id[t]["category"] for t in ids]
    out = {}
    for m, p in probs.items():
        mm = multiclass_metrics(p, cats, CATEGORIES, folds=fold_of)
        out[m] = {"macro_f1": mm["macro_f1"]["pooled"], "flaky_only_macro_f1": mm["flaky_only_macro_f1"]["pooled"],
                  "per_category_auprc": {c: v["auprc"] for c, v in mm["per_category_auprc"]["per_category"].items()},
                  "mean_category_auprc": mm["per_category_auprc"]["mean"]}
    out["base_rate"] = {c: v["base_rate"] for c, v in mm["per_category_auprc"]["per_category"].items()}
    return out


def spread(values):
    v = np.asarray(values, float)
    return {"mean": float(v.mean()), "sd": float(v.std(ddof=1)) if len(v) > 1 else 0.0}


def over_seeds(per_seed):
    first = next(iter(per_seed.values()))
    out = {}
    for m in ("raw", "bcts"):
        out[m] = {k: spread([s[m][k] for s in per_seed.values()])
                  for k in ("macro_f1", "flaky_only_macro_f1", "mean_category_auprc")}
        out[m]["per_category_auprc"] = {c: spread([s[m]["per_category_auprc"][c] for s in per_seed.values()])
                                        for c in first[m]["per_category_auprc"]}
    out["base_rate"] = first["base_rate"]
    return out


def baselines(ids, fold_of, by_id, train_cats):
    y = [by_id[t]["category"] for t in ids]
    return category_prior_baselines(y, {k: train_cats[k] for k in np.unique(fold_of).tolist()}, CATEGORIES,
                                    folds=fold_of)


def main(out=OUT):
    by_id = {r["test_id"]: r for r in LOADERS["flakebench"]()}
    folds = load_folds("flakebench")                          # checks the fold file's SHA-256
    train_cats = {k: [r["category"] for r in fold_splits(k)["train"]] for k in range(1, 5)}
    result = {"models": {}, "baselines": {}}
    for run, (seeds, fks) in TRAINED.items():
        per_seed, ids_fold = {}, None
        for seed in seeds:
            ids, probs, fold_of = run_probs(run, seed, fks, by_id)
            per_seed[seed] = score(ids, probs, fold_of, by_id)
            ids_fold = ids_fold or (ids, fold_of)
        key = "folds " + "-".join(map(str, (fks[0], fks[-1]))) if len(fks) > 1 else f"fold {fks[0]}"
        result["models"][run] = {"seeds": list(seeds), "folds": list(fks), "per_seed": per_seed,
                                 "over_seeds": over_seeds(per_seed)}
        if key not in result["baselines"]:
            result["baselines"][key] = baselines(*ids_fold, by_id, train_cats)
        print(f"scored {run}", flush=True)
    for model in MODELS:
        ans, _ = hosted_zeroshot.answers(model, hosted_zeroshot.OUT)
        ids, probs, fold_of, _ = hosted_zeroshot.pooled(model, "flakebench", "category", ans, by_id, folds)
        s = score(ids, {m: probs[m] for m in ("raw", "bcts")}, fold_of, by_id)
        result["models"][model] = {"seeds": [], "folds": [1, 2, 3, 4], "per_seed": {"zero-shot": s},
                                   "over_seeds": over_seeds({"zero-shot": s})}
        print(f"scored {model}", flush=True)
    Path(out).mkdir(parents=True, exist_ok=True)
    (Path(out) / "category_metrics.json").write_text(json.dumps(result, indent=1, default=float) + "\n",
                                                     encoding="utf-8")
    lines = md_lines(result)
    (Path(out) / "category_metrics.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return result


def md_lines(result):
    def ms(d):
        return f"{d['mean']:.3f}" + (f" ± {d['sd']:.3f}" if d["sd"] else "")

    first = next(iter(result["models"].values()))["over_seeds"]
    lines = ["# Category metrics on saved six-way outputs", "",
             "FlakeBench, pooled over the listed folds; mean ± SD over seeds where there are several. Per-category "
             "AUPRC: P(category) with that category's flaky tests against all other tests. Flaky-only macro-F1: "
             "argmax over the five flaky categories, flaky tests only. BCTS fitted per fold on validation ids only.", "",
             "| Model | Seeds / folds | Method | Macro-F1 | Flaky-only macro-F1 | "
             + " | ".join(f"AUPRC {c}" for c in FLAKY) + " | Mean category AUPRC |",
             "|---|---|---|---|---|" + "---|" * len(FLAKY) + "---|"]
    for name, mdl in result["models"].items():
        seeds = ",".join(map(str, mdl["seeds"])) or "zero-shot"
        fk = f"{mdl['folds'][0]}-{mdl['folds'][-1]}" if len(mdl["folds"]) > 1 else str(mdl["folds"][0])
        for m in ("raw", "bcts"):
            o = mdl["over_seeds"][m]
            lines.append(f"| {name} | {seeds} / {fk} | {m} | {ms(o['macro_f1'])} | {ms(o['flaky_only_macro_f1'])} | "
                         + " | ".join(ms(o["per_category_auprc"][c]) for c in FLAKY)
                         + f" | {ms(o['mean_category_auprc'])} |")
    for name in ("codebert_ce_sixway", "laya512_ce_sixway"):
        if name in result["models"]:
            br = result["models"][name]["over_seeds"]["base_rate"]
            fk = result["models"][name]["folds"]
            fk = f"{fk[0]}-{fk[-1]}" if len(fk) > 1 else str(fk[0])
            lines.append(f"| base rate | — / {fk} | — | — | — | "
                         + " | ".join(f"{br[c]:.4f}" for c in FLAKY) + f" | {np.mean([br[c] for c in FLAKY]):.4f} |")
    lines += ["", "Floors for flaky-only macro-F1 (each test fold uses its own training set):", "",
              "| Folds | Most common training category | Drawn at training shares (mean ± SD over 1,000 draws) |",
              "|---|---|---|"]
    for key, b in result["baselines"].items():
        majors = sorted({v["majority_category"] for v in b["per_fold"].values()})
        lines.append(f"| {key} | {b['majority']:.3f} ({', '.join(majors)}) | "
                     f"{b['prior_shares']:.3f} ± {b['prior_shares_sd']:.3f} |")
    return lines


if __name__ == "__main__":
    main()
