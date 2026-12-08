"""Per-category results with project-clustered intervals, FlakeBench and ReproFlake.

Every saved model, raw and BCTS (refitted per fold on validation ids only; nothing is retrained or re-queried):
* FlakeBench six-way: CodeBERT CE, RLCD and CE-only Laya-512, Kev-4B (seeds 42-44, folds 1-4), and the hosted
  Clef, Clef-flash and Jev (E13's six-way question). Loading and calibration are `scripts/category_metrics.py`'s
  (`run_probs`) and `scripts/hosted_zeroshot_score.py`'s (`pooled`), so the numbers continue `results/category_metrics`. Hosted "raw"
  is the probabilities as returned there. FlakyLens focal's FlakeBench six-way run joined on its release (2026-11-24).
* FlakeBench `bcts` is BCTS refitted with `BiasCorrectedTS(fix_absent=True)` (ADR 0002, project decision 2026-10-26): test order
  dependency has no validation test in folds 2 and 4, where the default fit drives its bias to about -14.
  `bcts_default` is that original default fit, kept beside it for continuity.
* ReproFlake four-way: the same models plus FlakyLens focal, through `scripts/reproflake_scores.py`
  (`BiasCorrectedTS(fix_absent=True)`; hosted "raw" is the softmax of the clipped log-probabilities), so they
  continue `results/reproflake/scores`; length-only (raw) beside.

Per flaky category c:
* AUPRC: P(c) with c's flaky tests as positives against all other tests (on FlakeBench the non-flaky tests and the
  other categories; on ReproFlake the other categories), pooled over the four test folds, base rate beside it;
* the same AUPRC averaged within folds: each fold's AUPRC, then the mean over the folds where c has positives
  and negatives (the base-rate row averages the same folds' base rates); per-fold values for flagged categories;
* FlakeBench only, AUPRC on flaky tests alone (c against the other four categories), pooled and fold-averaged,
  comparable with ReproFlake;
* precision, recall and F1 of the flaky-only prediction: argmax over the flaky categories' probabilities, on flaky
  tests (the predictions behind flaky-only macro-F1, `src/eval/metrics.py::flaky_only_macro_f1`).
Per model and method: flaky-only macro-F1 (ReproFlake: four-way macro-F1, and the ID/OD/TD macro-F1 beside it,
argmax over those three on their tests) and mean category AUPRC.

Intervals: project-clustered bootstrap (`src/eval/bootstrap.py::project_resamples`, 1,000 resamples, seed
20261013, 95% percentile). A resample is a weight per test (how often its project was drawn), so every statistic
is recomputed on the same resamples. For trained models the statistic is the mean over the three seeds on each
resample; the seed SD of the point values is reported beside it. A cell's statistic is undefined on a resample
without a positive of its category (and AUPRC also without a negative); such resamples are dropped and counted.
Macro-F1 counts a category missing from a resample as 0 (sklearn, zero_division=0; as the ReproFlake intervals).

    python scripts/per_category.py       # -> results/per_category/per_category.{json,md}
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
from scipy.special import softmax

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.calibration.posthoc import BiasCorrectedTS
from src.data.folds import load_folds, project_key
from src.eval.bootstrap import project_resamples
from src.pipeline import CATEGORIES, LOADERS, REPROFLAKE_CATEGORIES, RUNS, fold_splits

OUT = ROOT / "results" / "per_category"
SEEDS = (42, 43, 44)
HOSTED = {"clef": "Clef", "clef-flash": "Clef-flash", "jev": "Jev"}
FB_TRAINED = {"codebert_ce_sixway": "CodeBERT CE", "codebert_focal_flakebench_sixway": "FlakyLens focal",   # FL, 11-24
              "laya512_rlcd_advnone_sixway": "RLCD Laya-512",
              "laya512_ce_sixway": "CE-only Laya-512", "kev4b_sixway": "Kev-4B"}
N_DRAWS = 1000
DRAW_SEED = 20261015                          # as src/eval/metrics.py::category_prior_baselines
METHODS = ("raw", "bcts", "bcts_default")


def _module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- weighted AUPRC on a fixed ranking

class Ranking:
    """One score column sorted once. `ap(pos, w)` is sklearn's average precision of `pos` with sample weights
    `w` (equal to duplicating test i w[i] times), or None without a positive or a negative of positive weight."""

    def __init__(self, score):
        score = np.asarray(score, float)
        self.order = np.argsort(-score, kind="mergesort")
        s = score[self.order]
        self.last = np.r_[np.nonzero(np.diff(s))[0], len(s) - 1]     # last index of each distinct score

    def ap(self, pos, w):
        wp = (w * pos)[self.order]
        wn = (w * (1 - pos))[self.order]
        tp, fp = np.cumsum(wp)[self.last], np.cumsum(wn)[self.last]
        if tp[-1] <= 0 or fp[-1] <= 0:
            return None
        seen = tp + fp
        precision = np.divide(tp, seen, out=np.zeros_like(tp), where=seen > 0)
        recall = tp / tp[-1]
        return float(np.sum(np.diff(recall, prepend=0.0) * precision))


# ---------------------------------------------------------------- panels: one dataset's tests and labels

class Panel:
    """Tests in a fixed order with their label index `y` into `labels`, the flaky category indices `cats`, test
    fold, project group, per test fold the training and validation counts of the flaky categories, whether BCTS
    keeps an absent class's bias at 0 (`fix_absent`), and the category left out of the secondary macro-F1."""

    def __init__(self, name, labels, cats, ids, y, fold, groups, train_counts, val_counts=None, fix_absent=False,
                 secondary_exclude=None):
        self.name, self.labels, self.cats = name, labels, cats
        self.ids, self.y, self.fold, self.groups = list(ids), np.asarray(y), np.asarray(fold), np.asarray(groups)
        self.flaky = np.isin(self.y, cats)
        self.folds = sorted(np.unique(self.fold).tolist())
        self.train_counts = train_counts                  # {fold: counts over `cats`}
        self.val_counts = val_counts or {}                # {fold: counts over `cats`}
        self.fix_absent = fix_absent
        self.secondary_exclude = secondary_exclude        # label index, or None

    def pos(self, c):
        return (self.y == c).astype(float)


def _counts(labels_idx, cats):
    return np.array([list(labels_idx).count(c) for c in cats], float)


def flakebench_panel():
    by_id = {r["test_id"]: r for r in LOADERS["flakebench"]()}
    folds = load_folds("flakebench")
    ids = sorted(folds["fold_of"])
    cats = list(range(1, len(CATEGORIES)))
    train, val = {}, {}
    for k in range(1, 5):
        train[k] = _counts([CATEGORIES.index(r["category"]) for r in fold_splits(k)["train"]], cats)
        val[k] = _counts([CATEGORIES.index(by_id[t]["category"]) for t in folds["validation"][str(k)]], cats)
    return Panel("FlakeBench", CATEGORIES, cats, ids, [CATEGORIES.index(by_id[t]["category"]) for t in ids],
                 [folds["fold_of"][t] for t in ids], [project_key(by_id[t]["project"]) for t in ids], train, val,
                 fix_absent=True), by_id, folds


def reproflake_panel(reproflake_scores):
    data = reproflake_scores.Data()
    cats = list(range(len(REPROFLAKE_CATEGORIES)))
    train, val = {}, {}
    for k in range(1, 5):
        tr = [i for i, t in enumerate(data.ids) if data.fold[i] != k and t not in data.val[k]]
        train[k] = np.bincount(data.y[tr], minlength=len(cats)).astype(float)
        val[k] = np.bincount([data.y[data.pos[t]] for t in data.val[k]], minlength=len(cats)).astype(float)
    return Panel("ReproFlake", REPROFLAKE_CATEGORIES, cats, data.ids, data.y, data.fold, data.groups, train, val,
                 fix_absent=True, secondary_exclude=REPROFLAKE_CATEGORIES.index("NIO")), data


def aligned(panel, ids, probs):
    """`probs` (rows in `ids` order) reordered to the panel's test order."""
    where = {t: i for i, t in enumerate(ids)}
    if set(where) != set(panel.ids):
        raise ValueError(f"{panel.name}: predictions cover {len(where)} tests, the panel {len(panel.ids)}")
    return np.asarray(probs, float)[[where[t] for t in panel.ids]]


# ---------------------------------------------------------------- statistics

def _prf(tp, npred, npos):
    """Precision, recall, F1 with sklearn's zero_division=0, all undefined (None) without a positive."""
    if npos <= 0:
        return None, None, None
    prec = tp / npred if npred > 0 else 0.0
    return prec, tp / npos, 2 * tp / (npred + npos)


class Scorer:
    """Every per-category statistic of one probability matrix on the panel, for any test weights."""

    def __init__(self, panel, P):
        self.p, self.P = panel, np.asarray(P, float)
        self.rank = {c: Ranking(self.P[:, c]) for c in panel.cats}
        self.pred = np.asarray(panel.cats)[self.P[:, panel.cats].argmax(1)]
        ex = panel.secondary_exclude
        if ex is not None:
            self.sec_cats = [c for c in panel.cats if c != ex]
            self.sec_pred = np.asarray(self.sec_cats)[self.P[:, self.sec_cats].argmax(1)]
            self.sec_keep = (panel.flaky & (panel.y != ex)).astype(float)

    def stats(self, w):
        p, out = self.p, {}
        fl = p.flaky.astype(float)
        partial = not p.flaky.all()
        f1s, aps, aps_fl, sec_f1s, sec_aps = [], [], [], [], []
        for c in p.cats:
            pos, name = p.pos(c), p.labels[c]
            ap = self.rank[c].ap(pos, w)
            folds = [self.rank[c].ap(pos, w * (p.fold == k)) for k in p.folds]
            folds = [v for v in folds if v is not None]
            out[f"{name}|auprc"] = ap
            out[f"{name}|auprc_fold_mean"] = float(np.mean(folds)) if folds else None
            if partial:
                ap_fl = self.rank[c].ap(pos, w * fl)
                folds = [self.rank[c].ap(pos, w * fl * (p.fold == k)) for k in p.folds]
                folds = [v for v in folds if v is not None]
                out[f"{name}|auprc_flaky_only"] = ap_fl
                out[f"{name}|auprc_flaky_only_fold_mean"] = float(np.mean(folds)) if folds else None
                aps_fl.append(ap_fl)
            hit = self.pred == c
            prec, rec, f1 = _prf(float(np.sum(w * fl * hit * pos)), float(np.sum(w * fl * hit)),
                                 float(np.sum(w * fl * pos)))
            out[f"{name}|precision"], out[f"{name}|recall"], out[f"{name}|f1"] = prec, rec, f1
            f1s.append(0.0 if f1 is None else f1)
            aps.append(ap)
            if p.secondary_exclude is not None and c != p.secondary_exclude:
                k = self.sec_keep
                hit = self.sec_pred == c
                f = _prf(float(np.sum(w * k * hit * pos)), float(np.sum(w * k * hit)), float(np.sum(w * k * pos)))[2]
                sec_f1s.append(0.0 if f is None else f)
                sec_aps.append(ap)
        # As sklearn's macro-F1 over all categories with zero_division=0 (`macro_f1`, as the ReproFlake intervals): a
        # category missing from a resample counts as 0, while its own F1 cell is undefined there and dropped.
        out["macro_f1"] = float(np.mean(f1s))
        out["mean_auprc"] = None if None in aps else float(np.mean(aps))
        if partial:
            out["mean_auprc_flaky_only"] = None if None in aps_fl else float(np.mean(aps_fl))
        if p.secondary_exclude is not None:
            out["macro_f1_secondary"] = float(np.mean(sec_f1s))
            out["mean_auprc_secondary"] = None if None in sec_aps else float(np.mean(sec_aps))
        return out

    def per_fold_auprc(self):
        """{category: {fold: AUPRC}} at the point estimate (all tests, and flaky tests only where it differs)."""
        p, out = self.p, {}
        for c in p.cats:
            pos = p.pos(c)
            out[p.labels[c]] = {int(k): self.rank[c].ap(pos, (p.fold == k).astype(float)) for k in p.folds}
            if not p.flaky.all():
                out[p.labels[c] + " (flaky tests only)"] = {
                    int(k): self.rank[c].ap(pos, ((p.fold == k) & p.flaky).astype(float)) for k in p.folds}
        return out


def bootstrap(panel, matrices, resamples):
    """{key: {point, sd, lo, hi, dropped, per_seed}} for the mean over `matrices` ({seed: P}), and the per-fold
    AUPRC points (mean over seeds)."""
    scorers = {s: Scorer(panel, P) for s, P in matrices.items()}
    ones = np.ones(len(panel.ids))
    points = {s: sc.stats(ones) for s, sc in scorers.items()}
    keys = list(next(iter(points.values())))
    draws = {k: [] for k in keys}
    for idx in resamples:
        w = np.bincount(idx, minlength=len(panel.ids)).astype(float)
        per = [sc.stats(w) for sc in scorers.values()]
        for k in keys:
            v = [d[k] for d in per]
            draws[k].append(np.nan if any(x is None for x in v) else float(np.mean(v)))
    out = {}
    for k in keys:
        pv = [points[s][k] for s in scorers]
        point = None if any(x is None for x in pv) else float(np.mean(pv))
        vals = np.asarray(draws[k], float)
        kept = vals[~np.isnan(vals)]
        lo, hi = (np.quantile(kept, [0.025, 0.975]) if len(kept) else (np.nan, np.nan))
        out[k] = {"point": point, "sd": (float(np.std(pv, ddof=1)) if len(pv) > 1 and point is not None else None),
                  "lo": float(lo), "hi": float(hi), "dropped": int(len(vals) - len(kept)),
                  "per_seed": {str(s): points[s][k] for s in scorers}}
    folds = [sc.per_fold_auprc() for sc in scorers.values()]
    out["per_fold_auprc"] = {c: {k: (None if any(f[c][k] is None for f in folds) else float(np.mean([f[c][k] for f in folds])))
                                 for k in folds[0][c]} for c in folds[0]}
    return out


def prior_draws(panel, n_draws=N_DRAWS, seed=DRAW_SEED, exclude=None):
    """Per category precision/recall/F1 and macro-F1 when each flaky test's category is drawn at its test fold's
    training shares (mean and SD over draws), and for always predicting the fold's most common training category.
    With `exclude`, the same over the other categories, on their tests only (the ID/OD/TD floor)."""
    rng = np.random.default_rng(seed)
    cats = [c for c in panel.cats if c != exclude]
    keep = panel.flaky & (panel.y != exclude) if exclude is not None else panel.flaky
    fl = np.nonzero(keep)[0]
    y, fold = panel.y[fl], panel.fold[fl]
    cols = [panel.cats.index(c) for c in cats]

    def prf(pred):
        res = {}
        for c in cats:
            tp, npred, npos = np.sum((pred == c) & (y == c)), np.sum(pred == c), np.sum(y == c)
            res[c] = (tp / npred if npred else 0.0, tp / npos if npos else None,
                      2 * tp / (npred + npos) if npred + npos else 0.0)
        return res

    counts = {k: panel.train_counts[k][cols] for k in panel.folds}
    runs = []
    for _ in range(n_draws):
        pred = np.empty(len(fl), int)
        for k in panel.folds:
            m = fold == k
            pred[m] = rng.choice(np.asarray(cats), m.sum(), p=counts[k] / counts[k].sum())
        runs.append(prf(pred))
    majority = np.array([cats[int(counts[k].argmax())] for k in fold])
    out = {"drawn": {}, "majority": {}}
    for c in cats:
        name = panel.labels[c]
        arr = np.array([r[c] for r in runs], float)
        out["drawn"][name] = {m: {"mean": float(arr[:, i].mean()), "sd": float(arr[:, i].std(ddof=1))}
                              for i, m in enumerate(("precision", "recall", "f1"))}
        out["majority"][name] = dict(zip(("precision", "recall", "f1"), map(float, prf(majority)[c])))
    macro = np.array([np.mean([r[c][2] for c in cats]) for r in runs])
    out["drawn_macro_f1"] = {"mean": float(macro.mean()), "sd": float(macro.std(ddof=1))}
    out["majority_macro_f1"] = float(np.mean([out["majority"][panel.labels[c]]["f1"] for c in cats]))
    return out


def category_facts(panel):
    """Per category: tests, base rates (pooled, and averaged over the folds where it has positives), share of its
    largest project, tests per test fold, training and validation tests per fold, and the computed flags."""
    out = {}
    for c in panel.cats:
        m = panel.y == c
        proj, n = np.unique(panel.groups[m], return_counts=True)
        per_fold = {int(k): int((m & (panel.fold == k)).sum()) for k in panel.folds}
        used = [k for k in panel.folds if 0 < per_fold[k] < (panel.fold == k).sum()]
        fl_fold = {k: (panel.flaky & (panel.fold == k)).sum() for k in panel.folds}
        used_fl = [k for k in panel.folds if 0 < per_fold[k] < fl_fold[k]]
        f = {"n": int(m.sum()), "base_rate": float(m.mean()),
             "base_rate_flaky": float(m.sum() / panel.flaky.sum()),
             "base_rate_fold_mean": float(np.mean([per_fold[k] / (panel.fold == k).sum() for k in used])) if used else None,
             "base_rate_flaky_fold_mean": float(np.mean([per_fold[k] / fl_fold[k] for k in used_fl])) if used_fl else None,
             "projects": int(len(proj)), "top_project": str(proj[n.argmax()]),
             "top_project_share": float(n.max() / m.sum()), "top_project_n": int(n.max()),
             "per_fold": per_fold,
             "train_per_fold": {int(k): int(panel.train_counts[k][panel.cats.index(c)]) for k in panel.folds},
             "val_per_fold": {int(k): int(panel.val_counts[k][panel.cats.index(c)]) for k in panel.val_counts}}
        f["flags"] = flags(panel, f)
        out[panel.labels[c]] = f
    return out


def flags(panel, f):
    """Why a category's intervals or BCTS values need care, from its facts."""
    out = []
    if f["top_project_share"] > 0.5:
        out.append(f"{f['top_project_share']:.0%} one project ({f['top_project_n']} of {f['n']}, {f['top_project']}): "
                   "its intervals mostly show whether that project is drawn")
    big = max(f["per_fold"], key=f["per_fold"].get)
    if f["per_fold"][big] > 0.8 * f["n"]:
        out.append(f"test fold {big} holds {f['per_fold'][big]} of {f['n']} after training on {f['train_per_fold'][big]}")
    absent = [k for k, v in f["val_per_fold"].items() if v == 0 and f["per_fold"].get(k, 0) > 0]
    if absent:
        n_aff = sum(f["per_fold"][k] for k in absent)
        what = ("BCTS keeps its bias at 0 there (fix_absent)" if panel.fix_absent else
                "the default BCTS drives its probability to about 0 there, so BCTS cannot recover them")
        if panel.fix_absent and panel.name == "FlakeBench":
            what += "; the original default fit (bcts_default) drove its probability to about 0 there"
        out.append(f"no validation test in fold{'s' if len(absent) > 1 else ''} {', '.join(map(str, absent))} "
                   f"({n_aff} of its {f['n']} tests are tested there): {what}")
    return out


# ---------------------------------------------------------------- loading

def _read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def fix_absent_probs(panel, by_id, folds, val_logits, test_logits):
    """BCTS with fix_absent=True per fold on validation ids: pooled test probabilities in panel order.
    `val_logits` / `test_logits` are {fold: {test_id: logits}}."""
    P = np.zeros((len(panel.ids), len(panel.labels)))
    where = {t: i for i, t in enumerate(panel.ids)}
    for k in range(1, 5):
        vt, tt = sorted(val_logits[k]), sorted(test_logits[k])
        if set(vt) != set(folds["validation"][str(k)]):
            raise ValueError(f"fold {k}: validation predictions are not the frozen validation ids")
        yv = np.array([panel.labels.index(by_id[t]["category"]) for t in vt])
        bc = BiasCorrectedTS(fix_absent=True).fit(np.stack([val_logits[k][t] for t in vt]), yv, vt)
        P[[where[t] for t in tt]] = bc.apply(np.stack([test_logits[k][t] for t in tt]), tt)
    return P


def flakebench_models(panel, by_id, folds, default=True):
    """{name: {kind, per_seed: {seed: {raw, bcts, bcts_default}}}}. `bcts` keeps an absent class's bias at 0 (ADR 0002,
    2026-10-26); `bcts_default` (with `default`) is the original default fit, from the category metrics' and
    the hosted scoring's own calibration."""
    category_metrics = _module("category_metrics")
    hosted_zeroshot = category_metrics.hosted_zeroshot
    models = {}
    for run, name in FB_TRAINED.items():
        per = {}
        for seed in SEEDS:
            ids, probs, _ = category_metrics.run_probs(run, seed, (1, 2, 3, 4), by_id)
            z = {split: {k: {r["test_id"]: np.asarray(r["logits"], float)
                             for r in _read_jsonl(RUNS / run / f"fold{k}_seed{seed}" / f"predictions_{split}.jsonl")}
                         for k in range(1, 5)} for split in ("val", "test")}
            per[seed] = {"raw": aligned(panel, ids, probs["raw"]),
                         "bcts": fix_absent_probs(panel, by_id, folds, z["val"], z["test"])}
            if default:
                per[seed]["bcts_default"] = aligned(panel, ids, probs["bcts"])
        models[name] = {"kind": "fine-tuned", "per_seed": per}
    for model, name in HOSTED.items():
        ans, _ = hosted_zeroshot.answers(model, hosted_zeroshot.OUT)
        ids, probs, _, _ = hosted_zeroshot.pooled(model, "flakebench", "category", ans, by_id, folds)
        logit = lambda t: hosted_zeroshot.log_probs(np.asarray(ans[t, "category"], float), hosted_zeroshot.CLIP[model])
        val = {k: {t: logit(t) for t in folds["validation"][str(k)]} for k in range(1, 5)}
        test = {k: {t: logit(t) for t, f in folds["fold_of"].items() if f == k} for k in range(1, 5)}
        d = {"raw": aligned(panel, ids, probs["raw"]), "bcts": fix_absent_probs(panel, by_id, folds, val, test)}
        if default:
            d["bcts_default"] = aligned(panel, ids, probs["bcts"])
        models[name] = {"kind": "zero-shot", "per_seed": {"zero-shot": d}}
    return models


def reproflake_models(panel, data, reproflake_scores):
    models = {}
    for run, name in reproflake_scores.TRAINED.items():
        per = {}
        for seed in SEEDS:
            lg = reproflake_scores.trained_logits(run, seed)
            if lg is None:
                raise FileNotFoundError(f"{run} seed {seed}")
            raw, cal, _ = reproflake_scores.probabilities(lg, data)
            per[seed] = {"raw": raw, "bcts": cal}
        models[name] = {"kind": "fine-tuned", "per_seed": per}
    for model, name in reproflake_scores.HOSTED.items():
        raw, cal, _ = reproflake_scores.probabilities(reproflake_scores.hosted_logits(model, data), data)
        models[name] = {"kind": "zero-shot", "per_seed": {"zero-shot": {"raw": raw, "bcts": cal}}}
    length, _ = reproflake_scores.baselines(data)
    models["Length-only"] = {"kind": "baseline", "per_seed": {"fit": {"raw": length}}}
    return models


def score_panel(panel, models, resamples):
    out = {"facts": category_facts(panel), "n": len(panel.ids), "n_flaky": int(panel.flaky.sum()),
           "floors": prior_draws(panel), "models": {}}
    if panel.secondary_exclude is not None:
        out["floors_secondary"] = prior_draws(panel, exclude=panel.secondary_exclude)
    for name, m in models.items():
        methods = [k for k in METHODS if any(k in d for d in m["per_seed"].values())]
        out["models"][name] = {"kind": m["kind"], "seeds": [str(s) for s in m["per_seed"]],
                               **{meth: bootstrap(panel, {s: d[meth] for s, d in m["per_seed"].items()}, resamples)
                                  for meth in methods}}
        print(f"  {panel.name} {name}", flush=True)
    return out


# ---------------------------------------------------------------- report

def cell(s, nd=3):
    """'point [lo, hi]', then '(SD x)' over seeds and '†n' for resamples dropped as undefined."""
    if s is None or s["point"] is None:
        return "—"
    out = f"{s['point']:.{nd}f} [{s['lo']:.{nd}f}, {s['hi']:.{nd}f}]"
    if s.get("sd") is not None:
        out += f" (SD {s['sd']:.{nd}f})"
    if s.get("dropped"):
        out += f" †{s['dropped']}"
    return out


TERMS = ["- **AUPRC**: area under the precision-recall curve. Ranking quality for one category; a random ranking "
         "scores the category's base rate (its share of the tests ranked).",
         "- **BCTS**: bias-corrected temperature scaling, the post-hoc calibration for multi-class outputs: one "
         "temperature and one bias per category, fitted on each fold's validation tests. **Raw**: the model's own "
         "probabilities.",
         "- **ID / OD / NIO / TD**: ReproFlake's implementation-dependent, order-dependent, non-idempotent-outcome and "
         "timing-dependent categories.",
         "- **Flaky-only prediction**: the model's most probable flaky category for a flaky test (the non-flaky option "
         "ignored). Precision, recall and F1 are of that prediction, per category; macro-F1 is their mean.",
         "- **SD**: standard deviation over three training seeds (fine-tuned models). The hosted models (Clef, "
         "Clef-flash, Jev) answer once, so they have none; Jev's repeated answers vary by about 0.01-0.02.",
         "- **CE / RLCD / Laya-512 / Kev-4B / CodeBERT / FlakyLens focal**: the fine-tuned models (cross-entropy, "
         "Laya's RLCD objective; FlakyLens's focal-loss recipe on CodeBERT)."]


def render(result):
    L = ["# Per-category results with project-clustered intervals", "",
         "Generated by `scripts/per_category.py`. Each cell is a point value with its 95% project-clustered "
         "interval: 1,000 resamples of whole projects. For fine-tuned models, the point and the interval are of the "
         "mean over seeds 42-44, with the SD over seeds after it. †n: resamples dropped because the cell is "
         "undefined there (no test of the category drawn). The intervals describe how much the value depends on "
         "which projects are in the data. They are not tests: compare models only by the paired comparisons (per "
         "seed, k/3), never by overlapping intervals.", "",
         "Precision is 0 when a model never predicts the category; an interval like [1.000, 1.000] means its few "
         "predictions of that category are always right. AUPRC is pooled over the four test folds (\"pooled\") or "
         "averaged over the folds where the category occurs (\"fold-avg\"). Each fold is calibrated on its own "
         "validation tests, so pooling can move AUPRC by itself.", "", "## Terms", ""] + TERMS + [""]
    for ds, res in result["datasets"].items():
        cats = list(res["facts"])
        partial = res["n_flaky"] < res["n"]
        any_model = next(iter(res["models"].values()))
        methods = [m for m in METHODS if m in any_model]
        L += [f"## {ds}: {res['n']:,} tests, {res['n_flaky']:,} flaky", "",
              "| Category | Tests | Base rate" + (" (all tests) | Base rate (flaky tests)" if partial else "")
              + " | Projects | Largest project | Test fold 1 / 2 / 3 / 4 | Validation fold 1 / 2 / 3 / 4 |",
              "|---" * (8 if partial else 7) + "|"]
        for c, f in res["facts"].items():
            br = f"{f['base_rate']:.4f}" + (f" | {f['base_rate_flaky']:.3f}" if partial else "")
            L.append(f"| {c} | {f['n']} | {br} | {f['projects']} | {f['top_project']} ({f['top_project_share']:.0%}) | "
                     f"{' / '.join(str(f['per_fold'][k]) for k in sorted(f['per_fold']))} | "
                     f"{' / '.join(str(f['val_per_fold'][k]) for k in sorted(f['val_per_fold']))} |")
        flagged = {c: f["flags"] for c, f in res["facts"].items() if f["flags"]}
        if flagged:
            L += ["", "**Flags:**", ""] + [f"- **{c}**: " + "; ".join(v) + "." for c, v in flagged.items()]
        fl = res["floors"]
        L += ["", "### Summary", ""]
        if partial:
            L += ["| Model | Method | Flaky-only macro-F1 | Mean category AUPRC (all tests) | "
                  "Mean category AUPRC (flaky tests only) |", "|---|---|---|---|---|"]
        else:
            L += ["| Model | Method | Four-way macro-F1 | ID/OD/TD macro-F1 | Mean category AUPRC (four) | "
                  "Mean category AUPRC (ID/OD/TD) |", "|---|---|---|---|---|---|"]
        for name, m in res["models"].items():
            for meth in methods:
                if meth not in m:
                    continue
                s = m[meth]
                if partial:
                    L.append(f"| {name} | {meth} | {cell(s['macro_f1'])} | {cell(s['mean_auprc'])} | "
                             f"{cell(s['mean_auprc_flaky_only'])} |")
                else:
                    L.append(f"| {name} | {meth} | {cell(s['macro_f1'])} | {cell(s['macro_f1_secondary'])} | "
                             f"{cell(s['mean_auprc'])} | {cell(s['mean_auprc_secondary'])} |")
        mean_br = np.mean([res["facts"][c]["base_rate"] for c in cats])
        if partial:
            mean_brf = np.mean([res["facts"][c]["base_rate_flaky"] for c in cats])
            L.append(f"| *floors / base rates* | — | drawn at training shares {fl['drawn_macro_f1']['mean']:.3f} "
                     f"(SD {fl['drawn_macro_f1']['sd']:.3f}); most common category {fl['majority_macro_f1']:.3f} | "
                     f"{mean_br:.4f} | {mean_brf:.3f} |")
        else:
            fs = res["floors_secondary"]
            mean_sec = np.mean([res["facts"][c]["base_rate"] for c in cats if c != "NIO"])
            L.append(f"| *floors / base rates* | — | drawn {fl['drawn_macro_f1']['mean']:.3f}; most common "
                     f"{fl['majority_macro_f1']:.3f} | drawn {fs['drawn_macro_f1']['mean']:.3f}; most common "
                     f"{fs['majority_macro_f1']:.3f} | {mean_br:.3f} | {mean_sec:.3f} |")
        L += ["", "Coverage: " + ("FlakeBench has no categorization length baseline. `bcts` keeps a category absent from a fold's validation tests at bias "
                                  "0 (ADR 0002, project decision 2026-10-26); `bcts_default` is the preliminary BCTS, whose bias for "
                                  "it is unbounded, kept for continuity."
                                  if partial else "Length-only is a fitted logistic regression, reported raw.")]
        head = "| Model | Method | Category | AUPRC pooled | AUPRC fold-avg |"
        head += " AUPRC flaky tests only, pooled | AUPRC flaky tests only, fold-avg |" if partial else ""
        L += ["", "### Per category: AUPRC", "", head, "|---" * (head.count("|") - 1) + "|"]
        for c in cats:
            for name, m in res["models"].items():
                for meth in methods:
                    if meth not in m:
                        continue
                    s = m[meth]
                    row = (f"| {name} | {meth} | {c}{' ⚑' if c in flagged else ''} | {cell(s[c + '|auprc'])} | "
                           f"{cell(s[c + '|auprc_fold_mean'])} |")
                    if partial:
                        row += f" {cell(s[c + '|auprc_flaky_only'])} | {cell(s[c + '|auprc_flaky_only_fold_mean'])} |"
                    L.append(row)
            f = res["facts"][c]
            row = f"| *base rate* | — | {c} | {f['base_rate']:.4f} | {f['base_rate_fold_mean']:.4f} |"
            if partial:
                row += f" {f['base_rate_flaky']:.3f} | {f['base_rate_flaky_fold_mean']:.3f} |"
            L.append(row)
        L += ["", "### Per category: precision, recall, F1 (flaky-only prediction)", "",
              "| Model | Method | Category | Precision | Recall | F1 |", "|---|---|---|---|---|---|"]
        for c in cats:
            for name, m in res["models"].items():
                for meth in methods:
                    if meth in m:
                        s = m[meth]
                        L.append(f"| {name} | {meth} | {c}{' ⚑' if c in flagged else ''} | {cell(s[c + '|precision'])} | "
                                 f"{cell(s[c + '|recall'])} | {cell(s[c + '|f1'])} |")
            d, mj = fl["drawn"][c], fl["majority"][c]
            L.append(f"| *floors* | — | {c} | drawn {d['precision']['mean']:.3f}, most common {mj['precision']:.3f} | "
                     f"drawn {d['recall']['mean']:.3f}, most common {mj['recall']:.3f} | "
                     f"drawn {d['f1']['mean']:.3f}, most common {mj['f1']:.3f} |")
        if flagged:
            L += ["", "### Per-fold AUPRC for the flagged categories (point values)", "",
                  "The fold-avg AUPRC weights every fold equally, however few of the category's tests it holds.", "",
                  "| Model | Method | Category | " + " | ".join(f"Fold {k}" for k in (1, 2, 3, 4)) + " |",
                  "|---|---|---|---|---|---|---|"]
            for c in flagged:
                f = res["facts"][c]
                tot = {k: f["per_fold"][k] for k in (1, 2, 3, 4)}
                variants = [c] + ([c + " (flaky tests only)"] if partial else [])
                for v in variants:
                    for name, m in res["models"].items():
                        for meth in methods:
                            if meth in m:
                                pf = m[meth]["per_fold_auprc"][v]
                                vals = [pf.get(k, pf.get(str(k))) for k in (1, 2, 3, 4)]
                                L.append(f"| {name} | {meth} | {v} | "
                                         + " | ".join("—" if x is None else f"{x:.3f}" for x in vals) + " |")
                L.append(f"| *tests of {c}* | — | — | " + " | ".join(str(tot[k]) for k in (1, 2, 3, 4)) + " |")
        L.append("")
    return "\n".join(L)


def main(out=OUT):
    result = {"resamples": 1000, "datasets": {}}
    fb, by_id, folds = flakebench_panel()
    print("FlakeBench: loading", flush=True)
    models = flakebench_models(fb, by_id, folds)
    result["datasets"]["FlakeBench"] = score_panel(fb, models, list(project_resamples(fb.groups)))
    reproflake_scores = _module("reproflake_scores")
    rf, data = reproflake_panel(reproflake_scores)
    print("ReproFlake: loading", flush=True)
    models = reproflake_models(rf, data, reproflake_scores)
    result["datasets"]["ReproFlake"] = score_panel(rf, models, list(project_resamples(rf.groups)))
    out.mkdir(parents=True, exist_ok=True)
    (out / "per_category.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    (out / "per_category.md").write_text(render(result), encoding="utf-8")


if __name__ == "__main__":
    main()
