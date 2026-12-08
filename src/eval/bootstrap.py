"""Project-cluster bootstrap and paired model comparisons.

Tests within a project are correlated, so resamples draw projects with replacement and keep all of a
drawn project's tests. A paired comparison scores both models on the same resampled tests and
bootstraps the difference; it counts only if the 95% interval excludes zero.

`statistic` is any function of an index array into the evaluated tests, so non-decomposable metrics
(AUPRC, ECE, Brier skill) are recomputed on every resample. A resample on which the statistic is
undefined (returns None or NaN, e.g. AUPRC with no flaky test drawn) is dropped and counted.
"""
import numpy as np

N_RESAMPLES = 1000
SEED = 20261013


def project_resamples(groups, n_resamples=N_RESAMPLES, seed=SEED):
    """Yield index arrays, each the tests of len(unique groups) projects drawn with replacement."""
    groups = np.asarray(groups)
    _, inv = np.unique(groups, return_inverse=True)
    members = [np.nonzero(inv == g)[0] for g in range(inv.max() + 1)]
    rng = np.random.default_rng(seed)
    for _ in range(n_resamples):
        yield np.concatenate([members[g] for g in rng.integers(0, len(members), len(members))])


def _value(x):
    return np.nan if x is None else float(x)


def _summary(point, values, alpha):
    values = np.asarray(values, float)
    kept = values[~np.isnan(values)]
    lo, hi = (np.quantile(kept, [alpha / 2, 1 - alpha / 2]) if len(kept) else (np.nan, np.nan))
    return {"point": point, "lo": float(lo), "hi": float(hi), "n_resamples": int(len(values)),
            "dropped": int(len(values) - len(kept))}


def cluster_bootstrap(statistic, groups, n_resamples=N_RESAMPLES, seed=SEED, alpha=0.05):
    """Point estimate on all tests and a percentile interval over project resamples."""
    groups = np.asarray(groups)
    point = _value(statistic(np.arange(len(groups))))
    values = [_value(statistic(idx)) for idx in project_resamples(groups, n_resamples, seed)]
    return _summary(point, values, alpha)


def paired_bootstrap(statistic_a, statistic_b, groups, n_resamples=N_RESAMPLES, seed=SEED, alpha=0.05):
    """Difference statistic_a - statistic_b on identical project resamples."""
    groups = np.asarray(groups)
    every = np.arange(len(groups))
    point = _value(statistic_a(every)) - _value(statistic_b(every))
    values = [_value(statistic_a(idx)) - _value(statistic_b(idx))
              for idx in project_resamples(groups, n_resamples, seed)]
    out = _summary(point, values, alpha)
    out["excludes_zero"] = bool(out["lo"] > 0 or out["hi"] < 0)
    return out
