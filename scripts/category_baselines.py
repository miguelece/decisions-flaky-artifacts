"""Write-up A16 [M14]: FlakeBench categorization baselines, length-only and length + surface features.

Two multinomial logistic regressions on FlakeBench's five flakiness causes, fitted per test fold on the flaky tests
of that fold's training portion (validation excluded, as `F4.flakebench_panel`'s training counts), on standardized
features of model input, as `scripts/reproflake_baselines.py` does for ReproFlake:

* Length-only: `src/features/length.py` (4 features);
* Length + surface features: those plus six hand-built surface features of the test code (how the snippet begins
  and ends; `src/features/boundary.py`), the detection baseline's feature set.

Raw probabilities only (no calibration). The non-flaky column is 0, so every statistic reads the five causes alone.

Rows for the categorization tables, scored by the scorers that made them, on the same 1,000 project resamples
(seed 20261013): per-category AUPRC among flaky tests (fold-averaged) and flaky-only macro-F1 (`F4.bootstrap`),
top-1 and top-2 accuracy on flaky tests (`F6.score_categorization`).

Paired differences, model minus baseline, on those resamples, for Kev-4B and the hosted models (Clef, Clef-flash,
Jev), raw and BCTS: flaky-only macro-F1 (`S.F1Bank`, S1's) and top-1 (`F6.topk_stats`). Kev-4B: the mean over seeds
42-44, and k/3 counts the seeds whose own 95% interval is above zero. Each difference is also read as A23 does
(90% interval against the signed-off SESOI: FlakeBench macro-F1 0.12, top-1 0.11). Each baseline is also set
against its floor (macro-F1: categories drawn at the training shares, S1's; top-1: the most common training cause).

A baseline is **close to Kev-4B** unless Kev-4B is ahead of it on both statistics and both methods: 95% interval
above zero, 3/3 seeds, and the 90% interval's lower bound at or above the SESOI. Then the "much better than
guessing" sentence is flagged for the project.

Before anything is written, the loaded models' points are checked against the published F4 macro-F1
(`results/per_category/per_category.json`) and F6 top-1 (`results/usefulness/usefulness.json`) to 1e-9.

    python scripts/category_baselines.py      # -> results/category_baselines/{category_baselines.json,category_baselines.md,predictions_*.csv}
"""
import csv
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data.inputs import model_input
from src.eval.bootstrap import project_resamples
from src.features.boundary import boundary_features
from src.features.length import length_features

OUT = ROOT / "results" / "category_baselines"
F4_JSON = ROOT / "results" / "per_category" / "per_category.json"
F6_JSON = ROOT / "results" / "usefulness" / "usefulness.json"
BASELINES = {"length": "Length-only", "length_surface": "Length + surface features"}
COMPARED = ("Kev-4B", "Clef", "Clef-flash", "Jev")
METHODS = ("raw", "bcts")
STATS = ("macro_f1", "top1")
SESOI = {"macro_f1": 0.12, "top1": 0.11}         # A23's fb_macro_f1 and fb_topk (A14, signed off 2026-11-02)
CHECK_TOL = 1e-9


def _module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- baselines

def features(texts):
    L = np.array([length_features(t) for t in texts], float)
    B = np.array([boundary_features(t) for t in texts], float)
    return {"length": L, "length_surface": np.hstack([L, B])}


def training_rows(panel, folds, k):
    """Flaky tests of fold k's training portion (not in its test fold, not in its validation set)."""
    val = set(folds["validation"][str(k)])
    return np.array([f != k and t not in val for t, f in zip(panel.ids, panel.fold)]) & panel.flaky


def fit_predict(X, y, train, test, n_labels):
    """Probabilities over all `n_labels` columns; columns of labels absent from training are 0."""
    sc = StandardScaler().fit(X[train])
    clf = LogisticRegression(max_iter=5000).fit(sc.transform(X[train]), y[train])
    P = np.zeros((int(test.sum()), n_labels))
    P[:, clf.classes_] = clf.predict_proba(sc.transform(X[test]))
    return P


def baseline_probs(panel, folds, X):
    P = np.zeros((len(panel.ids), len(panel.labels)))
    for k in panel.folds:
        test = panel.fold == k
        train = training_rows(panel, folds, k)
        assert np.all(panel.fold[train] != k)
        P[test] = fit_predict(X, panel.y, train, test, len(panel.labels))
    return P


# ---------------------------------------------------------------- paired differences

def interval(values, q):
    v = np.asarray(values, float)
    v = v[~np.isnan(v)]
    return [float(x) for x in np.quantile(v, q)]


def summarize(point, draws):
    return {"point": float(point), "ci95": interval(draws, [0.025, 0.975]), "ci90": interval(draws, [0.05, 0.95])}


def a23_verdict(ci90, ci95, sesoi):
    if -sesoi < ci90[0] and ci90[1] < sesoi:
        return "equivalent"
    if ci95[0] > 0 or ci95[1] < 0:
        return "different"
    return "inconclusive"


class Collector:
    """Flaky-only macro-F1 and top-1 of many probability matrices on every resample."""

    def __init__(self, panel, S, F6, matrices):
        self.panel, self.F6 = panel, F6
        self.keys = list(matrices)
        self.P = [matrices[k] for k in self.keys]
        preds = np.stack([S.argmax_labels(P, panel.cats) for P in self.P])
        self.bank = S.F1Bank(preds, panel.y, panel.flaky, panel.cats)
        self.floor = S.F1Bank(S.drawn_predictions(panel), panel.y, panel.flaky, panel.cats)
        self.flaky = panel.flaky.astype(float)
        first = {k: panel.cats[int(np.argsort(-panel.train_counts[k], kind="mergesort")[0])] for k in panel.folds}
        self.majority = np.zeros((len(panel.ids), len(panel.labels)))
        self.majority[np.arange(len(panel.ids)), [first[k] for k in panel.fold]] = 1.0

    def stats(self, w):
        f1 = self.bank.macro(w)
        top = [self.F6.topk_stats(P, self.panel.y, self.panel.cats, self.flaky, w)["top1"] for P in self.P]
        floor = {"macro_f1": float(self.floor.macro(w).mean()),
                 "top1": self.F6.topk_stats(self.majority, self.panel.y, self.panel.cats, self.flaky, w)["top1"]}
        return {"macro_f1": dict(zip(self.keys, map(float, f1))), "top1": dict(zip(self.keys, top)), "floor": floor}

    def run(self, resamples):
        n = len(self.panel.ids)
        self.point = self.stats(np.ones(n))
        self.draws = [self.stats(np.bincount(idx, minlength=n).astype(float)) for idx in resamples]
        return self

    def series(self, stat, key):
        return np.array([np.nan if d[stat][key] is None else d[stat][key] for d in self.draws], float)

    def floor_series(self, stat):
        return np.array([np.nan if d["floor"][stat] is None else d["floor"][stat] for d in self.draws], float)


def differences(col, models):
    """{model|method|baseline|stat: summary} of model minus baseline, and each baseline minus its floor."""
    out = {}
    for name in COMPARED:
        seeds = list(models[name]["per_seed"])
        for meth in METHODS:
            for b in BASELINES:
                for stat in STATS:
                    per = {str(s): (col.point[stat][(name, meth, s)] - col.point[stat][b],
                                    col.series(stat, (name, meth, s)) - col.series(stat, b)) for s in seeds}
                    mean_pt = float(np.mean([p for p, _ in per.values()]))
                    mean_dr = np.mean(np.stack([d for _, d in per.values()]), axis=0)
                    row = summarize(mean_pt, mean_dr)
                    row["per_seed"] = {s: summarize(p, d) for s, (p, d) in per.items()}
                    row["k_ahead"] = sum(v["ci95"][0] > 0 for v in row["per_seed"].values())
                    row["seeds"] = len(seeds)
                    row["a23"] = a23_verdict(row["ci90"], row["ci95"], SESOI[stat])
                    row["clear"] = is_clear(row, SESOI[stat])
                    out[f"{name}|{meth}|{b}|{stat}"] = row
    for b in BASELINES:
        for stat in STATS:
            out[f"{b}|floor|{stat}"] = summarize(col.point[stat][b] - col.point["floor"][stat],
                                                 col.series(stat, b) - col.floor_series(stat))
    return out


def is_clear(row, sesoi):
    """Ahead beyond doubt: 95% interval above zero, every seed's own interval above zero, 90% lower bound >= SESOI."""
    return bool(row["ci95"][0] > 0 and row["k_ahead"] == row["seeds"] and row["ci90"][0] >= sesoi)


def close_flags(diffs):
    """{baseline: [the Kev-4B cells that are not clear]}."""
    return {b: [f"{meth}|{stat}" for meth in METHODS for stat in STATS if not diffs[f"Kev-4B|{meth}|{b}|{stat}"]["clear"]]
            for b in BASELINES}


# ---------------------------------------------------------------- checks

def check_published(col, models):
    """The loaded models' macro-F1 and top-1 points against F4's and F6's saved results."""
    f4 = json.loads(F4_JSON.read_text(encoding="utf-8"))["datasets"]["FlakeBench"]["models"]
    f6 = json.loads(F6_JSON.read_text(encoding="utf-8"))["categorization"]["FlakeBench"]["models"]
    worst = 0.0
    for name in COMPARED:
        for meth in METHODS:
            seeds = list(models[name]["per_seed"])
            f1 = np.mean([col.point["macro_f1"][(name, meth, s)] for s in seeds])
            t1 = np.mean([col.point["top1"][(name, meth, s)] for s in seeds])
            for got, want, what in ((f1, f4[name][meth]["macro_f1"]["point"], "F4 macro-F1"),
                                    (t1, f6[name][meth]["top1"]["point"], "F6 top-1")):
                worst = max(worst, abs(got - want))
                if abs(got - want) > CHECK_TOL:
                    raise SystemExit(f"{name} {meth}: {what} {got} against published {want}")
    return worst


# ---------------------------------------------------------------- report

def c(s, nd=3):
    return f"{s['point']:.{nd}f} [{s['lo']:.{nd}f}, {s['hi']:.{nd}f}]"


def d(s, nd=3):
    lo, hi = s["ci95"]
    return f"{s['point']:+.{nd}f} [{lo:+.{nd}f}, {hi:+.{nd}f}]"


def report(r):
    cats = r["categories"]
    L = ["# A16: FlakeBench categorization baselines", "",
         "Two multinomial logistic regressions on the five flakiness causes, fitted per test fold on the flaky tests of "
         "that fold's training portion (validation excluded), on standardized features of model input: **length-only** "
         "(4 length features) and **length + surface features** (those plus six hand-built surface features of the test "
         "code: how the snippet begins and ends). Raw probabilities, no calibration. Scored on the 276 flaky tests by the "
         "scorers behind the categorization tables, on the same 1,000 project resamples.", "",
         f"Loaded models checked against the published F4 macro-F1 and F6 top-1: largest difference {r['check']:.1e}.", "",
         "## Rows for the per-category table", "",
         "Per-category AUPRC among flaky tests (fold-averaged) and flaky-only macro-F1; point [95% interval].", "",
         "| Model | Method | " + " | ".join(cats) + " | Flaky-only macro-F1 |",
         "|---|---|" + "---|" * len(cats) + "---|"]
    for b, name in BASELINES.items():
        t = r["tables"][b]["f4"]
        L.append(f"| {name} | raw | " + " | ".join(c(t[f"{x}|auprc_flaky_only_fold_mean"]) for x in cats)
                 + f" | {c(t['macro_f1'])} |")
    L += ["", "## Rows for the top-1 / top-2 table", "", "| Model | Method | Top-1 | Top-2 |", "|---|---|---|---|"]
    for b, name in BASELINES.items():
        t = r["tables"][b]["f6"]
        L.append(f"| {name} | raw | {c(t['top1'])} | {c(t['top2'])} |")
    L += ["", "## Each baseline against its floor", "",
          "Macro-F1 against categories drawn at each test fold's training shares (S1's floor, "
          f"{r['floor_points']['macro_f1']:.3f}); top-1 against always answering the most common training cause "
          f"({r['floor_points']['top1']:.3f}). Difference [95% interval].", "",
          "| Baseline | Macro-F1 minus floor | Top-1 minus floor |", "|---|---|---|"]
    for b, name in BASELINES.items():
        L.append(f"| {name} | {d(r['differences'][f'{b}|floor|macro_f1'])} | {d(r['differences'][f'{b}|floor|top1'])} |")
    L += ["", "## Models minus each baseline", "",
          "Paired on the same resamples. Kev-4B: mean over seeds 42-44, k/3 = seeds whose own 95% interval is above "
          f"zero. A23's reading: the 90% interval against the SESOI (macro-F1 {SESOI['macro_f1']}, top-1 "
          f"{SESOI['top1']}; A14, signed off).", ""]
    for b, bname in BASELINES.items():
        L += [f"**Minus {bname}**", "", "| Model | Method | Macro-F1 difference | k/3 | A23 | Top-1 difference | k/3 | A23 |",
              "|---|---|---|---|---|---|---|---|"]
        for name in COMPARED:
            for meth in METHODS:
                cells = []
                for stat in STATS:
                    x = r["differences"][f"{name}|{meth}|{b}|{stat}"]
                    k = f"{x['k_ahead']}/3" if x["seeds"] > 1 else "—"
                    cells += [d(x), k, x["a23"]]
                L.append(f"| {name} | {'BCTS' if meth == 'bcts' else meth} | " + " | ".join(cells) + " |")
        L.append("")
    L += ["## Close to Kev-4B?", "",
          "A baseline is close to Kev-4B unless Kev-4B is ahead of it on both statistics and both methods: 95% interval "
          "above zero, 3/3 seeds, and the 90% interval's lower bound at or above the SESOI.", ""]
    names = {"macro_f1": "flaky-only macro-F1", "top1": "top-1", "raw": "raw", "bcts": "BCTS"}
    for b, name in BASELINES.items():
        cells = r["close"][b]
        if not cells:
            L.append(f"- **{name}:** not close: Kev-4B is clearly ahead on every cell.")
            continue
        why = []
        for cell in cells:
            meth, stat = cell.split("|")
            x = r["differences"][f"Kev-4B|{meth}|{b}|{stat}"]
            why.append(f"{names[meth]} {names[stat]}, {d(x)}, {x['k_ahead']}/3, 90% lower bound "
                       f"{x['ci90'][0]:+.3f} against the SESOI {SESOI[stat]}")
        L.append(f"- **{name}:** Kev-4B is not clearly ahead on " + "; ".join(why)
                 + ". Under the rule this flags the \"much better than guessing\" sentence.")
    return "\n".join(L) + "\n"


def main(out=OUT):
    F4 = _module("per_category")
    F6 = _module("usefulness")
    S = _module("writeup_statistics")
    panel, by_id, folds = F4.flakebench_panel()
    models = F4.flakebench_models(panel, by_id, folds, default=False)
    texts = [str(model_input(by_id[t])) for t in panel.ids]
    X = features(texts)
    probs = {b: baseline_probs(panel, folds, X[b]) for b in BASELINES}
    resamples = list(project_resamples(panel.groups))

    tables = {}
    for b in BASELINES:
        tables[b] = {"f4": F4.bootstrap(panel, {"fit": probs[b]}, resamples),
                     "f6": F6.score_categorization(panel, {BASELINES[b]: {"kind": "baseline",
                                                                          "per_seed": {"fit": {"raw": probs[b]}}}},
                                                   resamples)["models"][BASELINES[b]]["raw"]}
        print(f"{b}: macro-F1 {tables[b]['f4']['macro_f1']['point']:.3f}, top-1 {tables[b]['f6']['top1']['point']:.3f}",
              flush=True)

    matrices = {b: probs[b] for b in BASELINES}
    for name in COMPARED:
        for meth in METHODS:
            for s, dd in models[name]["per_seed"].items():
                matrices[(name, meth, s)] = dd[meth]
    col = Collector(panel, S, F6, matrices).run(resamples)
    worst = check_published(col, models)
    for b in BASELINES:
        for stat, got in (("macro_f1", tables[b]["f4"]["macro_f1"]["point"]), ("top1", tables[b]["f6"]["top1"]["point"])):
            if abs(col.point[stat][b] - got) > CHECK_TOL:
                raise SystemExit(f"{b} {stat}: collector {col.point[stat][b]} against the table scorer {got}")
    diffs = differences(col, models)
    cats = [panel.labels[k] for k in panel.cats]
    result = {"n_flaky": int(panel.flaky.sum()), "categories": cats, "check": worst, "sesoi": SESOI,
              "train_flaky_per_fold": {str(k): int(training_rows(panel, folds, k).sum()) for k in panel.folds},
              "floor_points": col.point["floor"], "tables": tables, "differences": diffs, "close": close_flags(diffs)}
    out.mkdir(parents=True, exist_ok=True)
    for b in BASELINES:
        with open(out / f"predictions_{b}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["test_id", "fold", "category", *(f"p_{x}" for x in cats)])
            for t, k, y, p in zip(panel.ids, panel.fold, panel.y, probs[b]):
                if y in panel.cats:
                    w.writerow([t, int(k), panel.labels[y], *(repr(float(p[x])) for x in panel.cats)])
    (out / "category_baselines.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    (out / "category_baselines.md").write_text(report(result), encoding="utf-8")
    print(f"close: {result['close']}")
    return result


if __name__ == "__main__":
    main()
