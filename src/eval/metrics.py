"""Flaky-test metrics: discrimination, calibration and selective prediction.

Definitions follow the project's evaluation protocol. Calibration is reported several ways, because the
non-flaky class is easy and dominates overall numbers:
  * top-label ECE: confidence = max(p, 1-p) against whether the predicted class is right;
  * flaky-class ECE: p_flaky against the observed flaky rate in each bin;
  * class-wise ECE: the mean over classes of each class's ECE. For binary input it equals the
    flaky-class ECE (equal-width bins of 1-p mirror those of p); it adds information for six-way;
  * signed gaps: mean confidence - accuracy (top label), and mean P(flaky) - flaky rate (flaky class);
    > 0 is over-confident / over-predicting flakiness.
ECE uses 15 bins, equal-width or equal-mass. Calibration verdicts use the Brier skill score and the
resolution term, never ECE alone.

`report` gives every metric overall, per category and on flaky tests only (see its docstring).
"""
import numpy as np
from sklearn.metrics import average_precision_score, f1_score, matthews_corrcoef

N_BINS = 15
EPS = 1e-6                      # NLL clipping; pass a larger `eps` for rounded outputs (Jev's 0.00 / 1.00)
MIN_BIN = 10                    # bins under 10 predictions are flagged on diagrams
ERROR_LEVELS = (0.01, 0.05, 0.10)


# ---------------------------------------------------------------- binning and ECE

def bin_ids(score, n_bins=N_BINS, scheme="width"):
    """Bin index per prediction. "width": equal-width on [0, 1]; "mass": equal-count by rank (ties in
    score may straddle a boundary; prediction order then decides, after a stable sort)."""
    score = np.asarray(score, float)
    if scheme == "width":
        return np.minimum((score * n_bins).astype(int), n_bins - 1)
    if scheme == "mass":
        order = np.argsort(score, kind="mergesort")
        ids = np.empty(len(score), int)
        ids[order] = np.arange(len(score)) * n_bins // max(len(score), 1)
        return ids
    raise ValueError(f"unknown binning scheme {scheme!r}")


def ece(score, target, n_bins=N_BINS, scheme="width"):
    """sum_b |S_b|/N * |mean(target in b) - mean(score in b)| for a probability `score` and 0/1 `target`."""
    score, target = np.asarray(score, float), np.asarray(target, float)
    if len(score) == 0:
        return None
    b = bin_ids(score, n_bins, scheme)
    total = 0.0
    for k in np.unique(b):
        m = b == k
        total += m.mean() * abs(score[m].mean() - target[m].mean())
    return float(total)


def reliability_table(score, target, n_bins=N_BINS, scheme="width"):
    """Per non-empty bin: n, mean score, observed rate, and `small` (fewer than MIN_BIN predictions)."""
    score, target = np.asarray(score, float), np.asarray(target, float)
    b = bin_ids(score, n_bins, scheme)
    rows = []
    for k in np.unique(b):
        m = b == k
        rows.append({"bin": int(k), "n": int(m.sum()), "mean_score": float(score[m].mean()),
                     "observed": float(target[m].mean()), "small": bool(m.sum() < MIN_BIN)})
    return rows


def classwise_ece(probs, y, n_bins=N_BINS, scheme="width"):
    """Mean over classes c of ECE(P(c), y == c). `probs` is (n, C); binary callers pass [1-p, p]."""
    probs, y = np.asarray(probs, float), np.asarray(y, int)
    return float(np.mean([ece(probs[:, c], y == c, n_bins, scheme) for c in range(probs.shape[1])]))


# ---------------------------------------------------------------- Brier

def brier(p, y):
    p, y = np.asarray(p, float), np.asarray(y, float)
    return float(np.mean((p - y) ** 2))


def brier_multiclass(probs, y):
    """Mean over tests of sum_c (P(c) - [y == c])^2 (the doc's six-way form; 2x the binary Brier for C = 2)."""
    probs, y = np.asarray(probs, float), np.asarray(y, int)
    onehot = np.eye(probs.shape[1])[y]
    return float(np.mean(np.sum((probs - onehot) ** 2, axis=1)))


def brier_skill_score(p, y, reference_rate=None):
    """1 - Brier / Brier(constant forecast). The reference forecast is the evaluated set's own flaky rate
    unless `reference_rate` is given. None when the reference Brier is 0 (one class only)."""
    p, y = np.asarray(p, float), np.asarray(y, float)
    r = y.mean() if reference_rate is None else reference_rate
    ref = float(np.mean((r - y) ** 2))
    return None if ref == 0 else 1.0 - brier(p, y) / ref


def brier_decomposition(p, y, n_bins=N_BINS, scheme="width"):
    """Murphy's decomposition over bins: Brier = reliability - resolution + uncertainty + within-bin term.

    reliability = sum_b n_b/N (mean p_b - o_b)^2, resolution = sum_b n_b/N (o_b - o)^2, uncertainty =
    o(1 - o). Exact when every bin holds one forecast value; otherwise `within_bin` (Brier minus the
    three terms) is the forecast variance inside bins, reported so the terms are not over-read.
    """
    p, y = np.asarray(p, float), np.asarray(y, float)
    b = bin_ids(p, n_bins, scheme)
    o = y.mean()
    rel = res = 0.0
    for k in np.unique(b):
        m = b == k
        w = m.mean()
        rel += w * (p[m].mean() - y[m].mean()) ** 2
        res += w * (y[m].mean() - o) ** 2
    unc = o * (1 - o)
    total = brier(p, y)
    return {"reliability": float(rel), "resolution": float(res), "uncertainty": float(unc),
            "within_bin": float(total - (rel - res + unc))}


# ---------------------------------------------------------------- discrimination

def macro_f1(y, pred, labels, folds=None):
    """Macro-F1 over `labels`, pooled over all tests and, with `folds`, the mean of per-fold values
    (FlakyLens's averaging). The project design asks to state which one is reported; both are returned."""
    y, pred = np.asarray(y), np.asarray(pred)
    out = {"pooled": float(f1_score(y, pred, labels=labels, average="macro", zero_division=0))}
    if folds is not None:
        folds = np.asarray(folds)
        out["per_fold"] = {f.item(): float(f1_score(y[folds == f], pred[folds == f], labels=labels,
                                                    average="macro", zero_division=0))
                           for f in np.unique(folds)}
        out["per_fold_mean"] = float(np.mean(list(out["per_fold"].values())))
    return out


def nll(p, y, eps=EPS):
    p, y = np.clip(np.asarray(p, float), eps, 1 - eps), np.asarray(y, float)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


# ---------------------------------------------------------------- selective prediction (decision analysis)

def risk_coverage(confidence, correct):
    """Risk (error rate) of the k most confident predictions, k = 1..N. Ties broken by input order."""
    order = np.argsort(-np.asarray(confidence, float), kind="mergesort")
    errors = 1.0 - np.asarray(correct, float)[order]
    return np.cumsum(errors) / np.arange(1, len(errors) + 1)


def aurc(confidence, correct):
    """Area under the risk-coverage curve: the mean risk over coverages 1/N..1. Lower is better."""
    return float(np.mean(risk_coverage(confidence, correct)))


def coverage_at_risk(confidence, correct, max_risk):
    """Largest fraction of tests that can be auto-labelled, most confident first, with risk <= max_risk."""
    risk = risk_coverage(confidence, correct)
    ok = np.nonzero(risk <= max_risk + 1e-12)[0]
    return float((ok[-1] + 1) / len(risk)) if len(ok) else 0.0


# ---------------------------------------------------------------- binary report

def binary_metrics(p_flaky, y, threshold=0.5, n_bins=N_BINS, eps=EPS, reference_rate=None):
    """Every binary metric of the doc's table for P(flaky) `p_flaky` and labels `y` (1 = flaky).
    Metrics that need both classes are None when one is missing."""
    p, y = np.clip(np.asarray(p_flaky, float), 0.0, 1.0), np.asarray(y, int)
    pred = (p >= threshold).astype(int)
    conf = np.where(pred == 1, p, 1 - p)
    correct = (pred == y).astype(float)
    flaky = y == 1
    both = 0 < flaky.sum() < len(y)
    out = {
        "n": int(len(y)), "n_flaky": int(flaky.sum()), "n_pred_flaky": int(pred.sum()),
        "flaky_rate": float(y.mean()),
        "mcc": float(matthews_corrcoef(y, pred)) if both else None,
        "f1_flaky": float(f1_score(y, pred, pos_label=1, zero_division=0)) if flaky.any() else None,
        "macro_f1": float(f1_score(y, pred, labels=[0, 1], average="macro", zero_division=0)),
        "auprc": float(average_precision_score(y, p)) if both else None,
        "accuracy": float(correct.mean()),
        "brier": brier(p, y),
        "brier_skill": brier_skill_score(p, y, reference_rate),
        "nll": nll(p, y, eps),
        "mean_p_on_flaky": float(p[flaky].mean()) if flaky.any() else None,
        "mean_p_on_nonflaky": float(p[~flaky].mean()) if (~flaky).any() else None,
        "signed_gap_top_label": float(conf.mean() - correct.mean()),
        "signed_gap_flaky_class": float(p.mean() - y.mean()),   # mean predicted flaky rate - observed rate
        "aurc": aurc(conf, correct),
        **{f"coverage_at_{int(100 * e)}pct_error": coverage_at_risk(conf, correct, e) for e in ERROR_LEVELS},
    }
    for scheme in ("width", "mass"):
        sfx = "" if scheme == "width" else "_mass"
        out["ece_top_label" + sfx] = ece(conf, correct, n_bins, scheme)
        out["ece_flaky_class" + sfx] = ece(p, y, n_bins, scheme)
        out["ece_classwise" + sfx] = classwise_ece(np.stack([1 - p, p], 1), y, n_bins, scheme)
    dec = brier_decomposition(p, y, n_bins)
    out.update({f"brier_{k}": v for k, v in dec.items()})
    out["small_bins_flaky_class"] = sum(r["small"] for r in reliability_table(p, y, n_bins))
    return out


def report(p_flaky, y, category=None, nonflaky="non-flaky", **kw):
    """Binary metrics overall, on flaky tests only, and per flaky category.

    * flaky_only: the flaky tests alone. Discrimination is undefined there (None); calibration terms
      say how much probability the model puts on the tests that are flaky.
    * per_category[c]: the tests of category c plus every non-flaky test, so each category is scored
      against the same negatives and discrimination stays defined.
    """
    p, y = np.asarray(p_flaky, float), np.asarray(y, int)
    out = {"overall": binary_metrics(p, y, **kw), "flaky_only": binary_metrics(p[y == 1], y[y == 1], **kw)}
    if category is not None:
        category = np.asarray(category, dtype=object)
        out["per_category"] = {
            c: binary_metrics(p[(category == c) | (y == 0)], y[(category == c) | (y == 0)], **kw)
            for c in sorted(set(category[y == 1]))}
    return out


def per_category_auprc(probs, y, labels, nonflaky="non-flaky"):
    """Per flaky category c: AUPRC of P(c) with c's flaky tests as positives against all other tests (other
    categories' flaky tests included), the base rate beside it, and the mean over categories (project
    decision, 2026-10-15). A category with no test in `y` gets None and is left out of the mean."""
    probs, y = np.asarray(probs, float), np.asarray(y, dtype=object)
    out = {}
    for i, c in enumerate(labels):
        if c == nonflaky:
            continue
        pos = (y == c).astype(int)
        out[c] = {"auprc": float(average_precision_score(pos, probs[:, i])) if 0 < pos.sum() < len(pos) else None,
                  "base_rate": float(pos.mean()), "n_positive": int(pos.sum())}
    vals = [v["auprc"] for v in out.values() if v["auprc"] is not None]
    return {"per_category": out, "mean": float(np.mean(vals)) if vals else None}


def flaky_only_macro_f1(probs, y, labels, nonflaky="non-flaky", folds=None):
    """Macro-F1 over the flaky categories on flaky tests only, predicting the argmax over the flaky
    categories' probabilities (the non-flaky column is ignored), pooled and, with `folds`, per fold."""
    probs, y = np.asarray(probs, float), np.asarray(y, dtype=object)
    cats = [c for c in labels if c != nonflaky]
    cols = [labels.index(c) for c in cats]
    keep = y != nonflaky
    yi = np.array([cats.index(v) for v in y[keep]])
    pred = probs[keep][:, cols].argmax(1)
    return macro_f1(yi, pred, list(range(len(cats))), None if folds is None else np.asarray(folds)[keep])


def category_prior_baselines(y, train_y, labels, nonflaky="non-flaky", folds=None, n_draws=1000, seed=20261015):
    """Floors for flaky-only macro-F1 on the flaky tests of `y`, from training labels: always the most common
    flaky category in training, and categories drawn at the training shares (mean and SD over draws). With
    `folds`, `train_y` maps each fold to its training labels and each test uses its own fold's training set;
    macro-F1 is then pooled over the folds."""
    y = np.asarray(y, dtype=object)
    keep = y != nonflaky
    fold = np.zeros(len(y), int) if folds is None else np.asarray(folds)
    train = {0: train_y} if folds is None else train_y
    cats = [c for c in labels if c != nonflaky]
    yi, fi = np.array([cats.index(v) for v in y[keep]]), fold[keep]
    counts = {f: np.array([(np.asarray(t, dtype=object) == c).sum() for c in cats], float) for f, t in train.items()}
    k = list(range(len(cats)))
    majority = macro_f1(yi, np.array([counts[f].argmax() for f in fi]), k)["pooled"]
    rng = np.random.default_rng(seed)
    draws = []
    for _ in range(n_draws):
        pred = np.empty(len(yi), int)
        for f in np.unique(fi):
            pred[fi == f] = rng.choice(len(cats), (fi == f).sum(), p=counts[f] / counts[f].sum())
        draws.append(macro_f1(yi, pred, k)["pooled"])
    per_fold = {f.item() if hasattr(f, "item") else f: {
        "majority_category": cats[int(n.argmax())], "train_shares": {c: float(v / n.sum()) for c, v in zip(cats, n)}}
        for f, n in counts.items()}
    out = {"majority": majority, "prior_shares": float(np.mean(draws)), "prior_shares_sd": float(np.std(draws, ddof=1))}
    return {**out, **per_fold[0]} if folds is None else {**out, "per_fold": per_fold}


def multiclass_metrics(probs, y, labels, folds=None, n_bins=N_BINS, nonflaky="non-flaky"):
    """Six-way categorization: macro-F1 pooled and per fold, per-category F1, multi-class Brier,
    top-label and class-wise ECE; with a `nonflaky` label in `labels`, also per-category AUPRC and
    flaky-only macro-F1. `probs` is (n, len(labels)) in `labels` order; `y` holds labels."""
    probs = np.asarray(probs, float)
    idx = {l: i for i, l in enumerate(labels)}
    yi = np.array([idx[v] for v in y])
    pred = probs.argmax(1)
    conf, correct = probs.max(1), (pred == yi).astype(float)
    per_cat = f1_score(yi, pred, labels=range(len(labels)), average=None, zero_division=0)
    out = {"macro_f1": macro_f1(yi, pred, list(range(len(labels))), folds),
           "per_category_f1": {l: float(per_cat[i]) for i, l in enumerate(labels)},
           "brier_multiclass": brier_multiclass(probs, yi),
           "accuracy": float(correct.mean()),
           "signed_gap_top_label": float(conf.mean() - correct.mean())}
    for scheme in ("width", "mass"):
        sfx = "" if scheme == "width" else "_mass"
        out["ece_top_label" + sfx] = ece(conf, correct, n_bins, scheme)
        out["ece_classwise" + sfx] = classwise_ece(probs, yi, n_bins, scheme)
    if nonflaky in labels:
        out["per_category_auprc"] = per_category_auprc(probs, y, list(labels), nonflaky)
        if any(v != nonflaky for v in y):
            out["flaky_only_macro_f1"] = flaky_only_macro_f1(probs, y, list(labels), nonflaky, folds)
    return out


# ---------------------------------------------------------------- bins behind an ECE (A31 (d); at the end so the
# line numbers A17 cites above stay put)

def bin_counts(score, n_bins=N_BINS, scheme="width"):
    """The bins an ECE is computed over: number of non-empty bins, the minimum and median n per non-empty bin, and
    how many hold fewer than MIN_BIN predictions. `score` is (n,), or (n, C) for class-wise ECE, whose bins are every
    class's bins together."""
    score = np.asarray(score, float)
    cols = score.T if score.ndim == 2 else score[None]
    return count_summary(np.concatenate([np.bincount(bin_ids(c, n_bins, scheme), minlength=n_bins) for c in cols]))


def count_summary(n):
    """`bin_counts`'s summary of predictions per bin; empty bins are left out."""
    n = np.asarray(n, int)
    n = n[n > 0]
    if not len(n):
        return {"bins": 0, "min_n": None, "median_n": None, "small_bins": 0}
    return {"bins": int(len(n)), "min_n": int(n.min()), "median_n": float(np.median(n)),
            "small_bins": int((n < MIN_BIN).sum())}
