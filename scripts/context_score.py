"""The context runs scored against their own test-only runs.

The same metrics as the test-only runs, each model compared with its own test-only
run by project-clustered paired bootstrap (k/3 for Kev), and length-only recomputed on the longer input beside the
test-only one. `results/context/context.md` gets the paired table per dataset and the callee-resolution statistics
(`resolution_<ds>.json`, `lengths_<ds>.json`).

Scoring, unchanged from the test-only tables:
* ReproFlake, four-way (`scripts/reproflake_scores.py`): per run, the four test folds pooled (each test
  once), raw and BCTS (`fix_absent=True`, refitted per fold on that fold's validation ids only; ADR 0002). Metrics:
  four-way macro-F1, ID/OD/TD macro-F1, per-category AUPRC, multi-class Brier skill (reference: a constant forecast
  at the fold's training shares) and Brier resolution (sum over classes). BCTS is primary, raw beside it.
  Per-category AUPRC is also averaged within folds (pooled BCTS
  AUPRC mixes four separately calibrated folds), for ID, OD and TD; NIO's fold average is not meaningful (one fold
  holds 100 of its 105 tests).
* IDoFT, binary (for Kev, pooled with `scripts/laya_sweeps.py::pooled_probs`; for Jev,
  `scripts/hosted_zeroshot_score.py::pooled`): AUPRC, Brier skill (reference: the evaluated set's flaky rate) and Brier
  resolution, raw and after Platt refitted per fold on validation ids only. Raw AUPRC and Platt Brier skill and
  resolution are primary, as in those tables.

Arms:
* Kev-4B, seeds 42-44: `kev4b_<ds>_context` against `kev4b_reproflake` / `kev4b_idoft_xfb` (IDoFT predictions only,
  `predictions_{val,test}.jsonl`), the same seed and tests; every run's ids are checked against the frozen folds.
  Per seed, context minus test-only with its interval; k/3 counts the seeds whose interval lies above zero, and those
  below, and decides (3/3 and above rerun noise). Beside it, the difference of the seed means with an
  interval that resamples projects only (the three seeds held fixed), so it is descriptive.
* Jev, one run per arm: test only (`results/reproflake/zeroshot/main/jev.jsonl`, `results/hosted_zeroshot/jev/jev.jsonl`), context
  with the test-only question (`results/context/jev/<ds>_nosentence/`; project decision, 2026-10-27) and context with the added
  sentence (`results/context/jev/<ds>/`, the main arm). Three differences: context (no sentence) minus test only,
  the sentence (with minus without) and the combined one (with the sentence minus test only). Probabilities are clipped
  at 0.005 before the log, as before. Intervals resample projects over one answer per test, so they leave out
  Jev's repeat variation. A test with no context piece sends its test-only request in the no-sentence arm, so on
  those tests the two answers differ only by that variation.
* Length-only (raw, as in every table): the published test-only predictions, and the same logistic regression
  refitted per fold on the features of the uncut context text (`data/processed/<ds>/context_inputs.jsonl`
  `context_text`, Jev's input; Kev's 7,552-token budget changes it on 1 ReproFlake and 2 IDoFT tests). The test-only predictions are recomputed from `test_text` as well and must equal the
  published file.
* Sensitivities, every arm: ReproFlake without the project that holds most of OD, and without the one that holds
  most of NIO; IDoFT without the 88 tests of the 44 both-label pairs, whose fixed twin's context is read at the fix
  commit.
* IDoFT checks added by the review: Jev's Platt differences with each
  fold's Platt refitted inside every resample (the reported intervals hold the fits fixed, as every test-only table
  does), Kev's differences per test fold (descriptive), and which commit each class's context is read at.

Every interval: 1,000 resamples of projects, seed 20261013, 95% percentile (`src/eval/bootstrap.py`); every
comparison on a dataset uses the same resamples, and a resample where a statistic is undefined is dropped and
counted. The test-only points must equal the published tables (`checks`; the script stops otherwise).

    python scripts/context_score.py reproflake   # -> results/context/score_reproflake.json,
                                            #    predictions_length_reproflake_context.csv, context.md
    python scripts/context_score.py idoft        # the same for IDoFT, once its 12 Kev runs exist
    python scripts/context_score.py report       # context.md from the score files present
"""
import argparse
import csv
import importlib.util
import json
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.calibration.posthoc import PlattScaling, _nll_fit
from src.data.datasets import read_jsonl
from src.data.folds import load_folds, project_key
from src.eval.bootstrap import N_RESAMPLES, SEED, _summary, paired_bootstrap, project_resamples
from src.eval.metrics import brier_decomposition, brier_multiclass, brier_skill_score
from src.features.length import length_features
from src.pipeline import LOADERS, RUNS


def _script(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


reproflake_scores = _script("reproflake_scores")
reproflake_baselines = _script("reproflake_baselines")
length_baselines = _script("length_baselines")
laya_sweeps = _script("laya_sweeps")
hosted_zeroshot_score = _script("hosted_zeroshot_score")

OUT = ROOT / "results/context"
DATASETS = ("reproflake", "idoft")
SEEDS = (42, 43, 44)
CATS = reproflake_scores.CATS
KEV = {"reproflake": ("kev4b_reproflake", "kev4b_reproflake_context"),
       "idoft": ("kev4b_idoft_xfb", "kev4b_idoft_context")}
JEV_ARMS = ("test_only", "no_sentence", "sentence")
JEV = {"reproflake": {"test_only": ROOT / "results/reproflake/zeroshot/main/jev.jsonl"},
       "idoft": {"test_only": ROOT / "results/hosted_zeroshot/jev/jev.jsonl"}}
for _ds in DATASETS:
    JEV[_ds].update(no_sentence=OUT / "jev" / f"{_ds}_nosentence" / "jev.jsonl", sentence=OUT / "jev" / _ds / "jev.jsonl")
# (name, minuend, subtrahend)
JEV_DIFFS = (("context", "no_sentence", "test_only"), ("sentence", "sentence", "no_sentence"),
             ("combined", "sentence", "test_only"))
INPUTS = {ds: ROOT / f"data/processed/{ds}/context_inputs.jsonl" for ds in DATASETS}
LENGTH_TEST_ONLY = {"reproflake": ROOT / "results/reproflake/baselines/predictions_length.csv",
                    "idoft": ROOT / "results/length_baselines/predictions_idoft_fresh_length.csv"}
BOTH_LABEL = OUT / "both_label_idoft.json"
METHODS = {"reproflake": ("bcts", "raw"), "idoft": ("raw", "platt")}
# The primary method per statistic, as the test-only tables report them; the other method goes beside it.
PRIMARY = {"reproflake": "bcts", "idoft": {"auprc": "raw", "brier_skill": "platt", "resolution": "platt"}}
FOLD_MEAN_CATS = ("ID", "OD", "TD")
# Statistics repeated on the sensitivity subsets.
SENSITIVITY_STATS = {"reproflake": ("macro_f1", "macro_f1_three_way", "brier_skill", "resolution"),
                     "idoft": ("auprc", "brier_skill", "resolution")}
# Published test-only numbers the points must reproduce.
PUBLISHED = {"reproflake": ROOT / "results/reproflake/scores/scores.json", "kev_idoft": ROOT / "results/kev/kev_tables.json",
             "jev_idoft": ROOT / "results/hosted_zeroshot/zeroshot.json", "length_idoft": ROOT / "results/length_baselines/length_baselines.json"}
CHECK_TOL = 1e-9
REFIT_TOL = 1e-5   # the refit check's own Platt fit against `hosted_zeroshot_score`'s (one optimizer, same data)


# ---------------------------------------------------------------- statistics

def _ap(pos, score):
    from sklearn.metrics import average_precision_score
    return float(average_precision_score(pos, score)) if 0 < pos.sum() < len(pos) else None


def reproflake_stats(data):
    """{name: f(P, idx)} on a (n, 4) probability matrix in data.ids order; `reproflake_scores`' metrics on the tests idx, plus
    per-category AUPRC averaged over the folds where the category is defined."""
    ref = np.stack([data.train_share[k] for k in data.fold])

    def auprc(j):
        return lambda P, i: _ap(data.y[i] == j, P[i, j])

    def fold_mean(j):
        def f(P, i):
            v = [_ap(data.y[i[data.fold[i] == k]] == j, P[i[data.fold[i] == k], j]) for k in range(1, 5)]
            v = [x for x in v if x is not None]
            return float(np.mean(v)) if v else None
        return f

    return {"macro_f1": lambda P, i: reproflake_scores.f1_four(P, data.y, i),
            "macro_f1_three_way": lambda P, i: reproflake_scores.f1_three(P, data.y_lab, i),
            **{f"auprc_{c}": auprc(j) for j, c in enumerate(CATS)},
            **{f"auprc_fold_mean_{c}": fold_mean(CATS.index(c)) for c in FOLD_MEAN_CATS},
            "brier_skill": lambda P, i: 1 - brier_multiclass(P[i], data.y[i]) / brier_multiclass(ref[i], data.y[i]),
            "resolution": lambda P, i: float(sum(brier_decomposition(P[i, j], data.y[i] == j)["resolution"]
                                                 for j in range(len(CATS))))}


def idoft_stats(y):
    """{name: f(p, idx)} on P(flaky) vectors; the binary tables' metrics."""
    return {"auprc": lambda p, i: _ap(y[i] == 1, p[i]),
            "brier_skill": lambda p, i: brier_skill_score(p[i], y[i]),
            "resolution": lambda p, i: brier_decomposition(p[i], y[i])["resolution"]}


def reproflake_describe(data):
    """Descriptive, not bootstrapped: per-category F1 (argmax) and NIO's AUPRC within fold 1, which holds 100 of
    its 105 tests (the NIO comparisons rest on it)."""
    from sklearn.metrics import f1_score
    one = data.fold == 1
    nio = CATS.index("NIO")

    def f(P):
        f1 = f1_score(data.y, P.argmax(1), labels=list(range(len(CATS))), average=None, zero_division=0)
        return {"f1": {c: float(v) for c, v in zip(CATS, f1)},
                "auprc_NIO_fold1": _ap(data.y[one] == nio, P[one, nio])}
    return f


def points(stats, P, sub=None):
    every = np.arange(len(P)) if sub is None else sub
    return {name: f(P, every) for name, f in stats.items()}


def _mean_over(f, Ps, i):
    v = [f(P, i) for P in Ps]
    return None if any(x is None or np.isnan(x) for x in v) else float(np.mean(v))


def paired(stats, A, B, groups, sub=None):
    """{stat: point, lo, hi, excludes_zero, dropped} for the mean over A's runs minus the mean over B's (one run each
    for a single pair), every statistic on the same project resamples. With `sub` (test indices), on those tests
    only, resampling their projects."""
    sub = np.arange(len(groups)) if sub is None else np.asarray(sub)
    out = {}
    for name, f in stats.items():
        d = paired_bootstrap(lambda i, f=f: _mean_over(f, A, sub[i]), lambda i, f=f: _mean_over(f, B, sub[i]),
                             groups[sub])
        out[name] = {"point": d["point"], "lo": float(d["lo"]), "hi": float(d["hi"]),
                     "excludes_zero": bool(d["excludes_zero"]), "dropped": int(d["dropped"])}
    return out


def k_of(per_seed):
    """{stat: {above, below, of}}: seeds whose interval lies wholly above or wholly below zero."""
    first = next(iter(per_seed.values()))
    return {name: {"above": sum(per_seed[s][name]["lo"] > 0 for s in per_seed),
                   "below": sum(per_seed[s][name]["hi"] < 0 for s in per_seed), "of": len(per_seed)}
            for name in first}


def spread(values):
    v = np.asarray([x for x in values if x is not None], float)
    return {"mean": float(v.mean()) if len(v) else None, "sd": float(v.std(ddof=1)) if len(v) > 1 else None}


def kev_block(stats, test_only, context, groups, sub=None):
    """Kev's arms {seed: P} on one method: points per seed, the seed summary, per-seed and seed-mean differences
    (seed keys as strings, as the JSON keeps them)."""
    pts = {arm: {str(s): points(stats, Ps[s], sub) for s in SEEDS} for arm, Ps in (("test_only", test_only),
                                                                                    ("context", context))}
    per_seed = {str(s): paired(stats, [context[s]], [test_only[s]], groups, sub) for s in SEEDS}
    return {"points": pts,
            "summary": {arm: {n: spread([p[str(s)][n] for s in SEEDS]) for n in stats} for arm, p in pts.items()},
            "per_seed": per_seed, "k": k_of(per_seed),
            "seed_mean": paired(stats, [context[s] for s in SEEDS], [test_only[s] for s in SEEDS], groups, sub)}


def jev_block(stats, arms, groups, sub=None):
    """Jev's arms {arm: P} on one method: points per arm and the three differences."""
    return {"points": {a: points(stats, P, sub) for a, P in arms.items()},
            "differences": {name: paired(stats, [arms[a]], [arms[b]], groups, sub) for name, a, b in JEV_DIFFS}}


def length_block(stats, test_only, context, groups, sub=None):
    return {"points": {"test_only": points(stats, test_only, sub), "context": points(stats, context, sub)},
            "difference": paired(stats, [context], [test_only], groups, sub)}


def sensitivity(stats, subsets, kev, jev, length, groups):
    """Every arm's differences on each subset {name: (label, test indices)}; kev {method: (test_only, context)},
    jev {method: arms}, length (test_only, context)."""
    out = {}
    for name, (label, sub) in subsets.items():
        out[name] = {"label": label, "tests": int(len(sub)), "projects": int(len(set(groups[sub]))),
                     "kev": {m: kev_block(stats, *kev[m], groups, sub) for m in kev},
                     "jev": {m: jev_block(stats, jev[m], groups, sub) for m in jev},
                     "length": length_block(stats, *length, groups, sub)}
    return out


def concentration(labels, groups, fold, cats):
    """Per category: tests, projects, the largest project with its tests and folds, and how many of the bootstrap's
    resamples leave that project out or draw no test of the category."""
    draws = [set(groups[i]) for i in project_resamples(groups)]
    out = {}
    for c in cats:
        m = labels == c
        names, counts = np.unique(groups[m], return_counts=True)
        top = names[counts.argmax()]
        cat_projects = set(names)
        out[c] = {"tests": int(m.sum()), "projects": int(len(names)), "top_project": str(top),
                  "top_tests": int(counts.max()), "top_folds": sorted({int(k) for k in fold[m & (groups == top)]}),
                  "resamples_without_top": sum(top not in d for d in draws),
                  "resamples_without_category": sum(not (cat_projects & d) for d in draws)}
    return out


def platt_probs(z, y, fold, val_rows, weight):
    """P(flaky) on every test, each fold's Platt (`PlattScaling`'s fit) refitted on its validation rows, each row
    counted `weight` times; None when a fold's weighted validation holds one class only."""
    p = np.empty(len(y))
    for k, v in val_rows.items():
        rep = np.repeat(v, weight[v])
        if len(np.unique(y[rep])) < 2:
            return None
        a, b = _nll_fit(PlattScaling._transform, z[rep], y[rep], [1.0, 0.0])
        t = fold == k
        p[t] = 1 / (1 + np.exp(-(a * (z[t, 1] - z[t, 0]) + b)))
    return p


def refit_check(stats, z, y, fold, val_rows, groups):
    """Jev's three differences after Platt with each fold's Platt refitted inside every resample: a validation test
    counts as many times as the resample draws its project (on the full set, once: the published fit). The
    reported intervals hold the fits fixed, as every test-only table does; this one adds the calibration fit's own
    variance. Returns ({difference: {stat: summary}}, {arm: full-set probabilities})."""
    n = len(y)
    full = {a: platt_probs(z[a], y, fold, val_rows, np.ones(n, int)) for a in z}
    every = np.arange(n)
    vals = {(d, s): [] for d, _, _ in JEV_DIFFS for s in stats}
    for i in project_resamples(groups):
        P = {a: platt_probs(z[a], y, fold, val_rows, np.bincount(i, minlength=n)) for a in z}
        for d, a, b in JEV_DIFFS:
            for s, f in stats.items():
                va, vb = (None, None) if P[a] is None or P[b] is None else (f(P[a], i), f(P[b], i))
                vals[d, s].append(np.nan if va is None or vb is None else float(va) - float(vb))
    out = {}
    for d, a, b in JEV_DIFFS:
        out[d] = {}
        for s, f in stats.items():
            r = _summary(float(f(full[a], every)) - float(f(full[b], every)), vals[d, s], 0.05)
            out[d][s] = {"point": r["point"], "lo": r["lo"], "hi": r["hi"],
                         "excludes_zero": bool(r["lo"] > 0 or r["hi"] < 0), "dropped": r["dropped"]}
    return out, full


def per_fold_kev(stats, kev_m, fold):
    """Descriptive, not bootstrapped: each seed's context minus test-only within each test fold, primary method
    per statistic ({stat: {seed: {fold: difference}}})."""
    out = {}
    for s, f in stats.items():
        m = _method("idoft", s)
        test_only, context = kev_m[m]
        out[s] = {str(sd): {str(k): float(f(context[sd], np.flatnonzero(fold == k)))
                            - float(f(test_only[sd], np.flatnonzero(fold == k))) for k in range(1, 5)}
                  for sd in SEEDS}
    return out


def commit_kinds(order, labels):
    """{label: {commit_kind: tests}} from IDoFT's context rows: which commit each test's context is read at."""
    kind = {r["test_id"]: r["commit_kind"] for r in read_jsonl(ROOT / "data/processed/idoft/context.jsonl")}
    out = {}
    for t, c in zip(order, labels):
        out.setdefault(str(c), {}).setdefault(str(kind.get(t)), 0)
        out[str(c)][str(kind.get(t))] += 1
    return out


# ---------------------------------------------------------------- inputs

def jev_rows(path, ids, question):
    """{test_id: row} for every id, from one answer file (the hosted zero-shot file mixes datasets and questions; one row each here)."""
    kept = [r for r in read_jsonl(path) if r["question"] == question and r["test_id"] in ids]
    rows = {r["test_id"]: r for r in kept}
    missing = set(ids) - set(rows)
    if missing or len(kept) != len(rows):
        raise SystemExit(f"{path}: {len(missing)} tests unanswered, {len(kept) - len(rows)} answered twice")
    return rows


def jev_reproflake_logits(rows, data):
    """`reproflake_scores.hosted_logits`' shape and clip, from rows instead of its fixed directory."""
    z = {t: np.log(np.clip([r["probs"][c] for c in CATS], reproflake_scores.CLIP["jev"], None)) for t, r in rows.items()}
    out = {"val": {}, "test": {}}
    for k in range(1, 5):
        out["test"][k] = {t: z[t] for t, f in zip(data.ids, data.fold) if f == k}
        out["val"][k] = {t: z[t] for t in data.val[k]}
    return out


def kev_complete(run):
    return [f"{run} fold {k} seed {s}" for s in SEEDS for k in range(1, 5)
            if not (RUNS / run / f"fold{k}_seed{s}" / "train_info.json").exists()]


def check_kev_ids(run, frozen):
    """Every fold and seed predicts exactly the frozen fold's tests and validation ids, each once (`reproflake_scores` and `laya_sweeps` would
    otherwise score a short file without notice)."""
    for s in SEEDS:
        for k in range(1, 5):
            d = RUNS / run / f"fold{k}_seed{s}"
            for split, want in (("test", {t for t, f in frozen["fold_of"].items() if f == k}),
                                ("val", set(frozen["validation"][str(k)]))):
                got = [r["test_id"] for r in read_jsonl(d / f"predictions_{split}.jsonl")]
                if len(got) != len(set(got)) or set(got) != want:
                    raise SystemExit(f"{d.name} predictions_{split}: {len(got)} rows, {len(set(got) ^ want)} ids off "
                                     f"the frozen fold")


def length_predictions(dataset, field):
    """Length-only test probabilities refitted per fold on the context inputs' `field` text, in sorted test_id order:
    (n, 4) on ReproFlake (`reproflake_baselines`' fit), P(flaky) on IDoFT (`length_baselines`' fit). Training ids: not the test fold, not its
    validation ids."""
    frozen = load_folds(dataset)
    ids = sorted(frozen["fold_of"])
    text = {r["test_id"]: r[field] for r in read_jsonl(INPUTS[dataset])}
    X = np.array([length_features(text[t]) for t in ids], float)
    fold = np.array([frozen["fold_of"][t] for t in ids])
    by_id = {r["test_id"]: r for r in LOADERS[dataset]()}
    if dataset == "reproflake":
        y = np.array([CATS.index(by_id[t]["category"]) for t in ids])
        P = np.zeros((len(ids), len(CATS)))
    else:
        y = np.array([by_id[t]["label_binary"] for t in ids])
        P = np.zeros(len(ids))
    for k in range(1, 5):
        val = set(frozen["validation"][str(k)])
        train = np.array([f != k and t not in val for t, f in zip(ids, fold)])
        test = fold == k
        P[test] = (reproflake_baselines if dataset == "reproflake" else length_baselines).fit_predict(X, y, train, test)
    return ids, fold, P


def published_length(dataset):
    with open(LENGTH_TEST_ONLY[dataset], encoding="utf-8", newline="") as f:
        rows = {r["test_id"]: r for r in csv.DictReader(f)}
    if dataset == "reproflake":
        return {t: np.array([float(r[f"p_{c}"]) for c in CATS]) for t, r in rows.items()}
    return {t: float(r["p_flaky"]) for t, r in rows.items()}


def write_length_csv(dataset, ids, fold, P):
    by_id = {r["test_id"]: r for r in LOADERS[dataset]()}
    path = OUT / f"predictions_length_{dataset}_context.csv"
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        if dataset == "reproflake":
            w.writerow(["test_id", "fold", "category"] + [f"p_{c}" for c in CATS])
            for t, k, p in zip(ids, fold, P):
                w.writerow([t, int(k), by_id[t]["category"]] + [repr(float(x)) for x in p])
        else:
            w.writerow(["test_id", "fold", "label", "p_flaky"])
            for t, k, p in zip(ids, fold, P):
                w.writerow([t, int(k), by_id[t]["label_binary"], repr(float(p))])
    return path


def lengths(dataset, order):
    """Length-only on the test-only and the context text, aligned to `order`; the recomputed test-only's largest
    difference from the published file (raises above CHECK_TOL); the context predictions as computed, for the
    CSV."""
    ids, fold, P_test = length_predictions(dataset, "test_text")
    pub = published_length(dataset)
    diff = max(float(np.max(np.abs(np.asarray(pub[t]) - p))) for t, p in zip(ids, P_test))
    if diff > CHECK_TOL:
        raise SystemExit(f"length-only recomputed from test_text differs from {LENGTH_TEST_ONLY[dataset]} by {diff}")
    ids_c, fold_c, P_ctx = length_predictions(dataset, "context_text")
    pos = {t: i for i, t in enumerate(ids_c)}
    rows = [pos[t] for t in order]
    test_only = np.array([pub[t] for t in order], float)
    return test_only, P_ctx[rows], diff, (ids_c, fold_c, P_ctx)


def pieces_of(rows):
    return {t: r["context_pieces"] for t, r in rows.items()}


def sentence_check(probs, y, pieces, order, decide):
    """Descriptive, on the stored probabilities as returned: per subset (no piece / with pieces) the tests, each
    arm's accuracy under `decide` (the tables' decision rule), and for each pair of arms the agreement of those
    decisions and the mean largest change."""
    out = {}
    none = np.array([pieces[t] == 0 for t in order])
    for subset, mask in (("no_piece", none), ("with_pieces", ~none)):
        pred = {a: decide(probs[a][mask]) for a in JEV_ARMS}
        s = {"tests": int(mask.sum()), "accuracy": {a: float((pred[a] == y[mask]).mean()) for a in JEV_ARMS}}
        for a, b in (("no_sentence", "test_only"), ("sentence", "test_only"), ("sentence", "no_sentence")):
            s[f"{a}_vs_{b}"] = {"agree": int((pred[a] == pred[b]).sum()),
                                "mean_largest_change": float(np.abs(probs[a][mask] - probs[b][mask]).max(1).mean())}
        out[subset] = s
    return out


def argmax_decision(P):
    return P.argmax(1)


def flaky_decision(P):
    """[P(false), P(true)] -> 1 when P(true) >= 0.5, as `binary_metrics` decides (a 0.5 tie is flaky)."""
    return (P[:, 1] >= 0.5).astype(int)


def enforce(checks):
    bad = {k: v for k, v in checks.items() if v is None or v > CHECK_TOL}
    if bad:
        raise SystemExit(f"test-only points differ from the published tables: {bad}")
    return checks


# ---------------------------------------------------------------- datasets

def _max_diff(pairs):
    d = [abs(a - b) for a, b in pairs if a is not None and b is not None]
    return max(d) if d else None


def _published_rf(block, name):
    return block["per_category_auprc"][name[6:]] if name.startswith("auprc_") else block[name]


def long_rows(run):
    """{fold_seed: records read with Kev's long-row kernels} (the GPU guard)."""
    out = {}
    for d in sorted((RUNS / run).glob("fold*_seed*")):
        info = json.loads((d / "train_info.json").read_text(encoding="utf-8"))
        out[d.name] = sorted(info.get("guard", {}).get("long_row_kernels", {}))
    return out


def score_reproflake():
    data = reproflake_scores.Data()
    stats = reproflake_stats(data)
    describe = reproflake_describe(data)
    groups = data.groups
    missing = kev_complete(KEV["reproflake"][1])
    if missing:
        raise SystemExit("Kev runs not finished: " + ", ".join(missing))
    frozen = load_folds("reproflake")
    for run in KEV["reproflake"]:
        check_kev_ids(run, frozen)
    conc = concentration(data.y_lab, groups, data.fold, CATS)
    out = {"dataset": "reproflake", "generated": datetime.now().isoformat(timespec="minutes"), "n": len(data.ids),
           "projects": int(len(set(groups))), "by_category": {c: int((data.y_lab == c).sum()) for c in CATS},
           "concentration": conc,
           "bootstrap": {"resamples": N_RESAMPLES, "seed": SEED, "alpha": 0.05}, "methods": list(METHODS["reproflake"])}

    kev = {}
    for arm, run in zip(("test_only", "context"), KEV["reproflake"]):
        kev[arm] = {s: reproflake_scores.probabilities(reproflake_scores.trained_logits(run, s), data) for s in SEEDS}
    cols = {"raw": 0, "bcts": 1}
    kev_m = {m: ({s: kev["test_only"][s][c] for s in SEEDS}, {s: kev["context"][s][c] for s in SEEDS})
             for m, c in cols.items()}
    out["kev"] = {"runs": dict(zip(("test_only", "context"), KEV["reproflake"])),
                  "methods": {m: kev_block(stats, *kev_m[m], groups) for m in cols},
                  "describe": {m: {arm: {str(s): describe(P) for s, P in Ps.items()}
                                   for arm, Ps in zip(("test_only", "context"), kev_m[m])} for m in cols},
                  "long_row_kernels": long_rows(KEV["reproflake"][1])}

    ids = set(data.ids)
    rows = {a: jev_rows(JEV["reproflake"][a], ids, "fourway") for a in JEV_ARMS}
    jev = {a: reproflake_scores.probabilities(jev_reproflake_logits(rows[a], data), data) for a in JEV_ARMS}
    jev_m = {m: {a: jev[a][c] for a in JEV_ARMS} for m, c in cols.items()}
    out["jev"] = {"files": {a: str(p.relative_to(ROOT)) for a, p in JEV["reproflake"].items()},
                  "versions": sorted({r["model_version"] for a in JEV_ARMS for r in rows[a].values()}),
                  "methods": {m: jev_block(stats, jev_m[m], groups) for m in cols},
                  "describe": {m: {a: describe(P) for a, P in jev_m[m].items()} for m in cols}}
    stored = {a: np.array([[rows[a][t]["probs"][c] for c in CATS] for t in data.ids]) for a in JEV_ARMS}
    out["jev"]["sentence_check"] = sentence_check(stored, data.y, pieces_of(rows["sentence"]), data.ids,
                                                  argmax_decision)

    L_test, L_ctx, diff, full = lengths("reproflake", data.ids)
    out["length"] = {"recomputed_test_only_max_abs_diff": diff,
                     "context_csv": str(write_length_csv("reproflake", *full).relative_to(ROOT)),
                     **length_block(stats, L_test, L_ctx, groups)}

    sens = {n: stats[n] for n in SENSITIVITY_STATS["reproflake"]}
    subsets = {}
    for c in ("OD", "NIO"):
        top = conc[c]["top_project"]
        subsets[f"without_top_{c}"] = (f"without {top} ({conc[c]['top_tests']} of {c}'s {conc[c]['tests']} tests)",
                                       np.nonzero(groups != top)[0])
    out["sensitivity"] = sensitivity(sens, subsets, kev_m, jev_m, (L_test, L_ctx), groups)

    pub = json.loads(PUBLISHED["reproflake"].read_text(encoding="utf-8"))
    pooled = [n for n in stats if not n.startswith("auprc_fold_mean_")]       # not in the published tables
    out["checks"] = enforce({
        "kev_test_only_vs_published": _max_diff(
            (out["kev"]["methods"][m]["points"]["test_only"][str(s)][n],
             _published_rf(pub["models"]["Kev-4B"]["per_seed"][str(s)][m]["all"], n))
            for m in METHODS["reproflake"] for s in SEEDS for n in pooled),
        "jev_test_only_vs_published": _max_diff(
            (out["jev"]["methods"][m]["points"]["test_only"][n],
             _published_rf(pub["models"]["Jev"]["per_seed"]["zero-shot"][m]["all"], n))
            for m in METHODS["reproflake"] for n in pooled),
        "length_test_only_vs_published": _max_diff(
            (out["length"]["points"]["test_only"][n], _published_rf(pub["baselines"]["length"], n)) for n in pooled)})
    return out


def score_idoft():
    missing = kev_complete(KEV["idoft"][1])
    if missing:
        raise SystemExit(f"Kev runs not finished ({len(missing)} of 12): " + ", ".join(missing))
    by_id = {r["test_id"]: r for r in LOADERS["idoft"]()}
    folds = load_folds("idoft")
    for run in KEV["idoft"]:
        check_kev_ids(run, folds)
    kev = {arm: {} for arm in ("test_only", "context")}
    order = None
    for arm, run in zip(("test_only", "context"), KEV["idoft"]):
        for s in SEEDS:
            ids, probs, _, _ = laya_sweeps.pooled_probs(run, by_id, s, "platt")
            if order is None:
                order = ids
            pos = {t: i for i, t in enumerate(ids)}
            rows = [pos[t] for t in order]
            kev[arm][s] = {m: probs[m][rows, 1] for m in ("raw", "platt")}
    y = np.array([by_id[t]["label_binary"] for t in order])
    groups = np.array([project_key(by_id[t]["project"]) for t in order])
    fold = np.array([folds["fold_of"][t] for t in order])
    stats = idoft_stats(y)
    labels = np.where(y == 1, "flaky", "non-flaky")
    out = {"dataset": "idoft", "generated": datetime.now().isoformat(timespec="minutes"), "n": len(order),
           "n_flaky": int(y.sum()), "projects": int(len(set(groups))),
           "concentration": concentration(labels, groups, fold, ("flaky", "non-flaky")),
           "bootstrap": {"resamples": N_RESAMPLES, "seed": SEED, "alpha": 0.05}, "methods": list(METHODS["idoft"])}
    kev_m = {m: ({s: kev["test_only"][s][m] for s in SEEDS}, {s: kev["context"][s][m] for s in SEEDS})
             for m in METHODS["idoft"]}
    out["kev"] = {"runs": dict(zip(("test_only", "context"), KEV["idoft"])), "long_row_kernels": long_rows(KEV["idoft"][1]),
                  "methods": {m: kev_block(stats, *kev_m[m], groups) for m in METHODS["idoft"]}}

    ids = set(order)
    rows = {a: jev_rows(JEV["idoft"][a], ids, "flaky") for a in JEV_ARMS}
    jev = {}
    for a in JEV_ARMS:
        ans = {(t, "flaky"): [r["probs"][o] for o in hosted_zeroshot_score.OUTCOMES["flaky"]] for t, r in rows[a].items()}
        jids, probs, _, _ = hosted_zeroshot_score.pooled("jev", "idoft", "flaky", ans, by_id, folds)
        pos = {t: i for i, t in enumerate(jids)}
        sel = [pos[t] for t in order]
        jev[a] = {m: probs[m][sel, 1] for m in ("raw", "platt")}
    jev_m = {m: {a: jev[a][m] for a in JEV_ARMS} for m in METHODS["idoft"]}
    out["jev"] = {"files": {a: str(p.relative_to(ROOT)) for a, p in JEV["idoft"].items()},
                  "versions": sorted({r["model_version"] for a in JEV_ARMS for r in rows[a].values()}),
                  "methods": {m: jev_block(stats, jev_m[m], groups) for m in METHODS["idoft"]}}
    stored = {a: np.array([[rows[a][t]["probs"][o] for o in hosted_zeroshot_score.OUTCOMES["flaky"]] for t in order]) for a in JEV_ARMS}
    out["jev"]["sentence_check"] = sentence_check(stored, y, pieces_of(rows["sentence"]), order, flaky_decision)
    at = {t: i for i, t in enumerate(order)}
    val_rows = {k: np.array([at[t] for t in sorted(folds["validation"][str(k)])]) for k in range(1, 5)}
    refit, full = refit_check(stats, {a: hosted_zeroshot_score.log_probs(stored[a], hosted_zeroshot_score.CLIP["jev"]) for a in JEV_ARMS}, y, fold,
                              val_rows, groups)
    fit_diff = max(float(np.abs(full[a] - jev[a]["platt"]).max()) for a in JEV_ARMS)
    if fit_diff > REFIT_TOL:
        raise SystemExit(f"Platt refitted on the full set differs from the test-only zero-shot fit by {fit_diff:.1e}")
    out["jev"]["platt_refit"] = {"differences": refit, "full_set_fit_max_abs_diff": fit_diff}
    out["kev"]["per_fold"] = per_fold_kev(stats, kev_m, fold)
    out["commit_kinds"] = commit_kinds(order, labels)

    L_test, L_ctx, diff, full = lengths("idoft", order)
    out["length"] = {"recomputed_test_only_max_abs_diff": diff,
                     "context_csv": str(write_length_csv("idoft", *full).relative_to(ROOT)),
                     **length_block(stats, L_test, L_ctx, groups)}

    pair_tests = {t for r in json.loads(BOTH_LABEL.read_text(encoding="utf-8"))["rows"] for t in r["tests"]}
    sub = np.array([i for i, t in enumerate(order) if t not in pair_tests])
    out["sensitivity"] = sensitivity(
        stats, {"without_both_label_pairs": (f"without the {len(order) - len(sub)} tests of the 44 both-label pairs", sub)},
        kev_m, jev_m, (L_test, L_ctx), groups)
    removed = np.array([i for i, t in enumerate(order) if t in pair_tests])
    names, counts = np.unique(groups[removed], return_counts=True)
    out["sensitivity"]["without_both_label_pairs"]["removed"] = {
        "projects": {str(p): {"removed": int(c), "tests": int((groups == p).sum())}
                     for p, c in sorted(zip(names, counts), key=lambda x: -x[1])},
        "folds": {str(k): int((fold[removed] == k).sum()) for k in range(1, 5)}}

    kt = json.loads(PUBLISHED["kev_idoft"].read_text(encoding="utf-8"))["tables"]["idoft_detection"]["models"]["kev4b"]
    zeroshot = json.loads(PUBLISHED["jev_idoft"].read_text(encoding="utf-8"))["models"]["jev"]["heads"]["idoft/flaky"]["methods"]
    t3 = json.loads(PUBLISHED["length_idoft"].read_text(encoding="utf-8"))["runs"]["idoft/fresh"]["baselines"]["length"]["pooled"]
    kev_pub = {("raw", "auprc"): "auprc", ("raw", "brier_skill"): "brier_skill_raw",
               ("platt", "brier_skill"): "brier_skill_cal", ("platt", "resolution"): "brier_resolution_cal"}
    km = out["kev"]["methods"]
    out["checks"] = enforce({
        "kev_test_only_vs_published": _max_diff((km[m]["points"]["test_only"][str(s)][n], kt["per_seed"][str(s)][key])
                                                for (m, n), key in kev_pub.items() for s in SEEDS),
        "jev_test_only_vs_published": _max_diff(
            (out["jev"]["methods"][m]["points"]["test_only"][n], zeroshot[m]["detection"]["overall"][key])
            for m in METHODS["idoft"] for n, key in (("auprc", "auprc"), ("brier_skill", "brier_skill"),
                                                     ("resolution", "brier_resolution"))),
        "length_test_only_vs_published": _max_diff(
            (out["length"]["points"]["test_only"][n], t3[key]) for n, key in
            (("auprc", "auprc"), ("brier_skill", "brier_skill"), ("resolution", "brier_resolution")))})
    return out


# ---------------------------------------------------------------- report

LABELS = {"macro_f1": "Macro-F1, four-way", "macro_f1_three_way": "Macro-F1, ID/OD/TD",
          **{f"auprc_{c}": f"AUPRC {c}, pooled" for c in CATS},
          **{f"auprc_fold_mean_{c}": f"AUPRC {c}, fold mean" for c in CATS}, "auprc": "AUPRC",
          "brier_skill": "Brier skill", "resolution": "Brier resolution"}
METHOD_NAMES = {"raw": "raw", "bcts": "BCTS", "platt": "Platt"}


def _f(x, nd=3, signed=False):
    """A number to nd decimals; one that would round to zero but is not zero keeps two significant figures, so a
    bound just past zero is never printed as -0.000."""
    if x is None:
        return "—"
    if x != 0 and abs(x) < 0.5 * 10 ** -nd:
        return f"{x:+.1e}" if signed else f"{x:.1e}"
    return f"{x:+.{nd}f}" if signed else f"{x:.{nd}f}"


def _ci(d, nd=3):
    mark = " *" if d["excludes_zero"] else ""
    drop = f" †{d['dropped']}" if d.get("dropped") else ""
    return f"{_f(d['point'], nd, True)} [{_f(d['lo'], nd, True)}, {_f(d['hi'], nd, True)}]{mark}{drop}"


def _ms(s, nd=3):
    return _f(s["mean"], nd) + ("" if s["sd"] is None else f" ± {s['sd']:.{nd}f}")


def _nd(name):
    return 4 if name == "resolution" else 3


def _method(ds, name, primary=True):
    base = "auprc" if name.startswith("auprc") else name
    p = PRIMARY[ds] if isinstance(PRIMARY[ds], str) else PRIMARY[ds].get(base, PRIMARY[ds]["auprc"])
    return p if primary else next(m for m in METHODS[ds] if m != p)


def kev_rows(ds, methods, primary, names=None):
    lines = ["| Metric | Method | Test only | With context | k/3 above / below zero | Per-seed differences (42, 43, "
             "44) | Difference of seed means [95% CI] |", "|---|---|---|---|---|---|---|"]
    for name in names or next(iter(methods.values()))["k"]:
        m = _method(ds, name, primary)
        b, nd = methods[m], _nd(name)
        k = b["k"][name]
        per = ", ".join(_f(b["per_seed"][str(s)][name]["point"], nd, True) for s in SEEDS)
        lines.append(f"| {LABELS[name]} | {METHOD_NAMES[m]} | {_ms(b['summary']['test_only'][name], nd)} | "
                     f"{_ms(b['summary']['context'][name], nd)} | {k['above']} / {k['below']} | {per} | "
                     f"{_ci(b['seed_mean'][name], nd)} |")
    return lines


def jev_rows_md(ds, methods, primary, names=None):
    lines = ["| Metric | Method | Test only | Context, test-only question | Context + sentence | Context − test only | "
             "The sentence | Context + sentence − test only |", "|---|---|---|---|---|---|---|---|"]
    for name in names or next(iter(methods.values()))["points"]["test_only"]:
        m = _method(ds, name, primary)
        b, nd = methods[m], _nd(name)
        p, d = b["points"], b["differences"]
        lines.append(f"| {LABELS[name]} | {METHOD_NAMES[m]} | {_f(p['test_only'][name], nd)} | "
                     f"{_f(p['no_sentence'][name], nd)} | {_f(p['sentence'][name], nd)} | {_ci(d['context'][name], nd)} | "
                     f"{_ci(d['sentence'][name], nd)} | {_ci(d['combined'][name], nd)} |")
    return lines


def length_rows(block):
    lines = ["| Metric | Test only | With context | Difference [95% CI] |", "|---|---|---|---|"]
    for name, d in block["difference"].items():
        nd = _nd(name)
        lines.append(f"| {LABELS[name]} | {_f(block['points']['test_only'][name], nd)} | "
                     f"{_f(block['points']['context'][name], nd)} | {_ci(d, nd)} |")
    return lines


def sentence_md(out):
    sc = out["jev"]["sentence_check"]
    lines = ["| Tests | n | Accuracy: test only / no sentence / sentence | No sentence vs test only: same decision, "
             "mean largest change | Sentence vs test only | Sentence vs no sentence |", "|---|---:|---|---|---|---|"]
    for subset, label in (("no_piece", "no context piece"), ("with_pieces", "with a context piece")):
        s = sc[subset]
        acc = " / ".join(_f(s["accuracy"][a]) for a in JEV_ARMS)
        pair = lambda key: f"{s[key]['agree']:,}, {s[key]['mean_largest_change']:.3f}"
        lines.append(f"| {label} | {s['tests']:,} | {acc} | {pair('no_sentence_vs_test_only')} | "
                     f"{pair('sentence_vs_test_only')} | {pair('sentence_vs_no_sentence')} |")
    return lines


def describe_md(out):
    """Per-category F1 and NIO's fold-1 AUPRC per arm (ReproFlake)."""
    lines = ["| Model, arm | Method | F1 ID / OD / NIO / TD | NIO AUPRC within fold 1 |", "|---|---|---|---|"]
    for m in ("bcts", "raw"):
        for arm, label in (("test_only", "test only"), ("context", "with context")):
            per = out["kev"]["describe"][m][arm]
            f1 = " / ".join(_f(np.mean([per[str(s)]["f1"][c] for s in SEEDS])) for c in CATS)
            nio = _f(np.mean([per[str(s)]["auprc_NIO_fold1"] for s in SEEDS]))
            lines.append(f"| Kev-4B, {label} (mean of seeds) | {METHOD_NAMES[m]} | {f1} | {nio} |")
        for a, label in (("test_only", "test only"), ("no_sentence", "context, test-only question"),
                         ("sentence", "context + sentence")):
            d = out["jev"]["describe"][m][a]
            lines.append(f"| Jev, {label} | {METHOD_NAMES[m]} | " + " / ".join(_f(d["f1"][c]) for c in CATS)
                         + f" | {_f(d['auprc_NIO_fold1'])} |")
    return lines


def concentration_md(ds, out):
    lines = []
    for c, s in out["concentration"].items():
        folds = ", ".join(str(k) for k in s["top_folds"])
        lines.append(f"- **{c}:** {s['tests']:,} tests in {s['projects']} projects; {s['top_project']} holds "
                     f"{s['top_tests']:,} (fold{'s' if len(s['top_folds']) > 1 else ''} {folds}) and is missing from "
                     f"{s['resamples_without_top']} of the {N_RESAMPLES:,} resamples"
                     + (f"; {s['resamples_without_category']} resamples draw no {c} test (†)."
                        if s["resamples_without_category"] else "."))
    return lines


def per_fold_md(out):
    """Kev's per-fold differences (IDoFT), descriptive."""
    pf = out["kev"]["per_fold"]
    lines = ["| Metric | Method | Seed | Fold 1 | Fold 2 | Fold 3 | Fold 4 |", "|---|---|---|---:|---:|---:|---:|"]
    for s, per in pf.items():
        for sd in SEEDS:
            lines.append(f"| {LABELS[s]} | {METHOD_NAMES[_method('idoft', s)]} | {sd} | "
                         + " | ".join(_f(per[str(sd)][str(k)], _nd(s), True) for k in range(1, 5)) + " |")
    return lines


def refit_md(out):
    """Jev's Platt differences with the fits held fixed (as reported) and refitted inside each resample."""
    r, m = out["jev"]["platt_refit"]["differences"], out["jev"]["methods"]["platt"]["differences"]
    lines = ["| Metric (Platt) | Difference | Fits held fixed (as above) | Fits refitted in each resample |",
             "|---|---|---|---|"]
    names = {"context": "Context − test only", "sentence": "The sentence", "combined": "Combined"}
    for s in r["context"]:
        for d, _, _ in JEV_DIFFS:
            lines.append(f"| {LABELS[s]} | {names[d]} | {_ci(m[d][s], _nd(s))} | {_ci(r[d][s], _nd(s))} |")
    return lines


def removed_md(s):
    rm = s.get("removed")
    if not rm:
        return []
    top = ", ".join(f"{p} {v['removed']} (of its {v['tests']})" for p, v in rm["projects"].items())
    folds = ", ".join(f"fold {k}: {v}" for k, v in rm["folds"].items() if v)
    return ["", f"Where the removed tests are: {top}; {folds}. So this subset is close to removing most of one "
                "project in one fold, and its difference cannot be told apart from an effect of that project."]


def sensitivity_md(ds, out):
    L = []
    names = SENSITIVITY_STATS[ds]
    for key, s in out["sensitivity"].items():
        L += ["", f"**{s['label'][0].upper() + s['label'][1:]}:** {s['tests']:,} tests, {s['projects']} projects."]
        L += removed_md(s) + ["", "Kev-4B:", ""] + kev_rows(ds, s["kev"], True, names) + ["", "Jev:", ""] + \
             jev_rows_md(ds, s["jev"], True, names) + ["", "Length-only (raw):", ""] + length_rows(s["length"])
    return L


def resolution_md(ds):
    res = json.loads((OUT / f"resolution_{ds}.json").read_text(encoding="utf-8"))["stats"]
    ln = json.loads((OUT / f"lengths_{ds}.json").read_text(encoding="utf-8"))
    lines = ["| Category | Tests | Resolved share of non-library calls | Callees per test, mean (median) | "
             "Tests with setup: own class / incl. superclasses | Tests with field initializers | Tests with a context "
             "piece (Jev's input) | Kev reads with context | Kev tokens, median: test → with context | Kev tokens, "
             "90th percentile | Context cut at Kev's 7,552-token limit |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---|---|---:|"]
    for c, s in res.items():
        l = ln["stats"][c]
        cpt = ("—" if s["callees_per_test_mean"] is None
               else f"{s['callees_per_test_mean']:.1f} ({s['callees_per_test_median']:g})")
        setup = f"{s['tests_with_setup']:,} / {s['tests_with_setup'] + s['tests_with_setup_in_superclasses_only']:,}"
        lines.append(f"| {c} | {s['tests']:,} | {100 * s['resolved_share_of_non_library']:.1f}% | {cpt} | {setup} | "
                     f"{s['tests_with_field_inits']:,} | {l['with_context']:,} | {l['with_context'] - l['dropped']:,} | "
                     f"{l['test_tokens']['median']:g} → {l['context_tokens_uncut']['median']:g} | "
                     f"{l['test_tokens']['p90']:.0f} → {l['context_tokens_uncut']['p90']:.0f} | {l['cut']} |")
    lines += ["", f"Kev only: {', '.join(ln['dropped']) or 'none'} kept at its test-only state (the test alone "
                  f"reaches Kev's limit); context cut at the limit: {', '.join(ln['cut']) or 'none'}. Jev reads every "
                  f"test's full context. Token counts are Kev's tokenizer on the uncut text. Full tables: "
                  f"`results/context/resolution_{ds}.md`."]
    return lines


TITLES = {"reproflake": "ReproFlake, four-way categorization", "idoft": "IDoFT, detection"}
SENSITIVITY_TITLES = {"reproflake": "without the largest projects", "idoft": "without the both-label pairs"}
# Published test-only cells the Kev check cannot reach: kev_tables.json does not carry them.
KEV_UNCHECKED = {"reproflake": "", "idoft": " (Kev's Platt AUPRC and raw resolution are not in the published table, "
                                            "so those two cells come from the same predictions unchecked)"}
CLUSTER_NOTE = {"reproflake": "", "idoft": " Projects are clustered by repository name, as in the test-only tables, so "
                                           "apollo and metrics each join two unrelated repositories."}
TERMS = [
    "**Terms.** *Kev-4B*: a 4-billion-parameter code model fine-tuned on each dataset, three training seeds (42, 43, "
    "44). *Jev*: a hosted model asked zero-shot, one run per arm. *Raw*: the model's own probabilities. *BCTS* "
    "(bias-corrected temperature scaling) and *Platt* scaling: calibration fitted per fold on that fold's validation "
    "tests only; under BCTS a category absent from a fold's validation keeps bias 0. *AUPRC*: area under the "
    "precision-recall curve for one category against the rest (its floor is the category's base rate); *pooled* "
    "ranks the four test folds together, *fold mean* averages the per-fold values. *Brier skill*: 1 − Brier score / "
    "Brier score of a constant forecast (ReproFlake: the fold's training shares; IDoFT: the evaluated tests' flaky "
    "rate); higher is better, 0 is no better than the constant. *Brier resolution*: how far the observed frequencies "
    "in 15 probability bins move away from the overall rate (higher is better; ReproFlake sums it over the four "
    "categories). ReproFlake categories: *ID* implementation-dependent (assumes behavior the library leaves "
    "unspecified), *OD* order-dependent (depends on state other tests leave), *NIO* non-idempotent outcome (fails "
    "when run again in the same process), *TD* timing-dependent (depends on how long operations take).",
    "",
    "**How to read the differences.** Every difference is with context minus test only, on the same tests, with a "
    "95% interval from 1,000 resamples of projects (the same resamples for every comparison); * marks an interval "
    "that excludes zero, and †n that n resamples were dropped because they draw no test of the category. For "
    "Kev-4B, k/3 decides: the seeds whose own interval lies above zero / below zero, and a difference counts only at "
    "3/3 with a size above rerun noise (about 0.03). The interval on the difference of seed means holds "
    "the three seeds fixed, so it leaves out training variance and is descriptive. Jev's intervals resample projects "
    "over one answer per test, so they leave out Jev's repeat variation, which the sentence table below measures on "
    "the tests where two arms sent identical requests. Length-only is reported raw, so compare its gain with the "
    "models' raw rows.",
]


def md_lines(scores, generated):
    L = ["# Context experiment", "",
         f"Generated by `scripts/context_score.py` on {generated}. Context: the bodies "
         "of the methods each test calls, one level deep, with the setup methods of its class and its superclasses in "
         "the repository, its field initializers and initializer blocks, after the test method "
         "(`model_input(..., context=)`). Each model is compared with its own test-only run on the same tests.", ""]
    L += TERMS + [""]
    for ds in DATASETS:
        out = scores.get(ds)
        L += [f"## {TITLES[ds]}", ""]
        if ds == "idoft":
            ck = (out or {}).get("commit_kinds", {})
            nf, fl = ck.get("non-flaky", {}), ck.get("flaky", {})
            counts = (f" ({fl.get('detection', 0):,} of {sum(fl.values()):,} flaky tests at detection; "
                      f"{nf.get('fix', 0):,} of {sum(nf.values()):,} non-flaky tests at a fix commit)" if ck else "")
            L += ["Flaky tests' context is read at the commit where they were found flaky; each fixed twin's at the "
                  f"commit of its fix{counts}. So the non-flaky class is mostly post-fix code, and context can show "
                  "the fix for the whole class, not only for the 44 both-label pairs (40 of which have the same test "
                  "code and differ once context is added). The "
                  "both-label sensitivity removes only the pairs where the test code is the same.", ""]
        if out is None:
            missing = kev_complete(KEV[ds][1])
            L += [(f"Not scored yet: {len(missing)} of 12 Kev runs with context still to finish." if missing
                   else "Not scored yet.") + f" (As of {generated}.)", ""]
        else:
            n = f"{out['n']:,} tests, {out['projects']} projects"
            n += (" (" + ", ".join(f"{c} {k}" for c, k in out["by_category"].items()) + ")" if ds == "reproflake"
                  else f" ({out['n_flaky']:,} flaky)")
            prim = ("BCTS; raw below" if ds == "reproflake" else
                    "AUPRC raw, Brier skill and resolution after Platt; the other method below")
            L += [n + f". Scored {out['generated']}.", "", "Where the tests are (every interval on this dataset is a mixture "
                  "over whether these projects are drawn):", ""] + concentration_md(ds, out)
            L += ["", f"### Kev-4B ({prim})", ""] + kev_rows(ds, out["kev"]["methods"], True)
            L += [""] + kev_rows(ds, out["kev"]["methods"], False)
            if "per_fold" in out["kev"]:
                L += ["", "Per test fold (descriptive, each fold's own tests; Brier skill against the fold's flaky "
                          "rate): context minus test only, primary method. The pooled difference averages over folds "
                          "that move in opposite directions:", ""] + per_fold_md(out)
            L += ["", f"### Jev ({prim})", "",
                  "Context − test only: context with the test-only question minus test only. The sentence: context "
                  "with the added sentence minus context with the test-only question. Combined: with the sentence "
                  "minus test only.", ""] + jev_rows_md(ds, out["jev"]["methods"], True)
            L += [""] + jev_rows_md(ds, out["jev"]["methods"], False)
            if "platt_refit" in out["jev"]:
                L += ["", "The Platt intervals above hold each fold's fit fixed, as every test-only table does. Here "
                          "each fold's Platt is refitted inside every resample as well (a validation test counts as "
                          "many times as its project is drawn), which adds the fit's own variance:", ""] + refit_md(out)
            L += ["", "Jev's answers as returned, split by whether the test has a context piece. On the tests with no "
                      "piece the no-sentence request is byte-identical to the test-only one, so that column is Jev's "
                      "repeat variation:", ""] + sentence_md(out)
            if ds == "reproflake":
                L += ["", "Per category (descriptive): F1, and NIO's AUPRC within fold 1, which holds 100 of NIO's 105 "
                          "tests and has no NIO test in its validation set, so BCTS keeps NIO's bias at 0 there while "
                          "folds 2-4 fit large negative ones:", ""] + describe_md(out)
            L += ["", "### Length-only (raw)", ""] + length_rows(out["length"])
            L += ["", f"### Sensitivity: {SENSITIVITY_TITLES[ds]} (primary method)"] + sensitivity_md(ds, out)
            c = out["checks"]
            longs = sorted({r for v in out["kev"]["long_row_kernels"].values() for r in v})
            L += ["", f"Checks: the test-only points equal the published tables (largest difference: Kev "
                      f"{c['kev_test_only_vs_published']:.1e}, Jev {c['jev_test_only_vs_published']:.1e}, length-only "
                      f"{c['length_test_only_vs_published']:.1e}; the script stops above {CHECK_TOL:g})"
                      f"{KEV_UNCHECKED[ds]}; length-only "
                      f"recomputed from the test-only text equals the published predictions (largest difference "
                      f"{out['length']['recomputed_test_only_max_abs_diff']:.1e}); every Kev run predicts exactly its "
                      f"frozen fold. Jev served {', '.join(out['jev']['versions'])}. Kev read "
                      f"{', '.join(longs) or 'no record'} with its long-row kernels under the GPU guard (context runs "
                      "only)." + CLUSTER_NOTE[ds]]
            if "platt_refit" in out["jev"]:
                L[-1] += (" The refit check's Platt on the full set equals the test-only zero-shot fit (largest difference "
                          f"{out['jev']['platt_refit']['full_set_fit_max_abs_diff']:.1e}).")
        L += ["", f"### Callee resolution and input length ({TITLES[ds].split(',')[0]})", ""] + resolution_md(ds) + [""]
    return L


def write_report():
    scores = {ds: json.loads((OUT / f"score_{ds}.json").read_text(encoding="utf-8"))
              for ds in DATASETS if (OUT / f"score_{ds}.json").exists()}
    text = "\n".join(md_lines(scores, datetime.now().isoformat(sep=" ", timespec="minutes"))).rstrip() + "\n"
    (OUT / "context.md").write_text(text, encoding="utf-8")
    return text


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("step", choices=DATASETS + ("report",))
    a = ap.parse_args()
    if a.step != "report":
        out = (score_reproflake if a.step == "reproflake" else score_idoft)()
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / f"score_{a.step}.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8")
    print(write_report())


if __name__ == "__main__":
    main()
