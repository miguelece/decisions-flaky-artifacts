"""Shared by the follow-up analyses (L6, L8; the project decisions of 2026-11-24): the decision rule on A13's cells.

The decision rule is the one the report's verdict cells use (the working notes): A13's two-level
interval (projects, seeds and, where it exists, Jev's repeat run, every calibrator refitted) at A15's 10,000
resamples, read as ten replicates of 1,000 whose first is A13's published draws; the verdict is A13's new rule (the
interval excludes zero and, for fine-tuned models, all three seeds' own intervals agree); a verdict is "not stable"
on A15's test (replicates differ, 10,000 differs from 1,000, or a bound within 2 Monte Carlo SEs of zero). Nothing
here is new machinery: `final_rows` runs A13's `resample_all` and A15's `block_rows` and `stability` on given cells.

Detection cells: `detection_models` builds A8's models for a dataset (raw scores; seeds for fine-tuned runs, one run
for hosted models, a fixed column for the baselines), and `detection_stat` A7's statistics, optionally on a 0/1 mask
of the panel (an arm without some tests keeps the same project draws, as A25's arms do).
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

RESAMPLES = 10_000
WORKERS = 4                     # A13 uses 8; 4 leaves room for other work on the machine


def _module(name):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


A15 = _module("borderline")
A13 = A15.two_level                 # the instance A15 uses, so its draws and caches are the same


def p_two_sided(d):
    """A3's two-sided bootstrap p-value of a resampled difference (`top_pairs.p_two_sided`, copied: importing A3
    loads every panel)."""
    d = np.asarray(d, float)
    d = d[~np.isnan(d)]
    if not len(d):
        return None
    return float(min(1.0, 2 * min(np.sum(d <= 0) + 1, np.sum(d >= 0) + 1) / (len(d) + 1)))


def holm(ps):
    """Holm-adjusted p-values in input order (None stays None); `top_pairs.holm`, copied for the same reason."""
    idx = [i for i, p in enumerate(ps) if p is not None]
    order = sorted(idx, key=lambda i: ps[i])
    m, out, run = len(order), [None] * len(ps), 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (m - rank) * ps[i]))
        out[i] = run
    return out


def equivalence(ci90, ci95, sesoi):
    """A23's decision (`equivalence.verdict`): equivalent when the 90% interval lies inside (-SESOI, +SESOI),
    different when not and the 95% interval excludes zero, inconclusive otherwise."""
    if -sesoi < ci90[0] and ci90[1] < sesoi:
        return "equivalent"
    if ci95[0] > 0 or ci95[1] < 0:
        return "different"
    return "inconclusive"


def final_rows(cells, groups, n_main, workers=WORKERS, n_resamples=RESAMPLES):
    """A15's rows for `cells` (A13's summary at `n_resamples`, Monte Carlo SEs, the ten replicates), each with
    `final`: the new rule's verdict at 10,000 resamples and A15's stability for it; and, from the same two-level
    draws, `p` (A3's two-sided bootstrap p, for Holm) and `ci90` (for A23's equivalence test)."""
    idx, ws = A13.project_draws(groups)
    sink = A15.Collector()
    A13.resample_all(cells, lambda r: (idx[r], {"main": ws[r]}), n_main, workers, n_resamples, sink)
    rows = A15.block_rows(*sink.blocks[0], n_resamples)
    new = sink.blocks[0][1][2]
    keep = [j for j, c in enumerate(cells) if c.verdict]
    for row, j in zip(rows, keep):
        st = A15.stability(row)["new"]
        row["final"] = {"verdict": row["new_verdict"], "stable": st["stable"], "reasons": st["reasons"]}
        d = new[:, j][~np.isnan(new[:, j])]
        row["p"] = p_two_sided(d)
        row["ci90"] = [float(x) for x in np.quantile(d, [0.05, 0.95])]
    return rows


def detection_models(F6, E13, ids, specs, dataset):
    """{name: A13 Model} and the baseline names, from F6-style specs [(family, name, source)] on the panel `ids`."""
    models, bases = {}, []
    for _, name, src in specs:
        if src[0] == "run":
            maps, kind = [F6.run_scores(src[1], src[2], s) for s in src[3]], "seeds"
        elif src[0] == "hosted":
            maps, kind = [F6.hosted_scores(src[1], src[2], E13)], "runs"      # one run: no run-to-run term
        else:
            maps, kind = [F6.csv_scores(src[1])], "fixed"
            bases.append(name)
        missing = [t for t in ids if any(t not in m for m in maps)]
        if missing:
            raise SystemExit(f"{dataset} {name}: {len(missing)} tests without a score")
        units = [A13.Unit(np.array([m[t] for t in ids], float)) for m in maps]
        models[name] = A13.Model(units, kind, f"{dataset}:{name}:detection")
    return models, bases


def detection_stat(F6, A22, A7, y, fold, models, s, mask=None, cache=None):
    """A13 stat for A7's statistic `s` (A8.STATS), on the panel weighted by `mask` (None: every test). One cache per
    mask, shared by its statistics, so a resample's values are computed once per score column."""
    folds = sorted(np.unique(fold).tolist())
    m = np.ones(len(y)) if mask is None else np.asarray(mask, float)
    cache = {} if cache is None else cache
    if "fns" not in cache:
        cache["fns"] = {id(u.P): A7.stats_fn(u.P, y, fold, folds, F6, A22) for mod in models.values() for u in mod.units}

    def f(P, idx, w):
        key = (id(P), w.tobytes())
        if cache.get("key") != key:
            cache.update(key=key, value=cache["fns"][id(P)](w * m))
        return cache["value"][s]
    return f
