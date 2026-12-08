"""Two-level intervals: intervals that also resample seeds and Jev's repeat run, with every calibrator refitted inside
each resample (project decisions of 2026-11-01 and 2026-11-03).

The published intervals resample projects only: the seeds and Jev's one run are held fixed, and each fold keeps its
full-validation calibration fit. Each of the 1,000 resamples here uses the same project draw as the published
interval (`src/eval/bootstrap.py::project_resamples`, seed 20261013, on the same tests), and adds:
* seeds: a fine-tuned model's seeds 42-44 drawn with replacement, the statistic being the mean over the three drawn.
  Every model with as many seeds shares the draw, so two arms of one model stay paired by seed (the context
  experiment, the category transfer);
* Jev's repeat run: where the repeat run covered an arm (ReproFlake four-way, IDoFT binary; every arm), one of its two
  runs is drawn, independently per arm and dataset and shared by every table that uses that arm. Jev on FlakeBench has
  one run, so its rows carry no run-to-run term and are flagged (project decision, 2026-11-03);
* calibration refits: every BCTS (`fix_absent=True`) and Platt fit is refitted per fold on that fold's validation
  tests, each counted as often as the resample draws its project (`context_score.py::platt_probs`'s rule; the validation
  tests are tests of the other folds, so the same draw weights them). Transfer's BCTS fits on the source dataset's
  validation tests, weighted by a draw of the source's projects. A resample whose weighted validation set leaves
  Platt one class, or a fold no validation test, is dropped and counted.
Raw scores, length-only and the floors have no calibration fit; they change only through the draws.

Points stay the published ones: seed means over 42-44, Jev's run 1, full-validation fits (project decision,
2026-11-03). The script recomputes every point and every published (project-only) interval from the same draws and
stops if one differs from the published file.

Verdicts, "ahead" / "behind" / "level":
* old: the published rule, all three seeds' own intervals for fine-tuned models, the single interval otherwise;
* new: the two-level interval of the seed mean, or of the drawn run, excludes zero, and for fine-tuned models all
  three seeds' own intervals agree as well. The first choice was the interval alone with k/3 descriptive; shown that
  23 of its 34 changes loosened a verdict on a seed term that three seeds understate (drawing three values with
  replacement gives (n-1)/n of their variance), the project chose the interval and 3/3 (2026-11-03).

Scope (project decision, 2026-11-03): the margins over the floor and the sensitivity columns
(`writeup_statistics.py`; its ranks order the unchanged points, so they cannot move), the per-category macro-F1 cells
(intervals, no verdict of their own), the usefulness budget differences as `budget_seeds.py` states them (detection is
raw, so only seeds are added), the context experiment's paired differences on the full sets (`context_score.py`; its
sensitivity subsets are not rerun) and the category transfer comparisons (`category_transfer_score.py`). The paired
tests among the top models (`top_pairs.py`) and the equivalence tests (`equivalence.py`) are not rerun.

    python scripts/two_level.py categories          # -> results/two_level/categories.json (margins, sensitivities,
                                                    #    per-category macro-F1)
    python scripts/two_level.py budget_seeds        # -> budget_seeds.json
    python scripts/two_level.py context             # -> context.json
    python scripts/two_level.py category_transfer   # -> category_transfer.json
    python scripts/two_level.py report              # -> two_level.md and two_level.json from the parts present
"""
import argparse
import importlib.util
import json
import multiprocessing as mp
import os
import sys
import time
import zlib
from pathlib import Path

# One BLAS thread per process: the calibration fits are small, and a threaded BLAS inside each of the worker
# processes made every L-BFGS step about ten times slower (measured on this machine, 2026-11-03).
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.calibration.posthoc import BiasCorrectedTS, PlattScaling
from src.eval.bootstrap import N_RESAMPLES, SEED as BOOT_SEED, project_resamples

OUT = ROOT / "results" / "two_level"
DRAW_SEED = 20261103                 # seed and run draws; the project draws keep the published seed
WORKERS = 8
CHECK_TOL = 1e-9                     # recomputed points and project-only intervals against the published files
REFIT_TOL = 1e-5                     # a full-validation refit against the published fit (`context_score.py::REFIT_TOL`)
PARTS = ("categories", "budget_seeds", "context", "category_transfer")


def _module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- draws

_SEED_DRAWS, _RUN_DRAWS = {}, {}


def seed_pick(n, r):
    """Resample r's draw of n seeds with replacement (indices); one draw per seed count, shared by every model. Past
    N_RESAMPLES, resample r draws from its own generator, so a longer run keeps these 1,000 as its first
    (for `borderline.py`)."""
    if r >= N_RESAMPLES:
        return np.random.default_rng([DRAW_SEED, n, r]).integers(0, n, n)
    if n not in _SEED_DRAWS:
        _SEED_DRAWS[n] = np.random.default_rng([DRAW_SEED, n]).integers(0, n, (N_RESAMPLES, n))
    return _SEED_DRAWS[n][r]


def run_pick(key, r):
    """Resample r's draw of one of two runs for the arm `key` (stable across scripts and tables; past N_RESAMPLES,
    from resample r's own generator, as `seed_pick`)."""
    if r >= N_RESAMPLES:
        return int(np.random.default_rng([DRAW_SEED, zlib.crc32(key.encode()), r]).integers(0, 2))
    if key not in _RUN_DRAWS:
        _RUN_DRAWS[key] = np.random.default_rng([DRAW_SEED, zlib.crc32(key.encode())]).integers(0, 2, N_RESAMPLES)
    return int(_RUN_DRAWS[key][r])


# ---------------------------------------------------------------- units, models, cells

class Unit:
    """One seed's or one run's published test probabilities for one method, in a panel's row order, and for a
    calibrated method what a refit needs: per fold (validation rows in the panel `val_panel`, their logits and
    labels, the fold's test rows and logits). `binary` units hold P(flaky) vectors."""

    def __init__(self, P, kind=None, folds=(), val_panel="main", binary=False):
        self.P, self.kind, self.folds, self.val_panel, self.binary = np.asarray(P, float), kind, list(folds), val_panel, binary

    def refit(self, weights):
        """Test probabilities with each fold refitted on its validation rows counted `weights[val_panel]` times
        (None: every row once, the published fit); None when a fold cannot be fitted."""
        if self.kind is None:
            return self.P
        w = None if weights is None else weights[self.val_panel]
        out = np.full(self.P.shape, np.nan)
        for vr, zv, yv, tr, zt in self.folds:
            rep = np.arange(len(vr)) if w is None else np.repeat(np.arange(len(vr)), w[vr].astype(int))
            if not len(rep) or (self.kind == "platt" and len(np.unique(yv[rep])) < 2):
                return None
            cal = PlattScaling() if self.kind == "platt" else BiasCorrectedTS(fix_absent=True)
            cal._fit(zv[rep], yv[rep])
            p = cal._apply(zt)
            out[tr] = p[:, 1] if self.binary else p
        return out


def fold_parts(logits, test_pos, val_pos, label, transform=None):
    """[(validation rows, z, y, test rows, z)] per fold of a {"val"|"test": {fold: {id: logits}}} map, ids sorted as
    the published fits sort them; `label(id)` is the fit label (ids with None are left out, as the category transfer
    leaves out unmapped tests), `transform` maps a logit matrix (the transfer's mapped classes)."""
    tf = transform or (lambda z: z)
    parts = []
    for k in sorted(logits["test"]):
        vt = [t for t in sorted(logits["val"][k]) if label(t) is not None]
        tt = sorted(t for t in logits["test"][k] if t in test_pos)
        parts.append((np.array([val_pos[t] for t in vt]), tf(np.stack([logits["val"][k][t] for t in vt])),
                      np.array([label(t) for t in vt]), np.array([test_pos[t] for t in tt]),
                      tf(np.stack([logits["test"][k][t] for t in tt]))))
    return parts


def check_refit(unit, what):
    """The refit with every validation row once must give the published calibrated probabilities."""
    if unit.kind is None:
        return 0.0
    P = unit.refit(None)
    d = float(np.nanmax(np.abs(P - unit.P)))
    if d > REFIT_TOL:
        raise SystemExit(f"{what}: full-validation refit differs from the published fit by {d:.1e}")
    return d


class Model:
    """A model's units for one method: `seeds` (drawn with replacement; the point is their mean), `runs` (Jev: one
    of two drawn; the point is run 1, the first unit) or `fixed` (one unit). `key` names the arm for run draws."""

    def __init__(self, units, kind, key=None):
        self.units, self.kind, self.key = list(units), kind, key
        if kind == "runs" and len(self.units) > 2:
            raise ValueError("at most two runs")

    def drawn(self, r):
        if self.kind == "seeds":
            return seed_pick(len(self.units), r)
        if self.kind == "runs" and len(self.units) == 2:
            return [run_pick(self.key, r)]
        return [0]

    def point_units(self):
        return list(range(len(self.units))) if self.kind == "seeds" else [0]

    @property
    def run_term(self):
        """Whether the new interval includes a run-to-run term (a hosted model with Jev's repeat run)."""
        return self.kind == "runs" and len(self.units) == 2


class Cell:
    """One reported quantity: `a`'s statistic, minus `b`'s (another Model, paired seed by seed when both have the
    same seeds) or minus `ref(idx, w)` (a fixed reference such as a floor). `verdict` cells get old and new verdicts."""

    def __init__(self, key, stat, a, b=None, ref=None, verdict=True, meta=None):
        self.key, self.stat, self.a, self.b, self.ref, self.verdict = tuple(key), stat, a, b, ref, verdict
        self.meta = meta or {}
        self.paired = b is not None and a.kind == b.kind == "seeds" and len(a.units) == len(b.units)


def _num(x):
    return np.nan if x is None else float(x)


class Evaluator:
    """Every cell's new value, old (seed mean, fixed fits) value and old per-unit values on one resample."""

    def __init__(self, cells):
        self.cells = cells

    def run(self, r, idx, weights):
        w = weights["main"]
        stat_cache, fit_cache = {}, {}

        def probs(model, u, refit):
            if not refit:
                return model.units[u].P
            key = (id(model), u)
            if key not in fit_cache:
                fit_cache[key] = model.units[u].refit(weights)
            return fit_cache[key]

        def value(model, u, refit, stat):
            key = (id(model), u, refit, id(stat))
            if key not in stat_cache:
                P = probs(model, u, refit)
                stat_cache[key] = np.nan if P is None else _num(stat(P, idx, w))
            return stat_cache[key]

        def mean(model, units, refit, stat):
            return float(np.mean([value(model, u, refit, stat) for u in units]))

        n_units = max(len(c.a.point_units()) for c in self.cells)
        new, old, per = np.full(len(self.cells), np.nan), np.full(len(self.cells), np.nan), \
            np.full((len(self.cells), n_units), np.nan)
        refs = {}
        for j, c in enumerate(self.cells):
            if c.ref is not None and id(c.ref) not in refs:
                refs[id(c.ref)] = _num(c.ref(idx, w))
            rv = refs.get(id(c.ref), 0.0)
            pu = c.a.point_units()
            if r is None:
                drawn_a = pu
                drawn_b = None if c.b is None else c.b.point_units()
            else:
                drawn_a = c.a.drawn(r)
                drawn_b = None if c.b is None else (drawn_a if c.paired else c.b.drawn(r))
            refit = r is not None
            new[j] = mean(c.a, drawn_a, refit, c.stat) - (rv if c.b is None else mean(c.b, drawn_b, refit, c.stat))
            b_old = None if c.b is None else mean(c.b, c.b.point_units(), False, c.stat)
            old[j] = mean(c.a, pu, False, c.stat) - (rv if c.b is None else b_old)
            for i, u in enumerate(pu):
                bu = rv if c.b is None else (value(c.b, u, False, c.stat) if c.paired else b_old)
                per[j, i] = value(c.a, u, False, c.stat) - bu
        return new, old, per


# ---------------------------------------------------------------- the resampling loop (forked workers)

_JOB = {}


def _chunk(rs):
    ev, draws = _JOB["evaluator"], _JOB["draws"]
    out = []
    for r in rs:
        idx, weights = draws(r)
        out.append(ev.run(r, idx, weights))
    return out


def resample_all(cells, draws, n_main, workers=WORKERS, n_resamples=N_RESAMPLES, sink=None):
    """(point, old point per unit, new (R, C), old (R, C), old per unit (R, C, U)). `draws(r)` gives resample r's
    index array into the main panel and its {panel: weights}. `sink(cells, result)`, when given, also receives the
    result (`borderline.py` reads the resample values)."""
    ev = Evaluator(cells)
    every = np.arange(n_main)
    point, _, per_point = ev.run(None, every, {"main": np.ones(n_main)})
    _JOB.update(evaluator=ev, draws=draws)
    chunks = [list(range(i, min(i + 25, n_resamples))) for i in range(0, n_resamples, 25)]
    t0 = time.time()
    if workers > 1:
        with mp.get_context("fork").Pool(workers) as pool:
            res = [x for part in pool.map(_chunk, chunks) for x in part]
    else:
        res = [x for ch in chunks for x in _chunk(ch)]
    print(f"  {len(cells)} cells, {n_resamples} resamples, {time.time() - t0:.0f} s", flush=True)
    new, old, per = (np.stack([x[i] for x in res]) for i in range(3))
    if sink is not None:
        sink(cells, (point, per_point, new, old, per))
    return point, per_point, new, old, per


class _ByResample:
    def __init__(self, f):
        self.f = f

    def __getitem__(self, r):
        return self.f(r)


def project_draws(groups, n=None):
    """The published project draws as (index arrays, weight vectors), indexed by resample. Past N_RESAMPLES, resample
    r draws its projects from its own generator ([bootstrap seed, r]), so a longer run keeps the published 1,000 as
    its first (for `borderline.py`)."""
    groups = np.asarray(groups)
    first = list(project_resamples(groups))
    n = len(groups) if n is None else n
    _, inv = np.unique(groups, return_inverse=True)
    members = [np.nonzero(inv == g)[0] for g in range(inv.max() + 1)]

    def idx(r):
        if r < len(first):
            return first[r]
        pick = np.random.default_rng([BOOT_SEED, r]).integers(0, len(members), len(members))
        return np.concatenate([members[g] for g in pick])
    return _ByResample(idx), _ByResample(lambda r: np.bincount(idx(r), minlength=n).astype(float))


# ---------------------------------------------------------------- summaries and verdicts

def interval(point, values):
    v = np.asarray(values, float)
    kept = v[~np.isnan(v)]
    lo, hi = np.quantile(kept, [0.025, 0.975]) if len(kept) else (np.nan, np.nan)
    return {"point": None if point is None or np.isnan(point) else float(point), "lo": float(lo), "hi": float(hi),
            "dropped": int(len(v) - len(kept))}


def three(s):
    return "ahead" if s["lo"] > 0 else "behind" if s["hi"] < 0 else "level"


def old_verdict(cell, per_seed):
    """The published rule: all seeds' own intervals for fine-tuned models, the single interval otherwise."""
    if cell.a.kind == "seeds" and len(per_seed) > 1:
        above, below = sum(s["lo"] > 0 for s in per_seed), sum(s["hi"] < 0 for s in per_seed)
        return "ahead" if above == len(per_seed) else "behind" if below == len(per_seed) else "level"
    return three(per_seed[0])


def new_verdict(cell, interval_, per_seed):
    """The two-level interval decides, and for fine-tuned models all seeds' own intervals must agree with it."""
    v = three(interval_)
    if cell.a.kind == "seeds" and len(per_seed) > 1 and v != "level" and old_verdict(cell, per_seed) != v:
        return "level"
    return v


def summarize(cells, point, per_point, new, old, per):
    rows = []
    for j, c in enumerate(cells):
        pu = c.a.point_units()
        row = {"key": list(c.key), **c.meta, "point": float(point[j]), "old": interval(point[j], old[:, j]),
               "new": interval(point[j], new[:, j]), "units": len(c.a.units), "kind": c.a.kind,
               "run_term": c.a.run_term or (c.b is not None and c.b.run_term),
               "no_run_term": (c.a.kind == "runs" and not c.a.run_term) or
                              (c.b is not None and c.b.kind == "runs" and not c.b.run_term)}
        o, n = row["old"], row["new"]
        if o["hi"] > o["lo"]:
            row["width_ratio"] = (n["hi"] - n["lo"]) / (o["hi"] - o["lo"])
        if c.verdict:
            per_seed = [interval(per_point[j, i], per[:, j, i]) for i in range(len(pu))]
            row["per_unit"] = per_seed
            row["k_above"] = sum(s["lo"] > 0 for s in per_seed)
            row["k_below"] = sum(s["hi"] < 0 for s in per_seed)
            row["old_verdict"] = old_verdict(c, per_seed)
            row["new_verdict"] = new_verdict(c, n, per_seed)
            row["changed"] = row["old_verdict"] != row["new_verdict"]
        rows.append(row)
    return rows


def close(a, b, tol=CHECK_TOL):
    return a is None and b is None or (a is not None and b is not None and abs(float(a) - float(b)) <= tol)


def enforce(mismatches, what):
    if mismatches:
        raise SystemExit(f"{what}: {len(mismatches)} recomputed values differ from the published file, "
                         f"e.g. {mismatches[:3]}")


def same_interval(mine, pub, label, bad, tol=CHECK_TOL):
    for k in ("point", "lo", "hi"):
        if not close(mine[k], pub[k], tol):
            bad.append((label, k, mine[k], pub[k]))


def write(part, result, out=OUT):
    """`out` None writes nothing (`borderline.py` runs the parts for their resample values)."""
    if out is None:
        return
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{part}.json").write_text(json.dumps(result, indent=1, default=float) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- categories: margins, sensitivities, per-category

JEV_RUN2 = {ds: {arm: ROOT / "results" / "jev_repeat" / f"{ds}_{arm}_r2" / "jev.jsonl"
               for arm in ("test_only", "no_sentence", "sentence")} for ds in ("reproflake", "idoft")}


def _macro_stat(statistics, y, keep, cats):
    """Macro-F1 over `cats` of the argmax over `cats` on the tests in `keep`, weighted (`writeup_statistics.py`'s
    F1Bank)."""
    def f(P, idx, w):
        return statistics.F1Bank(statistics.argmax_labels(P, cats)[None], y, keep, cats).macro(w)[0]
    return f


def _bank_stat(bank, mean=False):
    def f(idx, w):
        v = bank.macro(w)
        return float(v.mean()) if mean else float(v[0])
    return f


def flakebench_units(per_category, panel, by_id, folds):
    """{name: {method: Model}} on FlakeBench six-way, with the logits each BCTS refit needs."""
    published = per_category.flakebench_models(panel, by_id, folds, default=False)
    pos = {t: i for i, t in enumerate(panel.ids)}
    label = lambda t: panel.labels.index(by_id[t]["category"])
    category_metrics = per_category._module("category_metrics")
    out = {}
    for run, name in per_category.FB_TRAINED.items():
        units = {"raw": [], "bcts": []}
        for seed in per_category.SEEDS:
            z = {split: {k: {r["test_id"]: np.asarray(r["logits"], float)
                             for r in per_category._read_jsonl(per_category.RUNS / run / f"fold{k}_seed{seed}" / f"predictions_{split}.jsonl")}
                         for k in range(1, 5)} for split in ("val", "test")}
            d = published[name]["per_seed"][seed]
            units["raw"].append(Unit(d["raw"]))
            units["bcts"].append(Unit(d["bcts"], "bcts", fold_parts(z, pos, pos, label)))
        out[name] = {m: Model(u, "seeds") for m, u in units.items()}
    for model, name in per_category.HOSTED.items():
        ans, _ = category_metrics.hosted_zeroshot.answers(model, category_metrics.hosted_zeroshot.OUT)
        logit = lambda t: category_metrics.hosted_zeroshot.log_probs(np.asarray(ans[t, "category"], float), category_metrics.hosted_zeroshot.CLIP[model])
        z = {"val": {k: {t: logit(t) for t in folds["validation"][str(k)]} for k in range(1, 5)},
             "test": {k: {t: logit(t) for t, f in folds["fold_of"].items() if f == k} for k in range(1, 5)}}
        d = published[name]["per_seed"]["zero-shot"]
        key = f"flakebench:{model}:category"
        out[name] = {"raw": Model([Unit(d["raw"])], "runs", key),
                     "bcts": Model([Unit(d["bcts"], "bcts", fold_parts(z, pos, pos, label))], "runs", key)}
    return out


def reproflake_units(per_category, context_score, reproflake_scores, panel, data):
    """{name: {method: Model}} on ReproFlake four-way; Jev with its repeat run of the test-only question."""
    published = per_category.reproflake_models(panel, data, reproflake_scores)
    label = lambda t: int(data.y[data.pos[t]])
    out = {}
    for run, name in reproflake_scores.TRAINED.items():
        units = {"raw": [], "bcts": []}
        for seed in per_category.SEEDS:
            lg = reproflake_scores.trained_logits(run, seed)
            d = published[name]["per_seed"][seed]
            units["raw"].append(Unit(d["raw"]))
            units["bcts"].append(Unit(d["bcts"], "bcts", fold_parts(lg, data.pos, data.pos, label)))
        out[name] = {m: Model(u, "seeds") for m, u in units.items()}
    for model, name in reproflake_scores.HOSTED.items():
        lgs = [reproflake_scores.hosted_logits(model, data)]
        if model == "jev":
            rows = context_score.jev_rows(JEV_RUN2["reproflake"]["test_only"], set(data.ids), "fourway")
            lgs.append(context_score.jev_reproflake_logits(rows, data))
        units = {"raw": [], "bcts": []}
        for lg in lgs:
            raw, cal, _ = reproflake_scores.probabilities(lg, data)
            units["raw"].append(Unit(raw))
            units["bcts"].append(Unit(cal, "bcts", fold_parts(lg, data.pos, data.pos, label)))
        d = published[name]["per_seed"]["zero-shot"]
        for m in ("raw", "bcts"):                         # run 1 is the published answer file
            if float(np.max(np.abs(units[m][0].P - d[m]))) > CHECK_TOL:
                raise SystemExit(f"ReproFlake {name} {m}: hosted probabilities differ from `per_category.py`'s")
        key = f"reproflake:{model}:test_only"
        out[name] = {m: Model(u, "runs", key) for m, u in units.items()}
    out["Length-only"] = {"raw": Model([Unit(published["Length-only"]["per_seed"]["fit"]["raw"])], "fixed")}
    return out


def run_categories(workers=WORKERS, n_resamples=N_RESAMPLES, out=OUT, sink=None):
    per_category, statistics, context_score = _module("per_category"), _module("writeup_statistics"), _module("context_score")
    reproflake_scores = per_category._module("reproflake_scores")
    fb_panel, by_id, folds = per_category.flakebench_panel()
    rf_panel, data = per_category.reproflake_panel(reproflake_scores)
    fb = flakebench_units(per_category, fb_panel, by_id, folds)
    rf = reproflake_units(per_category, context_score, reproflake_scores, rf_panel, data)
    refits = [check_refit(u, f"{ds} {n} {m}") for ds, models in (("FlakeBench", fb), ("ReproFlake", rf))
              for n, ms in models.items() for m, mod in ms.items() for u in mod.units]

    # FlakeBench: flaky-only macro-F1 (the per-category cell) and its margin over the drawn floor.
    fb_stat = _macro_stat(statistics, fb_panel.y, fb_panel.flaky, fb_panel.cats)
    fb_floor = _bank_stat(statistics.F1Bank(statistics.drawn_predictions(fb_panel), fb_panel.y, fb_panel.flaky, fb_panel.cats), mean=True)
    fb_cells = []
    for name, ms in fb.items():
        for meth, mod in ms.items():
            fb_cells.append(Cell(("per_category", "FlakeBench", name, meth, "macro_f1"), fb_stat, mod, verdict=False))
            fb_cells.append(Cell(("margins", "FlakeBench", name, meth, "margin"), fb_stat, mod, ref=fb_floor))
    idx, ws = project_draws(fb_panel.groups)
    print("FlakeBench", flush=True)
    fb_res = resample_all(fb_cells, lambda r: (idx[r], {"main": ws[r]}), len(fb_panel.ids), workers, n_resamples,
                          sink)

    # ReproFlake: four-way macro-F1 (margins, per-category), ID/OD/TD macro-F1 (per-category) and the sensitivity
    # subsets.
    ID, NIO = rf_panel.labels.index("ID"), rf_panel.labels.index("NIO")
    idodtd = [rf_panel.labels.index(c) for c in ("ID", "OD", "TD")]
    idoft_cats = [rf_panel.labels.index(c) for c in ("ID", "OD", "NIO")]
    always_id = np.full((1, len(rf_panel.ids)), ID)
    length_P = rf["Length-only"]["raw"].units[0].P
    subsets = {"all": (np.ones(len(rf_panel.ids), bool), rf_panel.cats),
               "without_idoft_overlap": (data.no_overlap, rf_panel.cats),
               "idoft_three_way": (data.idoft_three, idoft_cats)}
    stats = {sub: _macro_stat(statistics, rf_panel.y, keep, cats) for sub, (keep, cats) in subsets.items()}
    floors = {sub: _bank_stat(statistics.F1Bank(always_id, rf_panel.y, keep, cats)) for sub, (keep, cats) in subsets.items()}
    lengths = {sub: _bank_stat(statistics.F1Bank(statistics.argmax_labels(length_P, cats)[None], rf_panel.y, keep, cats))
               for sub, (keep, cats) in subsets.items()}
    sec = _macro_stat(statistics, rf_panel.y, rf_panel.y != NIO, idodtd)
    rf_cells = []
    for name, ms in rf.items():
        for meth, mod in ms.items():
            if name != "Length-only":
                rf_cells.append(Cell(("per_category", "ReproFlake", name, meth, "macro_f1"), stats["all"], mod, verdict=False))
                rf_cells.append(Cell(("per_category", "ReproFlake", name, meth, "macro_f1_idodtd"), sec, mod, verdict=False))
                rf_cells.append(Cell(("margins", "ReproFlake", name, meth, "margin"), stats["all"], mod, ref=floors["all"]))
            for sub in ("without_idoft_overlap", "idoft_three_way"):
                rf_cells.append(Cell(("sensitivities", sub, name, meth, "minus_floor"), stats[sub], mod, ref=floors[sub]))
                if name != "Length-only":
                    rf_cells.append(Cell(("sensitivities", sub, name, meth, "minus_length"), stats[sub], mod, ref=lengths[sub]))
    idx_r, ws_r = project_draws(rf_panel.groups)
    print("ReproFlake", flush=True)
    rf_res = resample_all(rf_cells, lambda r: (idx_r[r], {"main": ws_r[r]}), len(rf_panel.ids), workers, n_resamples,
                          sink)

    rows = summarize(fb_cells, *fb_res) + summarize(rf_cells, *rf_res)
    rows += margin_differences(fb_cells, fb_res, rf_cells, rf_res, statistics.PAIR_SEED, n_resamples)
    if n_resamples == N_RESAMPLES:
        check_categories(rows)
    result = {"part": "categories", "resamples": n_resamples, "draw_seed": DRAW_SEED,
              "refit_max_abs_diff": max(refits), "rows": rows}
    write("categories", result, out)
    return result


def margin_pair(pair_seed, n_resamples):
    """`writeup_statistics.py`'s pairing of FlakeBench with ReproFlake resamples. Past N_RESAMPLES, every further
    block of N_RESAMPLES is paired within itself by the same permutation (for `borderline.py`)."""
    perm = np.random.default_rng(pair_seed).permutation(N_RESAMPLES)
    if n_resamples <= N_RESAMPLES:
        return perm[:n_resamples] % n_resamples
    if n_resamples % N_RESAMPLES:
        raise ValueError(f"more than {N_RESAMPLES} resamples must come in whole blocks of {N_RESAMPLES}")
    r = np.arange(n_resamples)
    return r - r % N_RESAMPLES + perm[r % N_RESAMPLES]


def margin_series(fb_cells, fb_res, rf_cells, rf_res, pair_seed, n_resamples):
    """[(model and method, FlakeBench cell, ReproFlake cell, point, old values, new values)] of the FlakeBench
    margin minus the ReproFlake margin on `writeup_statistics.py`'s pairing of resamples."""
    pair = margin_pair(pair_seed, n_resamples)
    where = lambda cells: {c.key[2:4]: j for j, c in enumerate(cells) if c.key[0] == "margins"}
    f, p = where(fb_cells), where(rf_cells)
    return [(k, fb_cells[f[k]], rf_cells[p[k]], float(fb_res[0][f[k]] - rf_res[0][p[k]]),
             fb_res[3][:, f[k]] - rf_res[3][pair, p[k]], fb_res[2][:, f[k]] - rf_res[2][pair, p[k]])
            for k in f if k in p]


def margin_differences(fb_cells, fb_res, rf_cells, rf_res, pair_seed, n_resamples):
    """The FlakeBench margin minus the ReproFlake margin per model and method on `writeup_statistics.py`'s pairing
    of resamples. The statistics state it as a seed-mean interval, so old and new are both single intervals."""
    rows = []
    for k, fc, rc, point, old_v, new_v in margin_series(fb_cells, fb_res, rf_cells, rf_res, pair_seed, n_resamples):
        old, new = interval(point, old_v), interval(point, new_v)
        a, b = fc.a, rc.a
        rows.append({"key": ["margins", "both", *k, "fb_minus_rf_margin"], "point": point, "old": old, "new": new,
                     "kind": a.kind, "units": len(a.units), "run_term": b.run_term,
                     "no_run_term": a.kind == "runs" and not a.run_term,
                     "old_verdict": three(old), "new_verdict": three(new), "changed": three(old) != three(new),
                     "rule": "seed-mean interval, old and new"})
    return rows


def check_categories(rows):
    """Points and project-only intervals against the statistics and per-category files, and the margins' k/3
    against the statistics file."""
    s = json.loads((ROOT / "results/statistics/statistics.json").read_text(encoding="utf-8"))
    cats = json.loads((ROOT / "results/per_category/per_category.json").read_text(encoding="utf-8"))["datasets"]
    bad = []
    for r in rows:
        fam, ds, name, meth, what = r["key"]
        if fam == "per_category":
            pub = cats[ds]["models"][name][meth]["macro_f1" if what == "macro_f1" else "macro_f1_secondary"]
            same_interval(r["old"], pub, r["key"], bad)
        elif fam == "margins" and ds != "both":
            pub = s["margins"][meth]["rows"][name][ds.lower()]
            same_interval(r["old"], pub["margin"], r["key"], bad)
            if r["units"] > 1 and r["k_above"] != pub["k_ahead"]:
                bad.append((r["key"], "k", r["k_above"], pub["k_ahead"]))
        elif fam == "margins":
            pub = s["margins"][meth]["rows"][name].get("difference")
            if pub is not None:
                same_interval(r["old"], pub, r["key"], bad)
        elif fam == "sensitivities":
            same_interval(r["old"], s["sensitivities"][meth][name][ds][what], r["key"], bad)
    enforce(bad, "categories")


# ---------------------------------------------------------------- budget seeds: the usefulness budget differences
# (FlakeBench detection, raw)

def _budget_stat(fns, s):
    """Statistic `s` of `sixway_head.py`'s statistics function of whichever score column P is (computed once per
    weights)."""
    last = {}

    def f(P, idx, w):
        key = (id(P), w.tobytes())
        if last.get("key") != key:
            last.update(key=key, value=fns[id(P)](w))
        return last["value"][s]
    return f


def run_budget_seeds(workers=WORKERS, n_resamples=N_RESAMPLES, out=OUT, sink=None):
    budget = _module("budget_seeds")
    usefulness, names_in_input, sixway_head, zeroshot = (budget._module(n) for n in (
        "usefulness", "names_in_input", "sixway_head", "hosted_zeroshot_score"))
    ids, y, groups, fold = usefulness.detection_panel("flakebench")
    folds = sorted(np.unique(fold).tolist())
    models, bases, fns = {}, [], {}
    for family, name, src in usefulness.DETECTION["flakebench"]:
        if src[0] == "run":
            maps, kind = [usefulness.run_scores(src[1], src[2], s) for s in src[3]], "seeds"
        elif src[0] == "hosted":
            maps, kind = [usefulness.hosted_scores(src[1], src[2], zeroshot)], "runs"   # FlakeBench: one run, no repeat
        else:
            maps, kind = [usefulness.csv_scores(src[1])], "fixed"
            bases.append(name)
        units = [Unit(np.array([m[t] for t in ids], float)) for m in maps]
        for u in units:
            fns[id(u.P)] = sixway_head.stats_fn(u.P, y, fold, folds, usefulness, names_in_input)
        models[name] = Model(units, kind, f"flakebench:{name}:detection")
    stats = {s: _budget_stat(fns, s) for s in budget.STATS}
    cells = [Cell(("budget_seeds", base, name, "raw", s), stats[s], m, b=models[base])
             for name, m in models.items() if name not in bases for base in bases for s in budget.STATS]
    idx, ws = project_draws(groups)
    print("FlakeBench detection", flush=True)
    rows = summarize(cells, *resample_all(cells, lambda r: (idx[r], {"main": ws[r]}), len(ids), workers, n_resamples,
                                          sink))
    if n_resamples == N_RESAMPLES:
        pub = json.loads((ROOT / "results/budget_seeds/budget_seeds.json").read_text(encoding="utf-8"))["differences"]
        bad = []
        for r in rows:
            _, base, name, _, s = r["key"]
            p = pub[name][base][s]
            same_interval(r["old"], p["diff"], r["key"], bad)
            if r["old_verdict"] != p["verdict"]:
                bad.append((r["key"], "verdict", r["old_verdict"], p["verdict"]))
        enforce(bad, "budget seeds")
    result = {"part": "budget_seeds", "resamples": n_resamples, "draw_seed": DRAW_SEED, "rows": rows}
    write("budget_seeds", result, out)
    return result


# ---------------------------------------------------------------- context: context against test only

def _idx_stat(f):
    return lambda P, idx, w: f(P, idx)


def _binary_parts(z, y, fold, order, folds):
    """Platt's per-fold parts for logits `z` in `order` (rows), validation ids sorted as `hosted_zeroshot_score.py`
    sorts them."""
    at = {t: i for i, t in enumerate(order)}
    parts = []
    for k in range(1, 5):
        vr = np.array([at[t] for t in sorted(folds["validation"][str(k)])])
        tr = np.flatnonzero(fold == k)
        parts.append((vr, z[vr], y[vr], tr, z[tr]))
    return parts


def context_cells(context_score, ds, stats, kev, jev, length):
    """Kev {arm: {method: Model}}, Jev {arm: {method: Model}}, length {arm: Model}: the context experiment's paired
    differences."""
    cells = []
    for m in context_score.METHODS[ds]:
        for s, f in stats.items():
            st = _idx_stat(f)
            cells.append(Cell(("context", ds, "Kev-4B", m, s, "context"), st, kev["context"][m], b=kev["test_only"][m]))
            for d, a, b in context_score.JEV_DIFFS:
                cells.append(Cell(("context", ds, "Jev", m, s, d), st, jev[a][m], b=jev[b][m]))
    for s, f in stats.items():
        cells.append(Cell(("context", ds, "Length-only", "raw", s, "context"), _idx_stat(f), length["context"],
                          b=length["test_only"]))
    return cells


def context_reproflake(context_score, reproflake_scores):
    data = reproflake_scores.Data()
    label = lambda t: int(data.y[data.pos[t]])
    kev = {}
    for arm, run in zip(("test_only", "context"), context_score.KEV["reproflake"]):
        units = {"raw": [], "bcts": []}
        for s in context_score.SEEDS:
            lg = reproflake_scores.trained_logits(run, s)
            raw, cal, _ = reproflake_scores.probabilities(lg, data)
            units["raw"].append(Unit(raw))
            units["bcts"].append(Unit(cal, "bcts", fold_parts(lg, data.pos, data.pos, label)))
        kev[arm] = {m: Model(u, "seeds") for m, u in units.items()}
    jev = {}
    for arm in context_score.JEV_ARMS:
        units = {"raw": [], "bcts": []}
        for path in (context_score.JEV["reproflake"][arm], JEV_RUN2["reproflake"][arm]):
            lg = context_score.jev_reproflake_logits(context_score.jev_rows(path, set(data.ids), "fourway"), data)
            raw, cal, _ = reproflake_scores.probabilities(lg, data)
            units["raw"].append(Unit(raw))
            units["bcts"].append(Unit(cal, "bcts", fold_parts(lg, data.pos, data.pos, label)))
        jev[arm] = {m: Model(u, "runs", f"reproflake:jev:{arm}") for m, u in units.items()}
    L_test, L_ctx, _, _ = context_score.lengths("reproflake", data.ids)
    length = {"test_only": Model([Unit(L_test)], "fixed"), "context": Model([Unit(L_ctx)], "fixed")}
    return data.groups, len(data.ids), context_score.reproflake_stats(data), kev, jev, length


def context_idoft(context_score):
    by_id = {r["test_id"]: r for r in context_score.LOADERS["idoft"]()}
    folds = context_score.load_folds("idoft")
    kev, order = {}, None
    for arm, run in zip(("test_only", "context"), context_score.KEV["idoft"]):
        units = {"raw": [], "platt": []}
        for s in context_score.SEEDS:
            ids, probs, _, _ = context_score.laya_sweeps.pooled_probs(run, by_id, s, "platt")
            order = ids if order is None else order
            pos = {t: i for i, t in enumerate(ids)}
            rows = [pos[t] for t in order]
            at = {t: i for i, t in enumerate(order)}
            z = {split: {k: {r["test_id"]: np.asarray(r["logits"], float) for r in
                             context_score.read_jsonl(context_score.RUNS / run / f"fold{k}_seed{s}" / f"predictions_{split}.jsonl")}
                         for k in range(1, 5)} for split in ("val", "test")}
            units["raw"].append(Unit(probs["raw"][rows, 1]))
            units["platt"].append(Unit(probs["platt"][rows, 1], "platt",
                                       fold_parts(z, at, at, lambda t: int(by_id[t]["label_binary"])), binary=True))
        kev[arm] = {m: Model(u, "seeds") for m, u in units.items()}
    y = np.array([by_id[t]["label_binary"] for t in order])
    groups = np.array([context_score.project_key(by_id[t]["project"]) for t in order])
    fold = np.array([folds["fold_of"][t] for t in order])
    jev = {}
    for arm in context_score.JEV_ARMS:
        units = {"raw": [], "platt": []}
        for path in (context_score.JEV["idoft"][arm], JEV_RUN2["idoft"][arm]):
            rows = context_score.jev_rows(path, set(order), "flaky")
            ans = {(t, "flaky"): [r["probs"][o] for o in context_score.hosted_zeroshot_score.OUTCOMES["flaky"]] for t, r in rows.items()}
            jids, probs, _, _ = context_score.hosted_zeroshot_score.pooled("jev", "idoft", "flaky", ans, by_id, folds)
            pos = {t: i for i, t in enumerate(jids)}
            sel = [pos[t] for t in order]
            stored = np.array([[rows[t]["probs"][o] for o in context_score.hosted_zeroshot_score.OUTCOMES["flaky"]] for t in order])
            z = context_score.hosted_zeroshot_score.log_probs(stored, context_score.hosted_zeroshot_score.CLIP["jev"])
            units["raw"].append(Unit(probs["raw"][sel, 1]))
            units["platt"].append(Unit(probs["platt"][sel, 1], "platt", _binary_parts(z, y, fold, order, folds),
                                       binary=True))
        jev[arm] = {m: Model(u, "runs", f"idoft:jev:{arm}") for m, u in units.items()}
    L_test, L_ctx, _, _ = context_score.lengths("idoft", order)
    length = {"test_only": Model([Unit(L_test)], "fixed"), "context": Model([Unit(L_ctx)], "fixed")}
    return groups, len(order), context_score.idoft_stats(y), kev, jev, length


def check_context(ds, rows):
    """Points and project-only intervals against the context experiment's score file: Kev per seed, k/3 and seed
    mean, Jev's three differences, length-only's."""
    pub = json.loads((ROOT / f"results/context/score_{ds}.json").read_text(encoding="utf-8"))
    bad = []
    for r in rows:
        _, _, model, m, s, d = r["key"]
        if model == "Kev-4B":
            k = pub["kev"]["methods"][m]
            same_interval(r["old"], k["seed_mean"][s], r["key"], bad)
            for i, seed in enumerate(("42", "43", "44")):
                same_interval(r["per_unit"][i], k["per_seed"][seed][s], (*r["key"], seed), bad)
            if (r["k_above"], r["k_below"]) != (k["k"][s]["above"], k["k"][s]["below"]):
                bad.append((r["key"], "k"))
        elif model == "Jev":
            same_interval(r["old"], pub["jev"]["methods"][m]["differences"][d][s], r["key"], bad)
        else:
            same_interval(r["old"], pub["length"]["difference"][s], r["key"], bad)
    enforce(bad, f"context {ds}")


def run_context(workers=WORKERS, n_resamples=N_RESAMPLES, out=OUT, sink=None):
    context_score = _module("context_score")
    rows, refits = [], []
    for ds, load in (("reproflake", lambda: context_reproflake(context_score, context_score.reproflake_scores)), ("idoft", lambda: context_idoft(context_score))):
        groups, n, stats, kev, jev, length = load()
        refits += [check_refit(u, f"context {ds} {arm} {m}") for side in (kev, jev) for arm, ms in side.items()
                   for m, mod in ms.items() for u in mod.units]
        cells = context_cells(context_score, ds, stats, kev, jev, length)
        idx, ws = project_draws(groups)
        print(f"context {ds}", flush=True)
        part = summarize(cells, *resample_all(cells, lambda r: (idx[r], {"main": ws[r]}), n, workers, n_resamples,
                                              sink))
        if n_resamples == N_RESAMPLES:
            check_context(ds, part)
        for r in part:
            pm = context_score.PRIMARY[ds] if isinstance(context_score.PRIMARY[ds], str) else context_score.PRIMARY[ds].get(r["key"][4])
            r["primary"] = r["key"][3] == pm or r["key"][2] == "Length-only"
        rows += part
    result = {"part": "context", "resamples": n_resamples, "draw_seed": DRAW_SEED, "refit_max_abs_diff": max(refits),
              "rows": rows}
    write("context", result, out)
    return result


# ---------------------------------------------------------------- category transfer

def _jev_run2_logits(transfer_score, ds):
    """`category_transfer_score.hosted_logits`'s shape from Jev's repeat run of the ReproFlake four-way question."""
    rows = [r for r in transfer_score._read_jsonl(JEV_RUN2["reproflake"]["test_only"]) if r["question"] == "fourway"]
    z = {r["test_id"]: np.log(np.clip([r["probs"][c] for c in transfer_score.LABELS[ds.name]], transfer_score.CLIP["jev"], None)) for r in rows}
    if set(ds.fold) - set(z) or len(rows) != len(z):
        raise SystemExit("Jev's repeat run (ReproFlake test only) does not answer every frozen-fold test once")
    return {"test": {k: {t: z[t] for t, f in ds.fold.items() if f == k} for k in range(1, 5)},
            "val": {k: {t: z[t] for t in ds.val[k]} for k in range(1, 5)}}


def transfer_direction(transfer_score, source, target_ds, variant):
    """Cells of one direction and variant, the target's and the source's draws, and the target's size."""
    tgt = transfer_score.Target(target_ds, variant)
    y = tgt.y
    _, _, floor_f = transfer_score.floor_stat(tgt)
    floor = lambda idx, w: floor_f(idx)
    macro = lambda P, idx, w: transfer_score.macro_f1(y[idx], P[idx].argmax(1))
    src_ids = sorted(source.fold)
    src_pos = {t: i for i, t in enumerate(src_ids)}
    mapper = lambda ds: (lambda z: transfer_score.mapped_logits(z, transfer_score.LABELS[ds.name], ds.name, variant))
    label = lambda ds: (lambda t: ds.label(t, variant))

    def units(test, val, fit_ds, val_pos, val_panel):
        raw, cal, _ = transfer_score.mapped_probs(test, val, fit_ds, transfer_score.LABELS[fit_ds.name], fit_ds.name, tgt, variant)
        return Unit(raw), Unit(cal, "bcts", fold_parts({"test": test, "val": val}, tgt.pos, val_pos, label(fit_ds),
                                                        mapper(fit_ds)), val_panel)

    cells, units_all = [], []
    for model, runs in transfer_score.MODELS.items():
        if source.name not in runs["transfer"]:
            continue
        fit_run, tr_dir, tr_file = runs["transfer"][source.name]
        tgt_run = runs["in_dataset"].get(target_ds.name)
        arms = {"transfer": {"raw": [], "bcts": []}, "in_dataset": {"raw": [], "bcts": []}}
        for seed in transfer_score.SEEDS:
            tr_test, src_val = transfer_score.run_logits(tr_dir, seed, None, tr_file), transfer_score.run_logits(fit_run, seed, "val")
            ind = (transfer_score.run_logits(tgt_run, seed, "test"), transfer_score.run_logits(tgt_run, seed, "val")) if tgt_run else None
            if None in (tr_test, src_val) or (ind is not None and None in ind):
                continue                                        # as category_transfer_score.py: a seed enters with all its files
            for m, u in zip(("raw", "bcts"), units(tr_test, src_val, source, src_pos, "source")):
                arms["transfer"][m].append(u)
            if ind:
                for m, u in zip(("raw", "bcts"), units(ind[0], ind[1], target_ds, tgt.pos, "main")):
                    arms["in_dataset"][m].append(u)
        if not arms["transfer"]["raw"]:
            continue
        for m in ("raw", "bcts"):
            tr = Model(arms["transfer"][m], "seeds")
            units_all += tr.units
            base = (variant, source.name, target_ds.name, model, m)
            cells.append(Cell(("category_transfer", *base, "transfer_minus_floor"), macro, tr, ref=floor))
            if tgt_run:
                ind_m = Model(arms["in_dataset"][m], "seeds")
                units_all += ind_m.units
                cells.append(Cell(("category_transfer", *base, "transfer_minus_in_dataset"), macro, tr, b=ind_m))
                cells.append(Cell(("category_transfer", *base, "in_dataset_minus_floor"), macro, ind_m, ref=floor))
    for hm, name in transfer_score.HOSTED.items():
        lgs = [transfer_score.hosted_logits(hm, target_ds)]
        if hm == "jev" and target_ds.name == "reproflake":
            lgs.append(_jev_run2_logits(transfer_score, target_ds))
        per = [units(lg["test"], lg["val"], target_ds, tgt.pos, "main") for lg in lgs]
        key = f"{target_ds.name}:{hm}:" + ("test_only" if target_ds.name == "reproflake" else "category")
        for i, m in enumerate(("raw", "bcts")):
            mod = Model([p[i] for p in per], "runs", key)
            units_all += mod.units
            cells.append(Cell(("category_transfer", variant, source.name, target_ds.name, name, m, "in_dataset_minus_floor"), macro,
                              mod, ref=floor))
    src_groups = np.array([source.project[t] for t in src_ids])
    return cells, units_all, tgt, src_groups


def check_transfer(rows):
    pub = json.loads((ROOT / "results/category_transfer/transfer.json").read_text(encoding="utf-8"))
    bad = []
    for r in rows:
        _, variant, src, tgt, model, m, cmp_ = r["key"]
        d = pub[variant][f"{src}_to_{tgt}"]
        if model in d["models"]:
            mod = d["models"][model]
            for i, seed in enumerate(mod["seeds"]):
                same_interval(r["per_unit"][i], mod["per_seed"][str(seed)][m][cmp_], (*r["key"], seed), bad)
            s = mod["summary"][m][cmp_]
            if (r["k_above"], r["k_below"]) != (s["k_above"], s["k_below"]):
                bad.append((r["key"], "k"))
        else:
            same_interval(r["old"], d["hosted"][model][m][cmp_], r["key"], bad)
    enforce(bad, "category transfer")


def run_category_transfer(workers=WORKERS, n_resamples=N_RESAMPLES, out=OUT, sink=None):
    transfer_score = _module("category_transfer_score")
    datasets = {n: transfer_score.Dataset(n) for n in ("flakebench", "reproflake")}
    rows, refits = [], []
    for variant in transfer_score.VARIANTS:
        for src_name, tgt_name in (("flakebench", "reproflake"), ("reproflake", "flakebench")):
            cells, units_all, tgt, src_groups = transfer_direction(transfer_score, datasets[src_name], datasets[tgt_name], variant)
            refits += [check_refit(u, f"transfer {variant} {src_name}->{tgt_name}") for u in units_all]
            idx, ws = project_draws(tgt.groups)
            _, ws_src = project_draws(src_groups)
            print(f"transfer {variant} {src_name} -> {tgt_name}", flush=True)
            part = summarize(cells, *resample_all(cells, lambda r: (idx[r], {"main": ws[r], "source": ws_src[r]}),
                                                  len(tgt.ids), workers, n_resamples, sink))
            for r in part:
                r["primary"] = r["key"][5] == "raw"               # raw is the transfer's primary column
            rows += part
    if n_resamples == N_RESAMPLES:
        check_transfer(rows)
    result = {"part": "category_transfer", "resamples": n_resamples, "draw_seed": DRAW_SEED, "refit_max_abs_diff": max(refits),
              "rows": rows}
    write("category_transfer", result, out)
    return result


# ---------------------------------------------------------------- report

METHOD_NAME = {"raw": "raw", "bcts": "BCTS", "platt": "Platt"}
FAMILIES = ("margins", "sensitivities", "budget_seeds", "context", "category_transfer")   # the verdict tables
TABLE_NAME = {"margins": "Margins over the floor", "sensitivities": "Sensitivity columns",
              "per_category": "Per-category macro-F1", "budget_seeds": "Budget differences",
              "context": "Context experiment", "category_transfer": "Category transfer"}
SOURCES = {"margins": "`results/statistics/statistics.md`", "sensitivities": "`results/statistics/statistics.md`",
           "per_category": "`results/per_category/per_category.md`", "budget_seeds": "`results/budget_seeds/budget_seeds.md`",
           "context": "`results/context/context.md`", "category_transfer": "`results/category_transfer/transfer.md`"}


def label(key):
    """A readable name for a row key."""
    fam = key[0]
    if fam in ("margins", "per_category"):
        _, ds, name, m, what = key
        what = {"margin": "margin over the floor", "macro_f1": "macro-F1", "macro_f1_idodtd": "ID/OD/TD macro-F1",
                "fb_minus_rf_margin": "FlakeBench margin minus ReproFlake margin"}[what]
        return f"{'' if ds == 'both' else ds + ' '}{what}, {name}, {METHOD_NAME[m]}"
    if fam == "sensitivities":
        _, sub, name, m, what = key
        sub = {"without_idoft_overlap": "without IDoFT overlap", "idoft_three_way": "iDoFT-sourced ID/OD/NIO"}[sub]
        return f"ReproFlake {sub}, {name} {what.replace('_', ' ')}, {METHOD_NAME[m]}"
    if fam == "budget_seeds":
        _, base, name, m, s = key
        return f"FlakeBench detection, {name} minus {base}, {s}"
    if fam == "context":
        _, ds, model, m, s, d = key
        d = {"context": "context minus test only", "sentence": "sentence effect",
             "combined": "sentence arm minus test only"}[d]
        return f"Context {ds}, {model} {d}, {s}, {METHOD_NAME[m]}"
    _, variant, src, tgt, model, m, c = key
    return f"Transfer {src} to {tgt} ({variant.replace('_', ' ')}), {model} {c.replace('_', ' ')}, {METHOD_NAME[m]}"


def _iv(s, nd=3):
    return f"{s['point']:+.{nd}f} [{s['lo']:+.{nd}f}, {s['hi']:+.{nd}f}]" + (f" †{s['dropped']}" if s.get("dropped") else "")


def report():
    parts = {p: json.loads((OUT / f"{p}.json").read_text(encoding="utf-8")) for p in PARTS if (OUT / f"{p}.json").exists()}
    short = [p for p, d in parts.items() if d["resamples"] != N_RESAMPLES]
    if short:
        raise SystemExit(f"smoke-run parts present ({', '.join(short)}): rerun them at {N_RESAMPLES} resamples")
    rows = [r for d in parts.values() for r in d["rows"]]
    verdicts = [r for r in rows if "new_verdict" in r]
    changed = [r for r in verdicts if r["changed"]]
    by_fam = {}
    for r in verdicts:
        f = by_fam.setdefault(r["key"][0], {"verdicts": 0, "changed": 0, "ratios": []})
        f["verdicts"] += 1
        f["changed"] += r["changed"]
        if "width_ratio" in r:
            f["ratios"].append(r["width_ratio"])
    summary = {f: {"verdicts": v["verdicts"], "changed": v["changed"],
                   "median_width_ratio": float(np.median(v["ratios"])) if v["ratios"] else None}
               for f, v in by_fam.items()}
    result = {"parts": sorted(parts), "resamples": N_RESAMPLES, "draw_seed": DRAW_SEED,
              "refit_max_abs_diff": max(d.get("refit_max_abs_diff", 0.0) for d in parts.values()),
              "summary": summary, "changed": [{"label": label(r["key"]), **r} for r in changed]}
    (OUT / "two_level.json").write_text(json.dumps(result, indent=1, default=float) + "\n", encoding="utf-8")
    (OUT / "two_level.md").write_text(render(result, rows), encoding="utf-8")
    print(render(result, rows))
    return result


def render(res, rows):
    L = ["# Two-level intervals: seeds, Jev's repeat run and calibration refits", "",
         "`python scripts/two_level.py {categories,budget_seeds,context,category_transfer}`, then `python scripts/two_level.py report`. "
         "1,000 resamples: the published project draws (seed 20261013), and in each one the fine-tuned seeds drawn "
         "with replacement, one of Jev's two runs drawn where the repeat run covered the arm (ReproFlake four-way, IDoFT "
         "binary), "
         "and every BCTS and Platt fit refitted per fold on its validation tests weighted by the same project draw "
         f"(draw seed {DRAW_SEED}). Points are the published ones. **Old** = the published interval and verdict "
         "(3/3 seeds for fine-tuned models, the single interval otherwise); **new** = the two-level interval, which "
         "for fine-tuned models must also agree with all three seeds' own intervals (project decision, 2026-11-03). "
         "k/3 is shown beside it. †n: resamples dropped as undefined.", "",
         f"Every recomputed point and published interval matched its source file; full-validation refits match the "
         f"published fits within {res['refit_max_abs_diff']:.1e}.", "",
         "## Summary", "", "| Table | Verdicts | Changed | Median new/old interval width |", "|---|---|---|---|"]
    for f in FAMILIES:
        if f in res["summary"]:
            s = res["summary"][f]
            mw = "—" if s["median_width_ratio"] is None else f"{s['median_width_ratio']:.2f}"
            L.append(f"| {TABLE_NAME[f]} ({SOURCES[f]}) | {s['verdicts']} | {s['changed']} | {mw} |")
    L += ["", "The statistics' ranks order the published points, which the two-level intervals keep, so the ranks "
          "cannot change. The per-category macro-F1 cells carry no verdict of their own (their intervals are below; the "
          "margins over the floor carry the verdicts). The paired tests among the top models and the equivalence tests "
          "are not rerun (project decision, 2026-11-03); the context experiment's sensitivity subsets are not rerun.", "",
          "## Verdicts that change", ""]
    if not res["changed"]:
        L.append("None.")
    else:
        L += ["| Quantity | Old | k/3 above / below | New | Old → new | Note |", "|---|---|---|---|---|---|"]
        for r in res["changed"]:
            nd = 1 if r["key"][0] == "budget_seeds" and "per_100" in r["key"][-1] else 3
            k = f"{r['k_above']}/{r['k_below']}" if r["units"] > 1 and "k_above" in r else "—"
            note = []
            if r.get("primary") is False:
                note.append("secondary column")
            if r["no_run_term"]:
                note.append("hosted, one run: no run-to-run term")
            if r.get("run_term"):
                note.append("Jev run drawn")
            L.append(f"| {r['label']} | {_iv(r['old'], nd)} | {k} | {_iv(r['new'], nd)} | "
                     f"{r['old_verdict']} → {r['new_verdict']} | {'; '.join(note)} |")
    L += ["", "## Per-category macro-F1 intervals, old and new", "",
          "| Dataset | Model | Method | Macro-F1 | Old interval | New interval |", "|---|---|---|---|---|---|"]
    for r in rows:
        if r["key"][0] == "per_category":
            _, ds, name, m, what = r["key"]
            ds = ds + (" ID/OD/TD" if what == "macro_f1_idodtd" else "")
            flag = " ‡" if r["no_run_term"] else ""
            L.append(f"| {ds} | {name}{flag} | {METHOD_NAME[m]} | {r['point']:.3f} | "
                     f"[{r['old']['lo']:.3f}, {r['old']['hi']:.3f}] | [{r['new']['lo']:.3f}, {r['new']['hi']:.3f}] |")
    L += ["", "‡ Hosted model with one run (Clef and Clef-flash everywhere, Jev on FlakeBench): no run-to-run term, so "
          "the new interval adds only the calibration refits (BCTS rows). Jev's repeat run exists on ReproFlake and "
          "IDoFT only.", ""]
    return "\n".join(L)


# ---------------------------------------------------------------- main

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("part", choices=PARTS + ("report",))
    ap.add_argument("--workers", type=int, default=WORKERS)
    ap.add_argument("--resamples", type=int, default=N_RESAMPLES, help="fewer for a smoke run (skips the checks)")
    a = ap.parse_args(argv)
    if a.part == "report":
        return report()
    return RUNNERS[a.part](a.workers, a.resamples)


RUNNERS = {"categories": run_categories, "budget_seeds": run_budget_seeds, "context": run_context,
           "category_transfer": run_category_transfer}


if __name__ == "__main__":
    main()
