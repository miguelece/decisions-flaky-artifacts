"""Follow-up, L7 (the project decisions of 2026-11-24): per-category F1 against training
count per fold, descriptive only. CPU only, from saved predictions; nothing is retrained or re-queried.

For each dataset's trained category models (FlakeBench's flaky-only five-category task, `F4.FB_TRAINED`; ReproFlake's
four-way task, `T7.TRAINED`), raw and BCTS as F4 loads and calibrates them (`flakebench_models`, `reproflake_models`;
FlakeBench `bcts` is the fix_absent fit, `bcts_default` is not used), per test fold k and category c:
* F1 of c on fold k's tests, as F4 defines it (`F4._prf`, `Scorer.stats`): the prediction is the argmax over the
  flaky categories' probabilities, on the flaky tests (on ReproFlake every test is flaky); F1 = 2 tp / (predicted +
  positives), 0 when c has positives and is never predicted, undefined (None) when fold k has no test of c;
* c's count in fold k's training portion (test fold and validation set excluded; `panel.train_counts`, as L3).
Fine-tuned models have three seeds: F1 per seed, the seed mean and SD (ddof=1, as F4).

Per model and method, the Spearman rank correlation (average ranks for ties) between training count and seed-mean
F1 over the (fold, category) cells where c has test positives in fold k, with the number of cells; and one pooled
over all trained models' cells. Undefined with fewer than `MIN_CELLS` cells or a constant variable. Descriptive
only: no significance test, no interval, no verdict. Hosted zero-shot models (no training set) and ReproFlake's
length-only baseline are listed as excluded.

The script stops unless, for every model, method and seed, the per-fold counts pooled over the four folds reproduce
F4's saved pooled macro-F1 and per-category F1 (`results/per_category/per_category.json`) to 1e-9, F4's trained models are
exactly these, the training counts equal L3's saved ones (`results/label_conflicts/conflict_counts.json`) and the test counts F4's.

    python scripts/category_f1.py      # -> results/label_conflicts/l7.{json,md}
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

OUT = ROOT / "results" / "label_conflicts"
F4_JSON = ROOT / "results" / "per_category" / "per_category.json"
L3_JSON = OUT / "conflict_counts.json"
METHODS = ("raw", "bcts")
DATASETS = ("FlakeBench", "ReproFlake")
MIN_CELLS = 3
TOL = 1e-9
BARRED = ("issue", "T4", "A22",
          "review", "Review", "P6", "lesson", "Lesson", "pass_")


def _module(name):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- pure functions

def f1(tp, npred, npos):
    """F1 of one class (F4's `_prf`, sklearn's zero_division=0): None without a positive, 0 when never predicted."""
    if npos <= 0:
        return None
    return 2 * tp / (npred + npos)


def tally(pred, y, fold, cats, folds):
    """Per fold, (tp, predicted, positives) per class in `cats` order, as int lists keyed by str(fold)."""
    pred, y, fold = np.asarray(pred), np.asarray(y), np.asarray(fold)
    out = {}
    for k in folds:
        m = fold == k
        out[str(k)] = {"tp": [int(np.sum(m & (pred == c) & (y == c))) for c in cats],
                       "npred": [int(np.sum(m & (pred == c))) for c in cats],
                       "npos": [int(np.sum(m & (y == c))) for c in cats]}
    return out


def pooled(t):
    """Per class F1 with the folds' counts summed, and their macro mean counting an undefined class as 0 (F4)."""
    tp, npred, npos = (np.sum([t[k][q] for k in t], axis=0) for q in ("tp", "npred", "npos"))
    per = [f1(*v) for v in zip(tp.tolist(), npred.tolist(), npos.tolist())]
    return per, float(np.mean([0.0 if v is None else v for v in per]))


def spearman(x, y):
    """Spearman's rho with average ranks for ties; None with fewer than MIN_CELLS pairs or a constant variable."""
    if len(x) < MIN_CELLS:
        return None
    rx, ry = rankdata(x, method="average"), rankdata(y, method="average")
    if np.ptp(rx) == 0 or np.ptp(ry) == 0:
        return None
    return float(np.corrcoef(rx, ry)[0, 1])


def cells(f1_table, train, npos):
    """(training counts, F1) over the (fold, category) cells with test positives. `f1_table` and `train` are
    {fold: {category: value}}; `npos` is {fold: {category: test positives}}."""
    x, y = [], []
    for k in sorted(f1_table):
        for c in f1_table[k]:
            if npos[k][c] > 0:
                x.append(train[k][c])
                y.append(f1_table[k][c])
    return x, y


def correlate(f1_table, train, npos):
    x, y = cells(f1_table, train, npos)
    return {"rho": spearman(x, y), "n": len(x)}


def count_table(panel, counts):
    """{str(fold): {category: int}} of per-fold count arrays over `panel.cats`."""
    names = [panel.labels[c] for c in panel.cats]
    return {str(k): dict(zip(names, map(int, counts[k]))) for k in sorted(counts)}


def train_table(panel):
    return count_table(panel, panel.train_counts)


# ---------------------------------------------------------------- one model, one dataset

def summarise(counts, names):
    """From {seed: tally}: per fold and category the per-seed F1, its mean and SD, and the pooled macro-F1 per seed."""
    seeds = list(counts)
    folds = list(next(iter(counts.values())))
    table = {}
    for k in folds:
        table[k] = {}
        for i, c in enumerate(names):
            per = {s: f1(counts[s][k]["tp"][i], counts[s][k]["npred"][i], counts[s][k]["npos"][i]) for s in seeds}
            vals = list(per.values())
            defined = None not in vals
            table[k][c] = {"mean": float(np.mean(vals)) if defined else None,
                           "sd": float(np.std(vals, ddof=1)) if defined and len(vals) > 1 else None,
                           "per_seed": per}
    macro = {s: pooled(counts[s])[1] for s in seeds}
    per_cat = {s: dict(zip(names, pooled(counts[s])[0])) for s in seeds}
    return {"f1": table, "pooled_f1": per_cat,
            "macro_f1_pooled": {"per_seed": macro, "mean": float(np.mean(list(macro.values())))}}


def score_dataset(panel, models):
    """Every trained model's per-fold counts and F1 on `panel`; the other models listed as excluded."""
    names = [panel.labels[c] for c in panel.cats]
    m = panel.flaky
    y, fold = panel.y[m], panel.fold[m]
    npos = count_table(panel, {k: [np.sum((y == c) & (fold == k)) for c in panel.cats] for k in panel.folds})
    train = train_table(panel)
    out = {"categories": names, "train": train, "test_positives": npos, "models": {}, "excluded": {}}
    for name, mod in models.items():
        if mod["kind"] != "fine-tuned":
            out["excluded"][name] = ("zero-shot: no training set" if mod["kind"] == "zero-shot"
                                     else "length-only baseline, not a trained category model")
            continue
        out["models"][name] = {}
        for meth in METHODS:
            counts = {}
            for s, d in mod["per_seed"].items():
                P = np.asarray(d[meth], float)[m]
                pred = np.asarray(panel.cats)[P[:, panel.cats].argmax(1)]
                counts[str(s)] = tally(pred, y, fold, panel.cats, panel.folds)
            entry = {"counts": counts, **summarise(counts, names)}
            means = {k: {c: v["mean"] for c, v in entry["f1"][k].items()} for k in entry["f1"]}
            entry["spearman"] = correlate(means, train, npos)
            out["models"][name][meth] = entry
    out["pooled_spearman"] = {}
    for meth in METHODS:
        x, y_ = [], []
        for name in out["models"]:
            e = out["models"][name][meth]["f1"]
            a, b = cells({k: {c: v["mean"] for c, v in e[k].items()} for k in e}, train, npos)
            x += a
            y_ += b
        out["pooled_spearman"][meth] = {"rho": spearman(x, y_), "n": len(x)}
    return out


# ---------------------------------------------------------------- checks, render, main

def _close(a, b):
    if a is None or b is None:
        return a is None and b is None
    return abs(a - b) <= TOL


def checks(result, f4, l3):
    """Every way the saved result can disagree with itself, F4's saved scores or L3's counts; [] when none."""
    bad = []
    for ds in DATASETS:
        r, f = result["datasets"][ds], f4["datasets"][ds]
        trained = {n for n, m in f["models"].items() if m["kind"] == "fine-tuned"}
        if set(r["models"]) != trained:
            bad.append(f"{ds}: trained models {sorted(r['models'])} != F4's {sorted(trained)}")
        if set(r["excluded"]) != set(f["models"]) - trained:
            bad.append(f"{ds}: excluded {sorted(r['excluded'])} != F4's others")
        if r["train"] != l3[ds]["train"]:
            bad.append(f"{ds}: training counts differ from L3's")
        for c in r["categories"]:
            if any(r["test_positives"][k][c] != f["facts"][c]["per_fold"][k] for k in r["test_positives"]):
                bad.append(f"{ds} {c}: test counts differ from F4's")
        for name, by_meth in r["models"].items():
            for meth in METHODS:
                e, fm = by_meth[meth], f["models"].get(name, {}).get(meth)
                if fm is None:
                    bad.append(f"{ds} {name} {meth}: not in F4")
                    continue
                if set(e["counts"]) != set(fm["macro_f1"]["per_seed"]):
                    bad.append(f"{ds} {name} {meth}: seeds differ from F4's")
                    continue
                again = summarise(e["counts"], r["categories"])
                if again != {k: e[k] for k in again}:
                    bad.append(f"{ds} {name} {meth}: F1 not as recomputed from the counts")
                for s, t in e["counts"].items():
                    if any(t[k]["npos"] != [r["test_positives"][k][c] for c in r["categories"]] for k in t):
                        bad.append(f"{ds} {name} {meth} seed {s}: positives differ")
                    per, macro = pooled(t)
                    if not _close(macro, fm["macro_f1"]["per_seed"][s]):
                        bad.append(f"{ds} {name} {meth} seed {s}: macro-F1 {macro} != F4's {fm['macro_f1']['per_seed'][s]}")
                    for c, v in zip(r["categories"], per):
                        if not _close(v, fm[f"{c}|f1"]["per_seed"][s]):
                            bad.append(f"{ds} {name} {meth} seed {s} {c}: F1 {v} != F4's")
                if not _close(e["macro_f1_pooled"]["mean"], fm["macro_f1"]["point"]):
                    bad.append(f"{ds} {name} {meth}: mean macro-F1 != F4's point")
                means = {k: {c: v["mean"] for c, v in e["f1"][k].items()} for k in e["f1"]}
                if correlate(means, r["train"], r["test_positives"]) != e["spearman"]:
                    bad.append(f"{ds} {name} {meth}: correlation not as recomputed")
        for meth in METHODS:
            xs, ys = [], []
            for name in r["models"]:
                e = r["models"][name][meth]["f1"]
                a, b = cells({k: {c: v["mean"] for c, v in e[k].items()} for k in e}, r["train"], r["test_positives"])
                xs += a
                ys += b
            if {"rho": spearman(xs, ys), "n": len(xs)} != r["pooled_spearman"][meth]:
                bad.append(f"{ds} {meth}: pooled correlation not as recomputed")
    return bad


def barred(text):
    return [w for w in BARRED if w in text]


def _num(v, nd=3):
    return "—" if v is None else f"{v:.{nd}f}"


def render(result):
    L = ["# Follow-up: per-category F1 against training count (L7)", "",
         "Generated by `python scripts/category_f1.py` from the saved predictions (the project decisions of 2026-11-24). "
         "It asks whether categories with few training examples score worse. **Descriptive only:** no "
         "significance test, no interval and no verdict.", "",
         "**How.** Trained category models only, raw and BCTS (refitted per fold on the validation set, as in "
         "`results/per_category/per_category.json`). For each test fold and category: the category's F1 on that fold's "
         "tests, where the prediction is the most probable flaky category (FlakeBench: five flaky categories, on its "
         "flaky tests; ReproFlake: the four categories), and the category's count in that fold's training portion "
         "(test fold and validation set excluded). Cells read \"F1 (training count)\"; F1 is the mean over the three "
         "seeds; \"—\" where the fold tests no example of the category. A category that has test examples but is "
         "never predicted scores 0. Pooled over the four folds and averaged over categories, these F1 values "
         "reproduce the saved macro-F1 of every model, method and seed.", "",
         "**Correlation.** Spearman's rank correlation (ties at their average rank) between training count and "
         "seed-mean F1, over the fold-category cells with test examples; n is the number of cells. The pooled row "
         "joins every trained model's cells, so the same training counts repeat once per model. Cells share folds, "
         "categories and models, so they are not independent; the numbers describe these cells only.", ""]
    for ds in DATASETS:
        d = result["datasets"][ds]
        folds = list(d["train"])
        L += [f"## {ds}", "", "Training count / test examples per fold:", "",
              "| Category | " + " | ".join(f"fold {k}" for k in folds) + " |", "|---|" + "---|" * len(folds)]
        for c in d["categories"]:
            L.append(f"| {c} | " + " | ".join(f"{d['train'][k][c]} / {d['test_positives'][k][c]}" for k in folds) + " |")
        L.append("")
        for meth in METHODS:
            L += [f"**{ds}, {'raw' if meth == 'raw' else 'BCTS'}: F1 (training count).**", "",
                  "| Model | Category | " + " | ".join(f"fold {k}" for k in folds) + " |",
                  "|---|---|" + "---|" * len(folds)]
            for name, by_meth in d["models"].items():
                e = by_meth[meth]["f1"]
                for c in d["categories"]:
                    L.append(f"| {name} | {c} | " + " | ".join(f"{_num(e[k][c]['mean'])} ({d['train'][k][c]})"
                                                              for k in folds) + " |")
            L.append("")
        L += [f"**{ds}: Spearman correlation of training count and F1.**", "",
              "| Model | raw rho (n) | BCTS rho (n) |", "|---|---|---|"]
        for name, by_meth in d["models"].items():
            L.append(f"| {name} | " + " | ".join(f"{_num(by_meth[m]['spearman']['rho'], 2)} "
                                                 f"({by_meth[m]['spearman']['n']})" for m in METHODS) + " |")
        p = d["pooled_spearman"]
        L += ["| all trained models, pooled | " + " | ".join(f"{_num(p[m]['rho'], 2)} ({p[m]['n']})" for m in METHODS)
              + " |", "",
              "Not included: " + "; ".join(f"{n} ({why})" for n, why in d["excluded"].items()) + ".", ""]
    return "\n".join(L)


def main(out=OUT):
    F4 = _module("per_category")
    T7 = _module("reproflake_scores")
    fbp, by_id, folds = F4.flakebench_panel()
    rfp, data = F4.reproflake_panel(T7)
    result = {"min_cells": MIN_CELLS, "datasets": {
        "FlakeBench": score_dataset(fbp, F4.flakebench_models(fbp, by_id, folds, default=False)),
        "ReproFlake": score_dataset(rfp, F4.reproflake_models(rfp, data, T7))}}
    bad = checks(result, json.loads(F4_JSON.read_text(encoding="utf-8")),
                 json.loads(L3_JSON.read_text(encoding="utf-8"))["l3"])
    if bad:
        raise SystemExit(f"L7: checks failed: {bad}")
    md, js = render(result), json.dumps(result, indent=1, ensure_ascii=False) + "\n"
    barred_found = barred(md + js)
    if barred_found:
        raise SystemExit(f"L7: barred words in the shared output: {barred_found}")
    out.mkdir(parents=True, exist_ok=True)
    (out / "category_f1.json").write_text(js, encoding="utf-8")
    (out / "category_f1.md").write_text(md, encoding="utf-8")
    return result


if __name__ == "__main__":
    main()
