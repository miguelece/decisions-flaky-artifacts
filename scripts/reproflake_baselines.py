"""ReproFlake baselines on the frozen folds (`data/processed/folds/reproflake.json`).

Four-way (ID, OD, NIO, TD), each test fold using its own training set (training ids, validation excluded):

* floors for macro-F1 (`src/eval/metrics.py::category_prior_baselines`): always the most common training
  category, and categories drawn at the training shares (mean and SD over 1,000 draws);
* length-only (`src/features/length.py`) and length + surface features (`src/features/boundary.py`) multinomial logistic
  regression, standardized, fitted per fold as `scripts/length_baselines.py` does for the binary task.

Reported per baseline: four-way macro-F1 (pooled, with a 95% project-cluster interval, and the per-fold mean),
accuracy, per-category AUPRC with the base rate beside it, and a three-way column (2026-10-20): macro-F1 over
ID, OD and TD on the tests of those three categories, argmax over their three probabilities
(`flaky_only_macro_f1` with NIO in the role of the dropped label). NIO is flagged: fold 1 tests 100 of its 105
tests with 5 in training (`results/reproflake/folds/draft.json`).

    python scripts/reproflake_baselines.py   # -> results/reproflake/baselines/baselines.{json,md}, predictions_<name>.csv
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

from src.data.datasets import read_jsonl
from src.data.folds import load_folds, project_key
from src.data.inputs import model_input
from src.eval.bootstrap import cluster_bootstrap
from src.eval.metrics import category_prior_baselines, flaky_only_macro_f1, macro_f1, per_category_auprc
from src.features.boundary import boundary_features
from src.features.length import length_features

TESTS = ROOT / "data/processed/reproflake/tests.jsonl"
OUT = ROOT / "results/reproflake/baselines"
CATEGORIES = ["ID", "OD", "NIO", "TD"]
NONE = "__none__"                     # no label is dropped: the four-way metrics use every category


def load():
    frozen = load_folds("reproflake")
    by_id = {r["test_id"]: r for r in read_jsonl(TESTS)}
    ids = sorted(frozen["fold_of"])
    fold = np.array([frozen["fold_of"][t] for t in ids])
    val = {k: set(v) for k, v in frozen["validation"].items()}
    train = {k: np.array([f != k and t not in val[str(k)] for t, f in zip(ids, fold)]) for k in range(1, 5)}
    return ids, [by_id[t] for t in ids], fold, train


def fit_predict(X, y, train, test):
    """Class probabilities in CATEGORIES order; a category absent from training gets 0."""
    sc = StandardScaler().fit(X[train])
    clf = LogisticRegression(max_iter=5000).fit(sc.transform(X[train]), y[train])
    P = np.zeros((test.sum(), len(CATEGORIES)))
    P[:, clf.classes_] = clf.predict_proba(sc.transform(X[test]))
    return P


def scores(P, y_lab, fold, groups):
    """Four-way and three-way metrics of probabilities `P` (CATEGORIES order) for labels `y_lab`."""
    yi = np.array([CATEGORIES.index(v) for v in y_lab])
    pred = P.argmax(1)
    labels = list(range(len(CATEGORIES)))
    f4 = macro_f1(yi, pred, labels, fold)
    ci = cluster_bootstrap(lambda i: macro_f1(yi[i], pred[i], labels)["pooled"], groups)
    three = flaky_only_macro_f1(P, y_lab, CATEGORIES, nonflaky="NIO", folds=fold)
    keep = y_lab != "NIO"
    ci3 = cluster_bootstrap(lambda i: flaky_only_macro_f1(P[keep][i], y_lab[keep][i], CATEGORIES,
                                                          nonflaky="NIO")["pooled"], groups[keep])
    au = per_category_auprc(P, y_lab, CATEGORIES, nonflaky=NONE)
    return {"macro_f1": f4["pooled"], "macro_f1_ci": [ci["lo"], ci["hi"]], "macro_f1_per_fold": f4["per_fold"],
            "macro_f1_per_fold_mean": f4["per_fold_mean"], "accuracy": float((pred == yi).mean()),
            "macro_f1_three_way": three["pooled"], "macro_f1_three_way_ci": [ci3["lo"], ci3["hi"]],
            "per_category_auprc": au["per_category"], "mean_auprc": au["mean"]}


def main():
    ids, recs, fold, train = load()
    y_lab = np.array([r["category"] for r in recs], dtype=object)
    y = np.array([CATEGORIES.index(v) for v in y_lab])
    groups = np.array([project_key(r["project"]) for r in recs])
    texts = [str(model_input(r)) for r in recs]
    train_labels = {k: y_lab[train[k]] for k in range(1, 5)}
    floors = category_prior_baselines(y_lab, train_labels, CATEGORIES, nonflaky=NONE, folds=fold)
    floors3 = category_prior_baselines(y_lab, {k: v[v != "NIO"] for k, v in train_labels.items()}, CATEGORIES,
                                       nonflaky="NIO", folds=fold)
    out = {"n": len(ids), "by_category": {c: int((y_lab == c).sum()) for c in CATEGORIES},
           "base_rates": {c: float((y_lab == c).mean()) for c in CATEGORIES},
           "train_by_fold": {k: {c: int((train_labels[k] == c).sum()) for c in CATEGORIES} for k in range(1, 5)},
           "floors": {"four_way": floors, "three_way_id_od_td": floors3}, "baselines": {}}
    L = np.array([length_features(t) for t in texts], float)
    B = np.array([boundary_features(t) for t in texts], float)
    OUT.mkdir(parents=True, exist_ok=True)
    for name, X in (("length", L), ("length+boundary", np.hstack([L, B]))):
        P = np.zeros((len(ids), len(CATEGORIES)))
        for k in range(1, 5):
            test = fold == k
            P[test] = fit_predict(X, y, train[k], test)
        out["baselines"][name] = scores(P, y_lab, fold, groups)
        with open(OUT / f"predictions_{name.replace('+', '_plus_')}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["test_id", "fold", "category", *(f"p_{c}" for c in CATEGORIES)])
            for t, k, c, p in zip(ids, fold, y_lab, P):
                w.writerow([t, int(k), c, *(repr(float(v)) for v in p)])
        r = out["baselines"][name]
        print(f"{name:16} macro-F1 {r['macro_f1']:.3f} [{r['macro_f1_ci'][0]:.3f}, {r['macro_f1_ci'][1]:.3f}]  "
              f"3-way {r['macro_f1_three_way']:.3f}  acc {r['accuracy']:.3f}  AUPRC "
              + " ".join(f"{c} {v['auprc']:.3f}" for c, v in r["per_category_auprc"].items()), flush=True)
    (OUT / "baselines.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8")
    report(out)


def report(out):
    f4, f3 = out["floors"]["four_way"], out["floors"]["three_way_id_od_td"]
    L = ["# ReproFlake baselines", "",
         f"{out['n']} tests: " + ", ".join(f"{c} {n}" for c, n in out["by_category"].items()) +
         ". NIO: fold 1 tests 100 of 105 with 5 in training.", "",
         "| Baseline | Macro-F1 four-way [95% CI] | Per-fold mean | Macro-F1 ID/OD/TD [95% CI] | Accuracy | "
         "AUPRC ID / OD / NIO / TD (base rate) |", "|---|---|---|---|---|---|",
         f"| Floor: most common training category | {f4['majority']:.3f} | — | {f3['majority']:.3f} | "
         f"{out['base_rates']['ID']:.3f} | base rates only |",
         f"| Floor: draws at training shares | {f4['prior_shares']:.3f} ± {f4['prior_shares_sd']:.3f} | — | "
         f"{f3['prior_shares']:.3f} ± {f3['prior_shares_sd']:.3f} | — | — |"]
    for name, r in out["baselines"].items():
        au = " / ".join(f"{v['auprc']:.3f} ({v['base_rate']:.3f})" for v in r["per_category_auprc"].values())
        L.append(f"| {name} | {r['macro_f1']:.3f} [{r['macro_f1_ci'][0]:.3f}, {r['macro_f1_ci'][1]:.3f}] | "
                 f"{r['macro_f1_per_fold_mean']:.3f} | {r['macro_f1_three_way']:.3f} "
                 f"[{r['macro_f1_three_way_ci'][0]:.3f}, {r['macro_f1_three_way_ci'][1]:.3f}] | "
                 f"{r['accuracy']:.3f} | {au} |")
    (OUT / "baselines.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
