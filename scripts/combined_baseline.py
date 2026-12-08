"""Final-report C1: does a model add anything beyond the surface features? (the working notes; the plan is
`results/combined_baseline/PREREG.md`, signed on 2026-11-10 before any C1 number existed.)

FlakeBench detection, the four frozen test folds. For each test fold k, two logistic regressions are fitted on fold k's
validation tests with the published surface baseline's settings (`StandardScaler`, then L2 `LogisticRegression`, C = 1,
lbfgs, max_iter 5000, class weights off) and applied to fold k's test tests:
* the refitted baseline: 4 length features and 6 surface features of the model input (10 features);
* the combined model: the same 10 plus one model's raw score as a log-odds (11 features).
Six rows (Kev-4B's binary head primary, its six-way head, CodeBERT CE over seeds 42-44; Jev, Clef and Clef-flash
on their six-way answers' 1 - P(non-flaky), clipped as N2's Platt input). Statistic: fold-averaged AUPRC, combined
minus refitted baseline.

Resamples: the published project draws (seed 20261013); past 1,000, A13's per-resample generators (A15). Each resample
weights the test tests and the validation tests by the same draw and refits both regressions on the validation tests,
each counted as often as its project is drawn (A13's refit rule); a resample leaving a fold's validation one class is
dropped. Fine-tuned rows: A13's two-level interval of the seed mean (seeds drawn by A13's shared draw) and each seed's
own interval (k/3). Hosted rows: projects and refits; Jev has no run term on FlakeBench (flagged).

Verdict (the signed rule): a gain (loss) needs the 95% interval above (below) zero, for fine-tuned rows all three
seeds' own intervals on the same side, the Holm-adjusted p (A3's p and Holm over the six rows) below 0.05, and
|point| above A14's 0.03; anything else is level, then equivalent (TOST: the 90% interval inside +-0.03, A23) or
inconclusive. The published intervals use the first 1,000 resamples; all 10,000 give A15's stability check (ten
replicates agree, 10,000 agrees with 1,000, no bound the verdict rests on within 2 Monte Carlo SEs of its cut).
Sensitivity: the 126 tests IDoFT labels flaky counted as flaky (A25), in fits and evaluation alike.

The script stops unless (1) every model's raw fold-averaged AUPRC and the published surface baseline's reproduce A9 to
1e-9, and each model's log-odds ranks its test tests as its published score does; (2) the 10 features refitted on the
training tests reproduce the published baseline's predictions to 1e-9; (3) a refit with every validation test counted
once is the point fit; (4) the first 1,000 project draws are the published ones.

    python scripts/combined_baseline.py                        # 10,000 resamples, 8 processes -> results/combined_baseline/c1.{json,md}
    python scripts/combined_baseline.py --resamples 40 --out .scratch/c1/smoke    # a timing run, not reported
"""
import argparse
import functools
import importlib.util
import itertools
import json
import multiprocessing as mp
import os
import sys
import time
from collections import Counter
from pathlib import Path

# One BLAS thread per process, before numpy: many small fits in forked workers (A13's measured trap).
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np
from scipy.special import logsumexp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

OUT = ROOT / "results" / "combined_baseline"
PREREG = "results/combined_baseline/PREREG.md"
THRESHOLD = 0.03                     # A14's FlakeBench AUPRC threshold; checked against equivalence.SESOI
ALPHA = 0.05
PUBLISHED = 1000                     # the published resample count; the reported intervals use these draws
REPLICATE = 1000                     # A15's replicate size
MC_Z = 2                             # A15: a bound within 2 Monte Carlo SEs of its cut could fall either side
CHECK_TOL = 1e-9
SEEDS = (42, 43, 44)
WORKERS = 8
ARMS = ("primary", "relabelled")
ROWS = (  # (name, kind, source, head or None, A9's name)
    ("Kev-4B (binary head)", "run", "kev4b", "binary", "Kev-4B (binary head)"),
    ("Kev-4B (six-way head)", "run", "kev4b_sixway", "sixway", "Kev-4B (six-way head)"),
    ("CodeBERT CE", "run", "codebert_ce", "binary", "CodeBERT CE"),
    ("Jev", "hosted", "jev", None, "Jev (six-way P(flaky))"),
    ("Clef", "hosted", "clef", None, "Clef (six-way P(flaky))"),
    ("Clef-flash", "hosted", "clef-flash", None, "Clef-flash (six-way P(flaky))"),
)
BASELINE_A9 = "Length + surface features"
BASELINE_CSV = "predictions_flakebench_fresh_length_plus_boundary.csv"   # the published baseline's predictions


@functools.lru_cache(maxsize=None)
def _m(name):
    """A sibling script as a module, registered by name so forked workers and pickling see one copy."""
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- the two regressions

def fit_predict(Xv, yv, Xt):
    """The published surface baseline's fit (`length_baselines.py::fit_predict`), named in full."""
    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import StandardScaler
    sc = StandardScaler().fit(Xv)
    # L2 is the default penalty; naming it is deprecated in this scikit-learn (1.8), so only C is named.
    clf = LogisticRegression(C=1.0, solver="lbfgs", max_iter=5000).fit(sc.transform(Xv), yv)
    return clf.predict_proba(sc.transform(Xt))[:, 1]


def design(X, z=None):
    """The refitted baseline's features, or the combined model's: the same columns plus the score last."""
    return X if z is None else np.column_stack([X, z])


def refit(X, y, parts, w=None):
    """Predictions on every test position, each fold fitted on its validation tests counted `w[pos]` times (None:
    each once, the point fit). `parts` is [(validation positions, test positions, z_val, z_test)] per fold, z None
    for the refitted baseline. None when a fold's weighted validation tests hold one class only."""
    P = np.full(len(y), np.nan)
    for vp, tp, zv, zt in parts:
        local = np.arange(len(vp)) if w is None else np.repeat(np.arange(len(vp)), w[vp].astype(int))
        yv = y[vp][local]
        if len(local) == 0 or len(np.unique(yv)) < 2:
            return None
        Xv = design(X[vp], zv)[local]
        P[tp] = fit_predict(Xv, yv, design(X[tp], zt))
    return P


def fold_ap(P, y, w, fold, folds):
    """Fold-averaged AUPRC: each fold's weighted average precision (F4's `Ranking.ap`), averaged over folds."""
    rank = _m("per_category").Ranking(P)
    vals = [rank.ap(y, w * (fold == k)) for k in folds]
    return None if any(v is None for v in vals) else float(np.mean(vals))


def one_class(y, parts, w):
    """True when some fold's weighted validation tests hold one class only (the resample is dropped)."""
    return any(len(np.unique(y[vp][w[vp] > 0])) < 2 for vp, *_ in parts)


# ---------------------------------------------------------------- data

def binary_logodds(logits, head):
    """The raw score as a log-odds: the binary head's logit difference; the six-way head's log-odds of 1 - P(non-flaky)."""
    L = np.asarray(logits, float)
    return L[:, 1] - L[:, 0] if head == "binary" else logsumexp(L[:, 1:], axis=1) - L[:, 0]


def hosted_logodds(p_flaky, clip):
    """N2's Platt input (`hosted_zeroshot_score.py::detection_logits`): log-odds of P(flaky) clipped to [clip, 1 - clip]."""
    p = np.clip(np.asarray(p_flaky, float), clip, 1.0 - clip)
    return np.log(p) - np.log1p(-p)


def _jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def load():
    """Panel, features, fold parts per unit (row x seed) and the published values the checks read."""
    from src.data.folds import load_folds
    from src.data.inputs import model_input
    from src.features.boundary import boundary_features
    from src.features.length import length_features
    from src.pipeline import LOADERS, RUNS
    F6, E13 = _m("usefulness"), _m("hosted_zeroshot_score")
    ids, y, groups, fold = F6.detection_panel("flakebench")
    pos = {t: i for i, t in enumerate(ids)}
    frozen = load_folds("flakebench")
    folds = sorted(np.unique(fold).tolist())
    recs = {r["test_id"]: r for r in LOADERS["flakebench"]()}
    texts = [str(model_input(recs[t])) for t in ids]
    X = np.hstack([np.array([length_features(t) for t in texts], float),
                   np.array([boundary_features(t) for t in texts], float)])
    val_ids = {k: sorted(frozen["validation"][str(k)]) for k in folds}
    test_ids = {k: sorted(t for t in ids if frozen["fold_of"][t] == k) for k in folds}
    vpos = {k: np.array([pos[t] for t in val_ids[k]]) for k in folds}
    tpos = {k: np.array([pos[t] for t in test_ids[k]]) for k in folds}
    base_parts = [(vpos[k], tpos[k], None, None) for k in folds]

    units, raw = [], {}
    for name, kind, src, head, _ in ROWS:
        if kind == "run":
            for s in SEEDS:
                parts = []
                for k in folds:
                    d = RUNS / src / f"fold{k}_seed{s}"
                    zs = {}
                    for split, want in (("val", val_ids[k]), ("test", test_ids[k])):
                        rows = {r["test_id"]: r["logits"] for r in _jsonl(d / f"predictions_{split}.jsonl")}
                        if sorted(rows) != want:
                            raise SystemExit(f"{src} fold {k} seed {s}: {split} ids differ from the frozen folds")
                        zs[split] = binary_logodds([rows[t] for t in want], head)
                    parts.append((vpos[k], tpos[k], zs["val"], zs["test"]))
                units.append({"row": name, "seed": str(s), "parts": parts})
                m = F6.run_scores(src, head, s)
                raw[name, str(s)] = np.array([m[t] for t in ids], float)
        else:
            m = F6.hosted_scores(src, "category", E13)
            p = np.array([m[t] for t in ids], float)
            z = hosted_logodds(p, E13.CLIP[src])
            units.append({"row": name, "seed": None, "clip": E13.CLIP[src],
                          "parts": [(vpos[k], tpos[k], z[vpos[k]], z[tpos[k]]) for k in folds]})
            raw[name, None] = p
    relabel = _m("label_noise").noise_sets()["idoft_flaky"]
    y_rel = np.where(np.array([t in relabel for t in ids]), 1, y).astype(float)
    sizes = [{"fold": k, "test": len(tpos[k]), "test_flaky": int(y[tpos[k]].sum()), "validation": len(vpos[k]),
              "validation_flaky": int(y[vpos[k]].sum()),
              "validation_projects": len(set(groups[vpos[k]].tolist()))} for k in folds]
    return {"ids": ids, "y": np.asarray(y, float), "y_rel": y_rel, "groups": groups, "fold": fold, "folds": folds,
            "X": X, "base_parts": base_parts, "units": units, "raw": raw, "sizes": sizes,
            "n_relabelled": int(sum(t in relabel for t in ids)), "frozen": frozen}


# ---------------------------------------------------------------- the four checks

def check_published(D):
    """Checks 1-4 of the plan; returns their record or stops."""
    F6, A23 = _m("usefulness"), _m("equivalence")
    A13 = _m("two_level")
    from src.eval.bootstrap import project_resamples
    y, fold, folds, n = D["y"], D["fold"], D["folds"], len(D["y"])
    ones = np.ones(n)
    a9 = json.loads((ROOT / "results" / "fold_detection" / "fold_detection.json").read_text(encoding="utf-8"))
    a9 = a9["flakebench"]["models"]
    bad, rec = [], {}
    if A23.SESOI["fb_auprc"] != THRESHOLD:
        bad.append(("threshold", THRESHOLD, A23.SESOI["fb_auprc"]))
    # (1) raw fold-averaged AUPRC against A9, and the log-odds rank test tests as the published score does
    for name, kind, _, _, a9name in ROWS:
        keys = [k for k in D["raw"] if k[0] == name]
        mine = float(np.mean([fold_ap(D["raw"][k], y, ones, fold, folds) for k in keys]))
        pub = a9[a9name]["values"]["auprc_fold"]["point"]
        rec[name] = {"raw_auprc_fold": mine, "a9": pub}
        if abs(mine - pub) > CHECK_TOL:
            bad.append(("A9", name, mine, pub))
        for u in (u for u in D["units"] if u["row"] == name):
            z = np.full(n, np.nan)
            for vp, tp, zv, zt in u["parts"]:
                z[tp] = zt
            p = D["raw"][name, u["seed"]]
            if "clip" in u:                                  # the clip can merge the extremes; compare like with like
                p = np.clip(p, u["clip"], 1.0 - u["clip"])
            if abs(fold_ap(z, y, ones, fold, folds) - fold_ap(p, y, ones, fold, folds)) > CHECK_TOL:
                bad.append(("log-odds ranking", name, u["seed"]))
    csv_p = F6.csv_scores(BASELINE_CSV)
    pub_p = np.array([csv_p[t] for t in D["ids"]], float)
    base_pub = fold_ap(pub_p, y, ones, fold, folds)
    rec[BASELINE_A9] = {"published_auprc_fold": base_pub, "a9": a9[BASELINE_A9]["values"]["auprc_fold"]["point"]}
    if abs(base_pub - rec[BASELINE_A9]["a9"]) > CHECK_TOL:
        bad.append(("A9 baseline", base_pub, rec[BASELINE_A9]["a9"]))
    # (2) the 10 features fitted on the training tests reproduce the published baseline
    train_p = np.full(n, np.nan)
    for k, (vp, tp, _, _) in zip(folds, D["base_parts"]):
        train = np.array([fold[i] != k for i in range(n)]) & ~np.isin(np.arange(n), vp)
        train_p[tp] = fit_predict(D["X"][train], y[train], D["X"][tp])
    gap = float(np.max(np.abs(train_p - pub_p)))
    rec["training_refit_max_abs_diff"] = gap
    if gap > CHECK_TOL:
        bad.append(("training refit", gap))
    # (3) every validation test counted once is the point fit
    for parts in [D["base_parts"]] + [u["parts"] for u in D["units"]]:
        if not np.array_equal(refit(D["X"], y, parts, None), refit(D["X"], y, parts, ones), equal_nan=True):
            bad.append(("unit weights", "refit differs from the point fit"))
            break
    # (4) the first 1,000 project draws are the published ones
    idx, _ = A13.project_draws(D["groups"], n)
    pub_draws = list(project_resamples(D["groups"]))
    if len(pub_draws) != PUBLISHED or any(not np.array_equal(idx[r], pub_draws[r]) for r in (0, 1, PUBLISHED - 1)):
        bad.append(("project draws", "differ from the published ones"))
    if bad:
        raise SystemExit(f"C1 checks failed: {bad}")
    rec["passed"] = ["A9 values and log-odds ranking", "training refit", "unit weights", "project draws",
                     "threshold = A23 SESOI fb_auprc"]
    return rec


# ---------------------------------------------------------------- resampling

_JOB = {}


def _resample(r):
    """[arm][0 = refitted baseline, 1.. = units] fold-averaged AUPRC in resample r (NaN: dropped)."""
    J = _JOB
    w = J["weights"][r]
    out = np.full((len(ARMS), 1 + len(J["units"])), np.nan)
    for a, y in enumerate(J["ys"]):
        if one_class(y, J["base_parts"], w):
            continue
        out[a, 0] = fold_ap(refit(J["X"], y, J["base_parts"], w), y, w, J["fold"], J["folds"])
        for u, parts in enumerate(J["units"]):
            out[a, 1 + u] = fold_ap(refit(J["X"], y, parts, w), y, w, J["fold"], J["folds"])
    return out


def resample_all(D, n_resamples, workers):
    A13 = _m("two_level")
    _, weights = A13.project_draws(D["groups"], len(D["y"]))
    _JOB.update(weights=weights, ys=(D["y"], D["y_rel"]), X=D["X"], base_parts=D["base_parts"],
                units=[u["parts"] for u in D["units"]], fold=D["fold"], folds=D["folds"])
    if workers <= 1:
        res = [_resample(r) for r in range(n_resamples)]
    else:
        with mp.get_context("fork").Pool(workers) as pool:
            res = pool.map(_resample, range(n_resamples), chunksize=max(1, n_resamples // (workers * 20)))
    return np.stack(res)                                     # (resamples, arms, 1 + units)


def point_values(D):
    ones = np.ones(len(D["y"]))
    out = np.full((len(ARMS), 1 + len(D["units"])), np.nan)
    for a, y in enumerate((D["y"], D["y_rel"])):
        out[a, 0] = fold_ap(refit(D["X"], y, D["base_parts"]), y, ones, D["fold"], D["folds"])
        for u, unit in enumerate(D["units"]):
            out[a, 1 + u] = fold_ap(refit(D["X"], y, unit["parts"]), y, ones, D["fold"], D["folds"])
    return out


# ---------------------------------------------------------------- intervals and verdicts

def interval(point, values, level=0.95):
    v = np.asarray(values, float)
    kept = v[~np.isnan(v)]
    q = (1 - level) / 2
    lo, hi = np.quantile(kept, [q, 1 - q]) if len(kept) else (np.nan, np.nan)
    return {"point": float(point), "lo": float(lo), "hi": float(hi), "dropped": int(len(v) - len(kept))}


def two_level(seed_diffs, r_index):
    """Per resample, the mean of the seed differences over A13's shared draw of three seeds with replacement."""
    A13 = _m("two_level")
    out = np.empty(len(r_index))
    for i, r in enumerate(r_index):
        out[i] = np.mean(seed_diffs[i, A13.seed_pick(seed_diffs.shape[1], r)])
    return out


def verdict(ci95, per_seed, p_holm, point, ci90, threshold=THRESHOLD, alpha=ALPHA):
    """The signed rule: "gain" / "loss" when every condition holds, else "level, equivalent" or "level, inconclusive"."""
    side = "gain" if ci95["lo"] > 0 else "loss" if ci95["hi"] < 0 else None
    if side and per_seed and not all((s["lo"] > 0) if side == "gain" else (s["hi"] < 0) for s in per_seed):
        side = None
    if side and p_holm is not None and p_holm < alpha and abs(point) > threshold:
        return side
    return "level, equivalent" if ci90["lo"] > -threshold and ci90["hi"] < threshold else "level, inconclusive"


def why_level(row, threshold=THRESHOLD, alpha=ALPHA):
    """Which conditions of a gain or loss a level row misses (empty for a gain or loss)."""
    if not row["verdict"].startswith("level"):
        return []
    d, out = row["diff"], []
    side = "gain" if d["point"] > 0 else "loss"
    if not (d["lo"] > 0 if side == "gain" else d["hi"] < 0):
        out.append("95% interval includes zero")
    if row["per_seed"] and not all((s["lo"] > 0) if side == "gain" else (s["hi"] < 0) for s in row["per_seed"]):
        out.append(f"{row['k_above'] if side == 'gain' else row['k_below']}/3 seeds")
    if row["p_holm"] is None or row["p_holm"] >= alpha:
        out.append("Holm")
    if abs(d["point"]) <= threshold:
        out.append(f"below {threshold}")
    return out


def row_draws(D, values, arm, r_index):
    """{row: (point, two-level draws, [(seed, point, draws)])} for one arm and a block of resamples."""
    pts, draws = D["point"][arm], values[:, arm, :]
    out = {}
    for name, kind, *_ in ROWS:
        us = [i for i, u in enumerate(D["units"]) if u["row"] == name]
        diffs = draws[:, [1 + i for i in us]] - draws[:, [0]]
        dpts = [pts[1 + i] - pts[0] for i in us]
        if kind == "run":
            seeds = [(D["units"][i]["seed"], dpts[j], diffs[:, j]) for j, i in enumerate(us)]
            out[name] = (float(np.mean(dpts)), two_level(diffs, r_index), seeds)
        else:
            out[name] = (dpts[0], diffs[:, 0], [])
    return out


def summarize(rd):
    """Rows with intervals, Holm over the six and the verdict, from `row_draws`."""
    A3 = _m("top_pairs")
    rows = []
    for name, (point, d, seeds) in rd.items():
        per = [{"seed": s, **interval(p, v)} for s, p, v in seeds]
        rows.append({"model": name, "diff": interval(point, d), "ci90": interval(point, d, 0.90),
                     "per_seed": per, "k_above": sum(s["lo"] > 0 for s in per),
                     "k_below": sum(s["hi"] < 0 for s in per), "p": A3.p_two_sided(d)})
    for r, q in zip(rows, A3.holm([r["p"] for r in rows])):
        r["p_holm"] = q
        r["verdict"] = verdict(r["diff"], r["per_seed"], q, r["diff"]["point"], r["ci90"])
        r["why_level"] = why_level(r)
    return rows


def mcse(values, p):
    return _m("borderline").mcse(values, p)


def _moves(b, se, cut, sign):
    """b, and b put just across `cut` when it lies within MC_Z Monte Carlo SEs of it."""
    if np.isnan(se) or abs(b - cut) >= MC_Z * se:
        return [b]
    return [b, cut + (1e-12 if b <= cut else -1e-12)]


def possible(row, se):
    """Every verdict reachable by moving the bounds it rests on within 2 Monte Carlo SEs across their cuts: the 95%
    bounds and the seeds' bounds at zero (A15), and the 90% bounds at +-THRESHOLD (the equivalence cut)."""
    d, c90 = row["diff"], row["ci90"]
    opts = [[{**d, "lo": a, "hi": b} for a in _moves(d["lo"], se["lo"], 0, 1) for b in _moves(d["hi"], se["hi"], 0, -1)]]
    for s, (sl, sh) in zip(row["per_seed"], se["seeds"]):
        opts.append([{**s, "lo": a, "hi": b} for a in _moves(s["lo"], sl, 0, 1) for b in _moves(s["hi"], sh, 0, -1)])
    opts.append([{**c90, "lo": a, "hi": b} for a in _moves(c90["lo"], se["lo90"], -THRESHOLD, 1)
                 for b in _moves(c90["hi"], se["hi90"], THRESHOLD, -1)])
    out = set()
    for combo in itertools.product(*opts):
        out.add(verdict(combo[0], list(combo[1:-1]), row["p_holm"], d["point"], combo[-1]))
    return out


def stability(published, full, replicates, se):
    """A15's rule for one row: replicates agree, 10,000 agrees with the published 1,000, no bound near its cut."""
    reps = [r["verdict"] for r in replicates]
    reasons = []
    if len(set(reps)) > 1:
        reasons.append("replicates differ")
    if full["verdict"] != published["verdict"]:
        reasons.append("10,000 resamples differ from the published 1,000")
    poss = possible(full, se)
    if poss != {full["verdict"]}:
        reasons.append("within 2 Monte Carlo SEs of a cut")
    return {"published": published["verdict"], "at_10000": full["verdict"], "replicates": dict(Counter(reps)),
            "possible": sorted(poss), "stable": not reasons, "reasons": reasons}


def analyse(D, values):
    """Per arm: the published rows (first 1,000), the 10,000 rows, replicate verdicts and stability."""
    n = values.shape[0]
    out = {}
    for a, arm in enumerate(ARMS):
        pub_n = min(n, PUBLISHED)
        published = summarize(row_draws(D, values[:pub_n], a, range(pub_n)))
        arm_out = {"rows": published, "baseline_refitted": float(D["point"][a, 0])}
        for r in published:
            us = [i for i, u in enumerate(D["units"]) if u["row"] == r["model"]]
            r["refitted_baseline"] = float(D["point"][a, 0])
            r["combined"] = float(np.mean([D["point"][a, 1 + i] for i in us]))
        if n > PUBLISHED and n % REPLICATE == 0:
            full_rd = row_draws(D, values, a, range(n))
            full = summarize(full_rd)
            reps = [summarize(row_draws(D, values[s:s + REPLICATE], a, range(s, s + REPLICATE)))
                    for s in range(0, n, REPLICATE)]
            for j, r in enumerate(published):
                point, d, seeds = full_rd[r["model"]]
                se = {"lo": mcse(d, 0.025), "hi": mcse(d, 0.975), "lo90": mcse(d, 0.05), "hi90": mcse(d, 0.95),
                      "seeds": [(mcse(v, 0.025), mcse(v, 0.975)) for _, _, v in seeds]}
                r["at_10000"] = {k: full[j][k] for k in ("diff", "ci90", "per_seed", "p_holm", "verdict")}
                r["mc_se"] = {k: v for k, v in se.items() if k != "seeds"}
                r["stability"] = stability(r, full[j], [rep[j] for rep in reps], se)
        out[arm] = arm_out
    return out


# ---------------------------------------------------------------- report

def sentence(row):
    """The plan's §5 sentence for one row (numbers filled in)."""
    d, c90, m = row["diff"], row["ci90"], row["model"]
    seeds = f" ({row['k_above']}/3 seeds)" if row["per_seed"] else ""
    iv = f"{d['point']:+.3f} [{d['lo']:+.3f}, {d['hi']:+.3f}]"
    v = row["verdict"]
    if v == "gain":
        return (f"Adding {m}'s score to the surface-feature regression raises fold-averaged AUPRC by {iv}{seeds}: "
                "the model carries signal the surface features lack.")
    if v == "loss":
        return (f"Adding {m}'s score lowers fold-averaged AUPRC by {iv}: with a few dozen flaky validation tests per "
                "fold, the extra input costs more in fitting than it adds.")
    if v == "level, equivalent":
        return (f"Adding {m}'s score to the surface-feature regression changes fold-averaged AUPRC by {iv}; gains "
                f"larger than {THRESHOLD:.2f} are ruled out, so the model adds no ranking signal beyond the surface features.")
    return (f"Adding {m}'s score changes fold-averaged AUPRC by {iv}: no gain is shown, but the data cannot rule out "
            f"one of up to {max(c90['hi'], 0.0):.3f}.")


def headline(rows):
    lines = [sentence(rows[0])]
    if not rows[0]["verdict"] == "gain":
        lines += [f"(Also: {sentence(r)})" for r in rows[1:] if r["verdict"] == "gain"]
    return " ".join(lines)


def _iv(s, nd=3):
    return f"{s['point']:+.{nd}f} [{s['lo']:+.{nd}f}, {s['hi']:+.{nd}f}]"


def render(res):
    L = ["# C1: does a model add anything beyond the surface features?", "",
         f"`python scripts/combined_baseline.py`, run as pre-registered in `{PREREG}` (signed on 2026-11-10). "
         "FlakeBench detection, four frozen test folds. Both regressions are fitted on each fold's validation tests "
         "with the published surface baseline's settings: the refitted baseline on 4 length features and 6 surface "
         "features of the test code (how the snippet begins and ends), the combined model on the same plus one "
         "model's raw score as a log-odds. Difference = combined minus refitted baseline, fold-averaged AUPRC.", "",
         f"Intervals: the published {PUBLISHED:,} project resamples, with both regressions refitted in every resample "
         "(each validation test counted as often as its project is drawn); fine-tuned rows add seeds 42-44 drawn with "
         "replacement (two-level interval of the seed mean) and report each seed's own interval (k/3). "
         f"Holm over the six rows. A gain needs the interval above zero, 3/3 for fine-tuned rows, Holm p < {ALPHA} and "
         f"|difference| > {THRESHOLD}; level rows get a TOST (equivalent when the 90% interval lies inside "
         f"+-{THRESHOLD}). Stability: {res['resamples']:,} resamples as ten replicates of {REPLICATE:,}.", "",
         "## Verdict", "", res["sentence"], ""]
    for arm, title in (("primary", "Primary"), ("relabelled", "Sensitivity: the 126 tests IDoFT labels flaky "
                                                               "counted as flaky (A25); never decides the verdict")):
        a = res["arms"][arm]
        L += [f"## {title}", "",
              "| Model | Refitted baseline | Combined | Difference [95% CI] | k/3 above / below | Holm p | Verdict | "
              "Level because | TOST 90% interval | Stable at 10,000 |", "|---|---|---|---|---|---|---|---|---|---|"]
        for r in a["rows"]:
            k = f"{r['k_above']} / {r['k_below']}" if r["per_seed"] else "single interval"
            st = r.get("stability")
            stable = "n/a" if st is None else ("yes" if st["stable"] else "**not stable**: " + "; ".join(st["reasons"]))
            tost = f"[{r['ci90']['lo']:+.3f}, {r['ci90']['hi']:+.3f}]" if r["verdict"].startswith("level") else ""
            ph = "" if r["p_holm"] is None else f"{r['p_holm']:.3f}"
            L.append(f"| {r['model']} | {r['refitted_baseline']:.3f} | {r['combined']:.3f} | {_iv(r['diff'])} | {k} | "
                     f"{ph} | {r['verdict']} | {', '.join(r['why_level'])} | {tost} | {stable} |")
        drop = max(r["diff"]["dropped"] for r in a["rows"])
        L += ["", f"Dropped resamples (a fold's weighted validation tests one class only): {drop}.", ""]
    ref = res["checks"][BASELINE_A9]
    L += ["## Reference and notes", "",
          f"- Surface baseline as published (fitted on each fold's training tests): fold-averaged AUPRC "
          f"{ref['published_auprc_fold']:.3f}. Refitted on validation tests only: "
          f"{res['arms']['primary']['baseline_refitted']:.3f}.",
          "- Per-seed differences (fine-tuned rows): " + "; ".join(
              f"{r['model']} " + ", ".join(f"{s['seed']} {_iv(s)}" for s in r["per_seed"])
              for r in res["arms"]["primary"]["rows"] if r["per_seed"]) + ".",
          "- Jev has one run on FlakeBench, so its interval has no run-to-run term (as in A13).",
          "- Validation tests per fold: " + "; ".join(
              f"fold {s['fold']} {s['validation']:,} ({s['validation_flaky']} flaky, {s['validation_projects']} projects)"
              for s in res["validation"]) + ".",
          f"- Checks passed: {', '.join(res['checks']['passed'])}.",
          f"- Runtime {res['runtime_s'] / 60:.1f} min on {res['workers']} processes.", ""]
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--resamples", type=int, default=10_000)
    ap.add_argument("--workers", type=int, default=WORKERS)
    ap.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args(argv)
    t0 = time.time()
    D = load()
    print(f"loaded {len(D['ids'])} tests, {len(D['units'])} score columns ({time.time() - t0:.0f} s)", flush=True)
    checks = check_published(D)
    print(f"checks passed ({time.time() - t0:.0f} s)", flush=True)
    D["point"] = point_values(D)
    values = resample_all(D, args.resamples, args.workers)
    print(f"{args.resamples} resamples ({time.time() - t0:.0f} s)", flush=True)
    arms = analyse(D, values)
    res = {"prereg": PREREG, "resamples": args.resamples, "published_resamples": PUBLISHED, "threshold": THRESHOLD,
           "alpha": ALPHA, "workers": args.workers, "validation": D["sizes"], "n_relabelled": D["n_relabelled"],
           "checks": checks, "arms": arms, "sentence": headline(arms["primary"]["rows"]),
           "runtime_s": time.time() - t0}
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "combined_baseline.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    (args.out / "combined_baseline.md").write_text(render(res), encoding="utf-8")
    print(res["sentence"], flush=True)
    return res


if __name__ == "__main__":
    main()
