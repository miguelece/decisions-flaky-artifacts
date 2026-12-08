"""Score the zero-shot answers of Clef, Clef-flash and Jev.

Input: results/hosted_zeroshot/<model>/<model>.jsonl from `scripts/hosted_zeroshot.py`. Three heads per model:

* FlakeBench binary question ("Is this test flaky?"): detection from P(true);
* FlakeBench six-way question: six-way metrics, and detection from P(flaky) = 1 - P(non-flaky), as for the trained
  models' six-way head;
* IDoFT binary question: detection.

Calibration: none, temperature scaling, and Platt for the binary question; none, temperature
scaling and BCTS for the six-way question (Platt is two-class; BCTS is the six-way primary, ADR 0002 amended).
Each is fitted per fold on that fold's validation ids only and applied to the fold's test ids; the four test
folds are pooled. "raw" is the probabilities as returned. The calibrators take log-probabilities, clipped below
at CLIP[model]: Jev rounds to 0.01, so its 0.00 means below 0.005.

Scoring is `src/pipeline.py::evaluate`, as for every trained model: detection metrics per method
with project-clustered intervals for raw and the primary method, raw AUPRC minus each length baseline by
paired bootstrap (both baselines on both datasets; length-only is the IDoFT baseline, length + surface features
is reported beside it), six-way macro-F1 and per-category F1. Per fold: AUPRC and Brier skill per method.
Spend per model from the answers' computed cost; the smoke diff is results/hosted_smoke/.

    python scripts/hosted_zeroshot_score.py            # -> results/hosted_zeroshot/zeroshot.{json,md}
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.api.systemone import MODELS
from src.data.folds import load_folds
from src.pipeline import CATEGORIES, LOADERS, _lean, calibrate, evaluate, summary_rows

OUT = ROOT / "results" / "hosted_zeroshot"
CLIP = {"clef": 1e-6, "clef-flash": 1e-6, "jev": 0.005}
HEADS = {("flakebench", "flaky"): ("raw", "ts", "platt"),
         ("flakebench", "category"): ("raw", "ts", "bcts"),
         ("idoft", "flaky"): ("raw", "ts", "platt")}
OUTCOMES = {"flaky": ["false", "true"], "category": CATEGORIES}


def answers(model, out=OUT):
    """{(test_id, question): probabilities in OUTCOMES order}, total computed cost (None for the published answers,
    which leave the cost out)."""
    probs, cost = {}, 0.0
    with open(Path(out) / model / f"{model}.jsonl", encoding="utf-8") as f:
        for r in map(json.loads, filter(str.strip, f)):
            probs[r["test_id"], r["question"]] = [r["probs"][o] for o in OUTCOMES[r["question"]]]
            cost = None if cost is None or "cost_usd" not in r else cost + r["cost_usd"]
    return probs, cost


def log_probs(p, clip):
    return np.log(np.clip(p, clip, 1.0))


def pooled(model, dataset, question, ans, by_id, folds, fix_absent=False):
    """Test ids in fold order, {method: (n, k) pooled test probabilities}, fold of each test, fit params.
    `fix_absent` refits six-way BCTS keeping a category absent from a fold's validation ids at bias 0 (ADR 0002,
    project decision, 2026-10-26): the zero-shot report keeps its first default fit, later analyses pass True."""
    methods, fold_of = HEADS[dataset, question], folds["fold_of"]
    task = "binary" if question == "flaky" else "sixway"
    ids, out, fold_ids, params = [], {m: [] for m in methods}, [], {}
    for k in range(1, 5):
        val = sorted(folds["validation"][str(k)])
        test = sorted(t for t, f in fold_of.items() if f == k)
        pv = np.array([ans[t, question] for t in val], float)
        pt = np.array([ans[t, question] for t in test], float)
        cfg = {"task": task, "model": "", "calibration": [m for m in methods if m != "raw"]}
        cal, info = calibrate(cfg, [by_id[t] for t in val], log_probs(pv, CLIP[model]),
                              [by_id[t] for t in test], log_probs(pt, CLIP[model]), [])
        if fix_absent and "bcts" in cal:
            from src.calibration.posthoc import BiasCorrectedTS
            from src.pipeline import target
            bc = BiasCorrectedTS(fix_absent=True).fit(log_probs(pv, CLIP[model]),
                                                      np.array([target(by_id[t], task) for t in val]), val)
            cal["bcts"], info["bcts"] = bc.apply(log_probs(pt, CLIP[model]), test), bc.params()
        out["raw"].append(pt)
        for m in cal:
            out[m].append(cal[m])
        params[k] = info
        ids += test
        fold_ids += [k] * len(test)
    return ids, {m: np.concatenate(v) for m, v in out.items()}, np.array(fold_ids), params


def p_flaky(probs):
    return probs[:, 1] if probs.shape[1] == 2 else 1.0 - probs[:, 0]


def detection_logits(probs, clip):
    """Two-column logits (log P(not flaky), log P(flaky)) of a hosted answer's P(flaky): the six-way answer's
    1 - P(non-flaky), or the binary answer's P(true). A binary calibrator then treats it as a detection score."""
    p = np.clip(p_flaky(np.asarray(probs, float)), clip, 1.0 - clip)
    return np.column_stack([np.log1p(-p), np.log(p)])


def pooled_detection(model, question, ans, by_id, folds):
    """Test ids in fold order and {raw, platt} pooled P(flaky): Platt fitted per fold on the validation ids' binary
    labels (project decision, 2026-11-02: hosted detection is calibrated as a binary score, like the fine-tuned binary heads;
    BCTS, with or without `fix_absent`, is for categorization)."""
    from src.calibration.posthoc import PlattScaling
    ids, raw, cal = [], [], []
    for k in range(1, 5):
        val = sorted(folds["validation"][str(k)])
        test = sorted(t for t, f in folds["fold_of"].items() if f == k)
        zv = detection_logits(np.array([ans[t, question] for t in val], float), CLIP[model])
        zt = detection_logits(np.array([ans[t, question] for t in test], float), CLIP[model])
        yv = np.array([by_id[t]["label_binary"] for t in val])
        platt = PlattScaling().fit(zv, yv, val)
        raw.append(p_flaky(np.array([ans[t, question] for t in test], float)))
        cal.append(platt.apply(zt, test)[:, 1])
        ids += test
    return ids, {"raw": np.concatenate(raw), "platt": np.concatenate(cal)}


def per_fold(probs, y, fold_ids):
    return {m: {int(k): {key: _lean(p_flaky(p)[fold_ids == k], y[fold_ids == k])[key]
                         for key in ("auprc", "brier_skill")} for k in np.unique(fold_ids)}
            for m, p in probs.items()}


def score_head(model, dataset, question, ans, by_id, folds):
    ids, probs, fold_ids, params = pooled(model, dataset, question, ans, by_id, folds)
    rows = [by_id[t] for t in ids]
    cfg = {"task": "binary" if question == "flaky" else "sixway", "dataset": dataset,
           "name": f"{model} {dataset} {question}"}
    m = evaluate(cfg, rows, probs, {})
    if cfg["task"] == "sixway":
        from src.eval.metrics import multiclass_metrics
        cats = [r["category"] for r in rows]
        for meth, p in probs.items():
            m["methods"][meth]["sixway"] = multiclass_metrics(p, cats, CATEGORIES, folds=fold_ids)
    y = np.array([r["label_binary"] for r in rows])
    m["per_fold"] = per_fold(probs, y, fold_ids)
    m["calibration_params_per_fold"] = params
    return cfg, m


def main(out=OUT, models=tuple(MODELS)):
    data = {d: (LOADERS[d](), load_folds(d)) for d in {d for d, _ in HEADS}}
    by_id = {r["test_id"]: r for recs, _ in data.values() for r in recs}
    result, lines = {"clip": CLIP, "models": {}}, []
    for model in models:
        ans, cost = answers(model, out)
        result["models"][model] = {"spend_usd": cost, "heads": {}}
        for (d, q) in HEADS:
            cfg, m = score_head(model, d, q, ans, by_id, data[d][1])
            result["models"][model]["heads"][f"{d}/{q}"] = m
            lines += ["", f"## {model}: {d}, {'binary' if q == 'flaky' else 'six-way'} question "
                          f"({m['n_test']} tests, {m['n_flaky']} flaky)", "", summary_rows(cfg, m), "",
                      "Per fold (AUPRC / Brier skill):", "", "| Method | " + " | ".join(
                          f"Fold {k}" for k in range(1, 5)) + " |", "|---|" + "---|" * 4]
            for meth, fk in m["per_fold"].items():
                lines.append(f"| {meth} | " + " | ".join(
                    f"{fk[k]['auprc']:.3f} / {fk[k]['brier_skill']:.3f}" for k in range(1, 5)) + " |")
            print(f"scored {model} {d} {q}", flush=True)
    lines = ["# Zero-shot Clef, Clef-flash and Jev", "",
             "Calibration fitted per fold on validation ids only; test folds pooled. Raw = probabilities as "
             "returned. Baseline comparisons use raw AUPRC (project-clustered paired bootstrap, 1,000 resamples).",
             "", "| Model | Spend (USD) |", "|---|---|"] + [
        f"| {m} | {v['spend_usd']:.4f} |" for m, v in result["models"].items()] + lines
    Path(out).mkdir(parents=True, exist_ok=True)
    (Path(out) / "zeroshot.json").write_text(json.dumps(result, indent=1, default=float) + "\n", encoding="utf-8")
    (Path(out) / "zeroshot.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    main()
