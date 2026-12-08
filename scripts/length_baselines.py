"""Length-only and length-plus-surface-features logistic regression baselines.

Features come from model input (`src/features/length.py`, `src/features/boundary.py`). Logistic
regression on standardized features, class weights off.

Folds ("fresh"): the frozen project-disjoint folds (`load_folds`). Train on the fold's training portion only; its
validation portion is left for calibration, as every later model will.
Every metric comes from `src/eval/metrics.py`: pooled over folds (with project-cluster 95% intervals) and per fold.
Per-test predictions go to results/length_baselines/predictions_<dataset>_<folds>_<baseline>.csv for the stage-1
detection table's paired comparisons.

    python scripts/length_baselines.py
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data.datasets import load_flakebench, load_idoft
from src.data.folds import load_folds, project_key
from src.data.inputs import model_input
from src.eval.bootstrap import cluster_bootstrap
from src.eval.metrics import binary_metrics
from src.features.boundary import BOUNDARY_FEATURES, boundary_features
from src.features.length import LENGTH_FEATURES, length_features

OUT = ROOT / "results" / "length_baselines"
REPORTED = ("mcc", "auprc", "ece_flaky_class", "ece_top_label", "brier_skill", "signed_gap_flaky_class",
            "signed_gap_top_label", "brier_resolution", "n", "n_flaky", "n_pred_flaky")
WITH_CI = ("auprc", "brier_skill", "ece_flaky_class", "signed_gap_flaky_class")


def fit_predict(X, y, train, test):
    sc = StandardScaler().fit(X[train])
    clf = LogisticRegression(max_iter=5000).fit(sc.transform(X[train]), y[train])
    return clf.predict_proba(sc.transform(X[test]))[:, 1]


def evaluate(name, ids, y, groups, fold, p):
    pooled = binary_metrics(p, y)
    out = {"pooled": {k: pooled[k] for k in REPORTED}, "ci": {}, "per_fold": {}}
    for key in WITH_CI:
        ci = cluster_bootstrap(lambda i, key=key: binary_metrics(p[i], y[i])[key], groups)
        out["ci"][key] = [ci["lo"], ci["hi"], ci["dropped"]]
    for k in sorted(set(fold)):
        m = binary_metrics(p[fold == k], y[fold == k])
        out["per_fold"][int(k)] = {key: m[key] for key in REPORTED}
    path = OUT / f"predictions_{name}.csv"
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["test_id", "fold", "label", "p_flaky"])
        for t, k, lab, q in zip(ids, fold, y, p):
            w.writerow([t, int(k), int(lab), repr(float(q))])
    return out


def run(dataset, records, scheme):
    by_id = {r["test_id"]: r for r in records}
    frozen = load_folds(dataset)
    ids = sorted(frozen["fold_of"])
    test_fold = np.array([frozen["fold_of"][t] for t in ids])
    splits = []
    for k in range(1, 5):
        val = set(frozen["validation"][str(k)])
        splits.append((k, np.array([f != k and t not in val for t, f in zip(ids, test_fold)]), test_fold == k))
    texts = [str(model_input(by_id[t])) for t in ids]
    y = np.array([by_id[t]["label_binary"] for t in ids])
    groups = np.array([project_key(by_id[t]["project"]) for t in ids])
    L = np.array([length_features(t) for t in texts], float)
    B = np.array([boundary_features(t) for t in texts], float)
    results = {}
    for base, X in (("length", L), ("length+boundary", np.hstack([L, B]))):
        p = np.zeros(len(y))
        for k, train, test in splits:
            p[test] = fit_predict(X, y, train, test)
        tag = f"{dataset}_{scheme}_{base.replace('+', '_plus_')}"
        results[base] = evaluate(tag, ids, y, groups, test_fold, p)
        r = results[base]
        print(f"{dataset:10s} {scheme:9s} {base:16s} AUPRC {r['pooled']['auprc']:.3f} "
              f"[{r['ci']['auprc'][0]:.3f}, {r['ci']['auprc'][1]:.3f}]  MCC {r['pooled']['mcc']:.3f}  "
              f"ECE {r['pooled']['ece_flaky_class']:.4f}  BSS {r['pooled']['brier_skill']:.4f}  "
              f"gap {r['pooled']['signed_gap_flaky_class']:+.4f}  base rate {y.mean():.4f}", flush=True)
    return {"n": len(ids), "flaky_rate": float(y.mean()), "features": {"length": list(LENGTH_FEATURES),
            "boundary": list(BOUNDARY_FEATURES)}, "baselines": results}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    fb, idoft = load_flakebench(), load_idoft()
    out = {"model": "LogisticRegression(max_iter=5000), standardized features, class weights off",
           "runs": {"flakebench/fresh": run("flakebench", fb, "fresh"),
                    "idoft/fresh": run("idoft", idoft, "fresh")}}
    (OUT / "length_baselines.json").write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
