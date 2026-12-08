"""Metric definitions checked in code: the Brier skill reference rule, MCC, and one prevalence criterion.

Brier skill's reference (project decision, 2026-11-01, with the study design): each test fold's own share; for
categories, each category's share in that fold. The code used each fold's training shares for ReproFlake four-way, the
context experiment's ReproFlake arms and the category transfer, and the pooled share wherever binary tests were pooled
first. Project decision, 2026-11-03: the rule is the headline, training-share skill stands beside it for ReproFlake
and the category transfer as well as for the prevalence experiments, and the second preliminary analysis keeps its published
numbers with a footnote. Nothing here rewrites a published file.

  * brier: every multi-class Brier skill cell (the ReproFlake study's rows, the context experiment's arms and
    differences on both datasets, the category transfer's transfer and in-dataset arms) under the rule beside the
    published reference, on the two-level units, cells and the published 1,000 project draws (`two_level.py`; fixed
    fits: the published intervals; with refits and seeds drawn: the two-level ones). The published-reference values
    must reproduce the ReproFlake scores, the two-level context rows and the category transfer, or the part stops.
  * mcc: MCC for every detection row of the usefulness analysis (FlakeBench, IDoFT) at the top-5% budget (its pooled
    budget, the tied group at the cut counted in proportion; the per-fold budget beside) and at a validation-fixed
    threshold (project decision, 2026-11-03: per fold and seed, the score cut with the highest MCC on that fold's
    validation tests, applied to its test fold), fold-averaged with pooled beside. Point values; seed mean and SD.
  * prevalence: the prevalence experiment's resampled draws rescored with Brier skill under the rule (each fold's own
    share in the draw) and at the training share (each fold's training portion, the share known before testing),
    beside the published metrics, which must reproduce. Project decision, 2026-11-03: a model and method is robust at
    a share if the rule's Brier skill draw interval lies above zero on every seed, and robust to prevalence if so at
    every share.
  * report: metric_definitions.{json,md}, with the definitions note (file:line for each).

    python scripts/metric_definitions.py brier        # -> results/metric_definitions/brier.json
    python scripts/metric_definitions.py mcc          # -> mcc.json
    python scripts/metric_definitions.py prevalence   # -> prevalence.json
    python scripts/metric_definitions.py report       # -> metric_definitions.md and metric_definitions.json from the parts present
"""
import argparse
import importlib.util
import json
import os
import sys
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):   # as `two_level.py`: many small fits per resample
    os.environ.setdefault(_v, "1")

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.eval.metrics import brier_multiclass

_spec = importlib.util.spec_from_file_location("two_level", ROOT / "scripts" / "two_level.py")
two_level = importlib.util.module_from_spec(_spec)
sys.modules["two_level"] = two_level   # the worker pool pickles `two_level._chunk` by module name
_spec.loader.exec_module(two_level)

OUT = ROOT / "results" / "metric_definitions"
PARTS = ("brier", "mcc", "prevalence")
CHECK_TOL = 1e-9
SESOI_BRIER = 0.04                   # the approved Brier skill threshold (`equivalence.py::SESOI`)
BUDGET = 0.05
ZERO = lambda idx, w: 0.0            # noqa: E731  a level cell: the statistic itself, against zero
METHOD_NAMES = {"raw": "raw", "ts": "TS", "cal": "Platt/BCTS", "cal_em": "Platt/BCTS + EM",   # `prevalence.py`'s
                "known_prior": "known prior"}

# file, line, text the line must contain, what it defines. `tests/test_metric_definitions.py` checks each.
DEFINITIONS = [
    ("Brier skill, binary", "src/eval/metrics.py", 90, "r = y.mean() if reference_rate is None",
     "1 - Brier / Brier of a constant forecast at the evaluated set's own flaky rate (or a given rate)."),
    ("Brier skill, binary, per-fold runs", "src/pipeline.py", 310, '"brier_skill": brier_skill_score(p, y)',
     "Each fold's run is scored alone, so its reference is that fold's own flaky share: the rule."),
    ("Brier skill, binary, pooled scorers", "scripts/context_score.py", 155, "brier_skill_score(p[i], y[i])",
     "Scorers that pool the four test folds first (the context experiment's IDoFT rows, the rerun-noise analysis) use "
     "the pooled share."),
    ("Brier skill, ReproFlake four-way (ReproFlake study)", "scripts/reproflake_scores.py", 163,
     "ref = np.stack([data.train_share[k]", "Reference: each test's fold's training shares (multi-class Brier)."),
    ("Brier skill, ReproFlake four-way (context experiment)", "scripts/context_score.py", 131, "ref = np.stack([data.train_share[k]",
     "The same training-share reference for the context experiment's arms and differences."),
    ("Brier skill, category transfer's mapped classes", "scripts/category_transfer_score.py", 225, "ref = np.stack([target.train_share[k]",
     "The target's training shares over the mapped classes."),
    ("Brier skill, prevalence draws", "scripts/prevalence.py", 113, '"brier_skill": brier_skill_score(p, y)',
     "Each pooled draw's own share: the rule up to rounding of each fold's share."),
    ("ECE bins", "src/eval/metrics.py", 19, "N_BINS = 15", "15 bins everywhere."),
    ("ECE binning", "src/eval/metrics.py", 27, "def bin_ids(",
     "Equal-width on [0, 1] (the default) or equal-mass by rank; under equal-mass, tied scores may straddle a bin "
     "edge and a stable sort decides."),
    ("ECE", "src/eval/metrics.py", 41, "def ece(", "Sum over bins of the bin's share times |mean score - observed rate|."),
    ("ECE populations", "src/eval/metrics.py", 161, "def binary_metrics(",
     "Top-label ECE (confidence max(p, 1-p) against correctness), flaky-class ECE (P(flaky) against the flaky rate, "
     "all evaluated tests), class-wise ECE (mean of per-class ECEs); each equal-width and equal-mass."),
    ("ECE, flaky tests alone", "src/eval/metrics.py", 208, '"flaky_only": binary_metrics(p[y == 1], y[y == 1]',
     "'Flaky-only' ECE is computed on the flaky tests alone."),
    ("Small bins", "src/eval/metrics.py", 21, "MIN_BIN = 10", "Bins under 10 predictions are flagged."),
    ("Macro-F1", "src/eval/metrics.py", 123, 'out = {"pooled"',
     "Pooled over the four test folds; the per-fold mean is returned beside it. Every reported macro-F1 is pooled."),
    ("Macro-F1, ReproFlake four-way", "scripts/reproflake_scores.py", 146, '["pooled"]', "Pooled."),
    ("Macro-F1, flaky-only (FlakeBench) and ID/OD/TD", "src/pipeline.py", 352,
     'flaky_only_macro_f1(probs, category, labels, nonflaky="NIO")["pooled"]', "Pooled."),
    ("MCC threshold", "src/eval/metrics.py", 165, "pred = (p >= threshold)",
     "0.5 on whatever probabilities are passed (raw or calibrated); MCC is computed on those labels."),
    ("MCC", "src/eval/metrics.py", 173, '"mcc": float(matthews_corrcoef(y, pred))', "None with one class only."),
    ("Prevalence robustness, as published", "scripts/prevalence.py", 58, 'ROBUST = ("ece_flaky_class"',
     "Flaky-class ECE over all tests decides (project decision, 2026-10-19); flaky-only ECE reported only."),
    ("Prevalence robustness rule, as published", "scripts/prevalence.py", 164,
     'outside = [s for s in shares if not ref["lo"]', "The mean at every share inside the 85%-share draw interval."),
    ("Prevalence figure caption", "scripts/figures.py", 326, "Prevalence: flaky-class ECE by flaky share",
     "The figure plots flaky-class ECE."),
]


def _module(name):
    return two_level._module(name)


# ---------------------------------------------------------------- Brier skill under both references

def own_share_rows(y, fold, idx, k):
    """Per row of `idx`: the class shares of its test fold among the rows of `idx` (the rule's constant forecast)."""
    yy, ff = y[idx], fold[idx]
    ref = np.zeros((len(idx), k))
    for f in np.unique(ff):
        m = ff == f
        ref[m] = np.bincount(yy[m], minlength=k) / m.sum()
    return ref


def mc_skill(y, fold, k, train_rows=None):
    """Multi-class Brier skill f(P, idx[, w]) on the rows `idx`: against each test fold's own shares, or against
    the per-test reference rows `train_rows` (the published training-share reference)."""
    def f(P, idx, w=None):
        ref = own_share_rows(y, fold, idx, k) if train_rows is None else train_rows[idx]
        b_ref = brier_multiclass(ref, y[idx])
        return None if b_ref == 0 else 1.0 - brier_multiclass(P[idx], y[idx]) / b_ref
    return f


def binary_skill_rule(y, fold):
    """Binary Brier skill f(p, idx[, w]) against each test fold's own flaky share among the rows `idx`."""
    def f(p, idx, w=None):
        yy, ff = np.asarray(y, float)[idx], fold[idx]
        r = np.zeros(len(idx))
        for g in np.unique(ff):
            m = ff == g
            r[m] = yy[m].mean()
        b_ref = float(np.mean((r - yy) ** 2))
        return None if b_ref == 0 else 1.0 - float(np.mean((p[idx] - yy) ** 2)) / b_ref
    return f


class _Keep:
    """`two_level.py`'s `sink`: keeps each run's cells and raw resample values (signs and 90% intervals are read
    from them)."""

    def __init__(self):
        self.runs = []

    def __call__(self, cells, result):
        self.runs.append((cells, result))


def reproflake_setup():
    per_category, context_score = _module("per_category"), _module("context_score")
    reproflake_scores = per_category._module("reproflake_scores")
    panel, data = per_category.reproflake_panel(reproflake_scores)
    if list(panel.ids) != list(data.ids):
        raise SystemExit("ReproFlake: panel and data orders differ")
    models = two_level.reproflake_units(per_category, context_score, reproflake_scores, panel, data)
    k = len(reproflake_scores.CATS)
    train_rows = np.stack([data.train_share[f] for f in data.fold])
    stats = {"published": mc_skill(data.y, data.fold, k, train_rows), "rule": mc_skill(data.y, data.fold, k)}
    cells = [two_level.Cell(("reproflake_scores", "reproflake", name, m, s, "level"), st, mod, ref=ZERO)
             for name, ms in models.items() for m, mod in ms.items() for s, st in stats.items()]
    units = [u for ms in models.values() for mod in ms.values() for u in mod.units]
    return cells, units, data.groups, len(data.ids)


def check_reproflake(rows):
    pub = json.loads((ROOT / "results/reproflake/scores/scores.json").read_text(encoding="utf-8"))
    bad = []
    for r in rows:
        _, _, name, m, s, _ = r["key"]
        if s != "published":
            continue
        if name == "Length-only":
            want = [pub["baselines"]["length"]["brier_skill"]]
        else:
            mod = pub["models"][name]
            want = [mod["per_seed"][str(sd)][m]["all"]["brier_skill"] for sd in mod["seeds"]][:len(r["per_unit"])]
        got = [u["point"] for u in r["per_unit"]]
        if len(got) != len(want) or not all(two_level.close(a, b) for a, b in zip(got, want)):
            bad.append((r["key"], got, want))
    two_level.enforce(bad, "ReproFlake Brier skill")


def context_setup(ds):
    context_score = _module("context_score")
    if ds == "reproflake":
        groups, n, stats, kev, jev, length = two_level.context_reproflake(context_score, context_score.reproflake_scores)
        data = context_score.reproflake_scores.Data()
        own = {"brier_skill": stats["brier_skill"], "brier_skill_rule": mc_skill(data.y, data.fold, len(context_score.reproflake_scores.CATS))}
    else:
        groups, n, stats, kev, jev, length = two_level.context_idoft(context_score)
        by_id = {r["test_id"]: r for r in context_score.LOADERS["idoft"]()}
        order = context_score.laya_sweeps.pooled_probs(context_score.KEV["idoft"][0], by_id, context_score.SEEDS[0], "platt")[0]   # context_idoft's row order
        y = np.array([by_id[t]["label_binary"] for t in order])
        fold_of = context_score.load_folds("idoft")["fold_of"]
        fold = np.array([fold_of[t] for t in order])
        own = {"brier_skill": stats["brier_skill"], "brier_skill_rule": binary_skill_rule(y, fold)}
    cells = two_level.context_cells(context_score, ds, own, kev, jev, length)
    for side, name in ((kev, "Kev-4B"), (jev, "Jev")):
        for arm, ms in side.items():
            for m, mod in ms.items():
                for s, f in own.items():
                    cells.append(two_level.Cell(("context", ds, name, m, s, f"level:{arm}"), two_level._idx_stat(f), mod, ref=ZERO))
    for arm, mod in length.items():
        for s, f in own.items():
            cells.append(two_level.Cell(("context", ds, "Length-only", "raw", s, f"level:{arm}"), two_level._idx_stat(f), mod, ref=ZERO))
    units = [u for side in (kev, jev) for ms in side.values() for mod in ms.values() for u in mod.units]
    return cells, units, groups, n


def check_context(rows):
    """The published-reference difference rows against the two-level context rows: points, both intervals, per-seed
    intervals."""
    pub = {tuple(r["key"]): r for r in json.loads((two_level.OUT / "context.json").read_text(encoding="utf-8"))["rows"]}
    bad, n = [], 0
    for r in rows:
        key = tuple(r["key"])
        if key[4] != "brier_skill" or key[5].startswith("level:"):
            continue
        p = pub[key]
        n += 1
        if not two_level.close(r["point"], p["point"]):
            bad.append((key, "point"))
        for which in ("old", "new"):
            two_level.same_interval(r[which], p[which], (*key, which), bad)
        for i, (a, b) in enumerate(zip(r.get("per_unit", []), p.get("per_unit", []))):
            two_level.same_interval(a, b, (*key, i), bad)
    ds = {r["key"][1] for r in rows}
    if n != sum(1 for k in pub if k[4] == "brier_skill" and k[1] in ds):
        bad.append(("context", "row count", n))
    two_level.enforce(bad, "context Brier skill against the two-level rows")


def transfer_setup(transfer_score, datasets, variant, src_name, tgt_name):
    cells, units_all, tgt, src_groups = two_level.transfer_direction(transfer_score, datasets[src_name], datasets[tgt_name], variant)
    k = len(transfer_score.MAPPED)
    train_rows = np.stack([tgt.train_share[f] for f in tgt.f])
    stats = {"published": mc_skill(tgt.y, tgt.f, k, train_rows), "rule": mc_skill(tgt.y, tgt.f, k)}
    out = []
    for c in cells:
        _, v, s, t, model, m, cmp_ = c.key
        arm = {"transfer_minus_floor": "transfer", "in_dataset_minus_floor": "in_dataset"}.get(cmp_)
        if arm:
            out += [two_level.Cell(("category_transfer", v, s, t, model, m, sn, arm), st, c.a, ref=ZERO) for sn, st in stats.items()]
    return out, units_all, tgt, src_groups


def check_transfer(rows):
    pub = json.loads((ROOT / "results/category_transfer/transfer.json").read_text(encoding="utf-8"))
    bad = []
    for r in rows:
        _, variant, src, tgt, model, m, s, arm = r["key"]
        if s != "published":
            continue
        d = pub[variant][f"{src}_to_{tgt}"]
        if model in d["models"]:
            mod = d["models"][model]
            want = [mod["per_seed"][str(sd)][m][arm]["brier_skill"] for sd in mod["seeds"]]
        else:
            want = [d["hosted"][model][m][arm]["brier_skill"]]
        got = [u["point"] for u in r["per_unit"]]
        if len(got) != len(want) or not all(two_level.close(a, b) for a, b in zip(got, want)):
            bad.append((r["key"], got, want))
    two_level.enforce(bad, "category transfer Brier skill")


def _pairs(rows, keep):
    """Each published-reference row with its rule twin: {key without the stat: (published row, rule row)}."""
    by = {}
    for j, r in enumerate(rows):
        stat_pos = 4 if r["key"][0] in ("reproflake_scores", "context") else 6
        s = r["key"][stat_pos]
        side = "rule" if s in ("rule", "brier_skill_rule") else "published"
        base = tuple(x for i, x in enumerate(r["key"]) if i != stat_pos)
        by.setdefault(base, {})[side] = j
    return {b: (v["published"], v["rule"]) for b, v in by.items() if len(v) == 2 and keep(b)}


def is_difference(base):
    """The context experiment's paired differences; every other Brier skill cell is one arm against zero."""
    return base[0] == "context" and not str(base[-1]).startswith("level:")


def sign_and_tost(part_rows, kept):
    """Per published/rule pair of difference cells: resamples whose sign differs (the reference ratio is common to
    both sides of a pair within a resample, so none should), and the rule's 90% interval against ±SESOI."""
    out = []
    for cells, (point, _, new, old, _) in kept.runs:
        index = {tuple(c.key): j for j, c in enumerate(cells)}
        rows = [r for r in part_rows if tuple(r["key"]) in index]
        for base, (a, b) in _pairs(rows, is_difference).items():
            ja, jb = index[tuple(rows[a]["key"])], index[tuple(rows[b]["key"])]
            for which, arr in (("old", old), ("new", new)):
                x, z = arr[:, ja], arr[:, jb]
                ok = ~np.isnan(x) & ~np.isnan(z)
                out.append({"base": list(base), "which": which,
                            "sign_flips": int(np.sum(np.sign(x[ok]) != np.sign(z[ok]))), "n": int(ok.sum())})
            lo90, hi90 = np.quantile(old[:, jb][~np.isnan(old[:, jb])], [0.05, 0.95])
            out[-1].update({"rule_point": float(point[jb]), "rule_ci90_old": [float(lo90), float(hi90)],
                            "tost": "equivalent" if -SESOI_BRIER < lo90 and hi90 < SESOI_BRIER else
                                    "different" if rows[b]["old"]["lo"] > 0 or rows[b]["old"]["hi"] < 0 else
                                    "inconclusive"})
    return out


def run_brier(workers=two_level.WORKERS, n_resamples=two_level.N_RESAMPLES, out=OUT):
    kept, rows, refits = _Keep(), [], []

    def go(name, cells, units, groups, n, draws=None, check=None):
        refits.extend(two_level.check_refit(u, f"{name}") for u in units)
        idx, ws = two_level.project_draws(groups)
        print(name, flush=True)
        part = two_level.summarize(cells, *two_level.resample_all(cells, draws or (lambda r: (idx[r], {"main": ws[r]})), n,
                                                      workers, n_resamples, kept))
        if check and n_resamples == two_level.N_RESAMPLES:
            check(part)
        rows.extend(part)

    go("ReproFlake scores", *reproflake_setup(), check=check_reproflake)
    for ds in ("reproflake", "idoft"):
        go(f"context {ds}", *context_setup(ds), check=check_context)
    transfer_score = _module("category_transfer_score")
    datasets = {n: transfer_score.Dataset(n) for n in ("flakebench", "reproflake")}
    t_rows = []
    for variant in transfer_score.VARIANTS:
        for src, tgt in (("flakebench", "reproflake"), ("reproflake", "flakebench")):
            cells, units, target, src_groups = transfer_setup(transfer_score, datasets, variant, src, tgt)
            idx, ws = two_level.project_draws(target.groups)
            _, ws_src = two_level.project_draws(src_groups)
            before = len(rows)
            go(f"transfer {variant} {src} -> {tgt}", cells, units, target.groups, len(target.ids),
               lambda r: (idx[r], {"main": ws[r], "source": ws_src[r]}))
            t_rows += rows[before:]
    if n_resamples == two_level.N_RESAMPLES:
        check_transfer(t_rows)
    result = {"part": "brier", "resamples": n_resamples, "draw_seed": two_level.DRAW_SEED,
              "refit_max_abs_diff": max(refits), "checked_against_published": n_resamples == two_level.N_RESAMPLES,
              "rows": rows, "differences": sign_and_tost(rows, kept)}
    write("brier", result, out)
    return result


# ---------------------------------------------------------------- MCC

def mcc_counts(tp, fp, fn, tn):
    den = np.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))
    return None if den == 0 else float((tp * tn - fp * fn) / den)


def best_cut(score, y):
    """(cut, MCC): the validation cut (flag score >= cut) with the highest MCC, the highest cut among ties. Every
    distinct score is a candidate; with one class only, (None, None)."""
    s, y = np.asarray(score, float), np.asarray(y, int)
    pos = int(y.sum())
    if pos in (0, len(y)):
        return None, None
    order = np.argsort(-s, kind="mergesort")
    ss, yy = s[order], y[order]
    last = np.r_[np.nonzero(np.diff(ss))[0], len(ss) - 1]
    tp = np.cumsum(yy)[last].astype(float)
    fp = (last + 1) - tp
    fn, tn = pos - tp, (len(y) - pos) - fp
    den = np.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))
    mcc = np.where(den > 0, (tp * tn - fp * fn) / np.where(den > 0, den, 1.0), 0.0)
    g = int(np.argmax(mcc))
    return float(ss[last[g]]), float(mcc[g])


def confusion(flag, y):
    flag, y = np.asarray(flag, bool), np.asarray(y, bool)
    return np.array([np.sum(flag & y), np.sum(flag & ~y), np.sum(~flag & y), np.sum(~flag & ~y)], float)


def budget_confusion(usefulness, score, y, fold=None, frac=BUDGET):
    """Expected (tp, fp, fn, tn) when reviewing the top `frac` (`usefulness.py`'s Budget: the tied group at the cut in
    proportion); with `fold`, the top `frac` of each test fold, summed."""
    b, y = usefulness.Budget(score), np.asarray(y, float)
    weights = [np.ones(len(y))] if fold is None else [(fold == k).astype(float) for k in np.unique(fold)]
    tp = n = 0.0
    for w in weights:
        f, m = b.found(y, w, frac)
        tp, n = tp + f, n + m
    pos = float(y.sum())
    return np.array([tp, n - tp, pos - tp, len(y) - n - (pos - tp)])


def threshold_mcc(test_score, y, fold, val_score, val_y):
    """{fold: cut}, per-fold test MCC, their mean, and the pooled MCC of the per-fold flags."""
    cuts, per, flags = {}, {}, np.zeros(len(y), bool)
    for k in sorted(val_score):
        cut, _ = best_cut(val_score[k], val_y[k])
        m = fold == k
        flags[m] = test_score[m] >= cut if cut is not None else False
        cuts[int(k)] = cut
        per[int(k)] = mcc_counts(*confusion(flags[m], y[m]))
    vals = [v for v in per.values() if v is not None]
    return {"cuts": cuts, "per_fold": per, "fold_mean": float(np.mean(vals)) if vals else None,
            "pooled": mcc_counts(*confusion(flags, y))}


def baseline_scores(dataset, name, ids, fold, folds):
    """Length-only and length + surface features refitted per fold exactly as `length_baselines.py` fits them, scored
    on that fold's test and validation tests (it saved test predictions only)."""
    length_baselines = _module("length_baselines")
    from src.data.inputs import model_input
    recs = {r["test_id"]: r for r in (length_baselines.load_flakebench() if dataset == "flakebench" else length_baselines.load_idoft())}
    texts = [str(model_input(recs[t])) for t in ids]
    X = np.array([length_baselines.length_features(t) for t in texts], float)
    if name != "Length-only":
        X = np.hstack([X, np.array([length_baselines.boundary_features(t) for t in texts], float)])
    y = np.array([recs[t]["label_binary"] for t in ids])
    pos = {t: i for i, t in enumerate(ids)}
    test, val = np.zeros(len(ids)), {}
    for k in range(1, 5):
        vset = set(folds["validation"][str(k)])
        train = np.array([f != k and t not in vset for t, f in zip(ids, fold)])
        vi = np.array([pos[t] for t in sorted(vset)])
        p = length_baselines.fit_predict(X, y, train, np.concatenate([np.flatnonzero(fold == k), vi]))
        nt = int((fold == k).sum())
        test[fold == k] = p[:nt]
        val[k] = dict(zip(sorted(vset), p[nt:]))
    return test, val


def run_mcc(out=OUT):
    usefulness, zeroshot = _module("usefulness"), _module("hosted_zeroshot_score")
    result = {"part": "mcc", "budget": BUDGET, "datasets": {}}
    bad = []
    for ds, rows in usefulness.DETECTION.items():
        ids, y, groups, fold = usefulness.detection_panel(ds)
        folds = usefulness.load_folds(ds)
        label = {t: v for t, v in zip(ids, y)}
        val_y = {k: np.array([label[t] for t in sorted(folds["validation"][str(k)])], int) for k in range(1, 5)}
        models = {}
        for family, name, src in rows:
            per = {}
            if src[0] == "run":
                for s in src[3]:
                    m = usefulness.run_scores(src[1], src[2], s)
                    v = {}
                    for k in range(1, 5):
                        rr = {r["test_id"]: r["probs"] for r in
                              usefulness._read_jsonl(usefulness.RUNS / src[1] / f"fold{k}_seed{s}" / "predictions_val.jsonl")}
                        tv = sorted(folds["validation"][str(k)])
                        v[k] = np.array([rr[t][1] if src[2] == "binary" else 1.0 - rr[t][0] for t in tv], float)
                    per[str(s)] = (np.array([m[t] for t in ids], float), v)
            elif src[0] == "hosted":
                m = usefulness.hosted_scores(src[1], src[2], zeroshot)
                per["zero-shot"] = (np.array([m[t] for t in ids], float),
                                    {k: np.array([m[t] for t in sorted(folds["validation"][str(k)])], float)
                                     for k in range(1, 5)})
            else:
                test, val = baseline_scores(ds, name, ids, fold, folds)
                saved = usefulness.csv_scores(src[1])
                d = float(np.max(np.abs(test - np.array([saved[t] for t in ids]))))
                if d > CHECK_TOL:
                    bad.append((ds, name, d))
                per["fit"] = (test, {k: np.array([val[k][t] for t in sorted(folds["validation"][str(k)])], float)
                                     for k in range(1, 5)})
            seeds = {}
            for s, (score, v) in per.items():
                th = threshold_mcc(score, y, fold, v, val_y)
                seeds[s] = {"budget_pooled": mcc_counts(*budget_confusion(usefulness, score, y)),
                            "budget_per_fold": mcc_counts(*budget_confusion(usefulness, score, y, fold)),
                            "threshold_fold_mean": th["fold_mean"], "threshold_pooled": th["pooled"],
                            "threshold_per_fold": th["per_fold"], "cuts": th["cuts"]}
            summary = {}
            for key in ("budget_pooled", "budget_per_fold", "threshold_fold_mean", "threshold_pooled"):
                vals = [x[key] for x in seeds.values() if x[key] is not None]
                summary[key] = {"mean": float(np.mean(vals)) if vals else None,
                                "sd": float(np.std(vals, ddof=1)) if len(vals) > 1 else None, "n": len(vals)}
            models[name] = {"family": family, "seeds": list(seeds), "per_seed": seeds, "summary": summary}
            print(f"  MCC {ds} {name}: budget {summary['budget_pooled']['mean']:.3f}, "
                  f"threshold {summary['threshold_fold_mean']['mean']:.3f}", flush=True)
        result["datasets"][ds] = {"n": len(ids), "n_flaky": int(y.sum()), "models": models}
    two_level.enforce(bad, "baseline refits against the saved length-baseline test predictions")
    write("mcc", result, out)
    return result


# ---------------------------------------------------------------- prevalence

def run_prevalence(out=OUT):
    prevalence = _module("prevalence")
    folds = prevalence.load_folds("flakebench")
    by_id = {r["test_id"]: r for r in prevalence.LOADERS["flakebench"]()}
    labels = {t: r["label_binary"] for t, r in by_id.items()}
    sizes, train_share = [], {}
    for k in prevalence.FOLDS:
        sizes.append(sum(1 for f in folds["fold_of"].values() if f == k))
        val = set(folds["validation"][str(k)])
        train_share[k] = float(np.mean([labels[t] for t, f in folds["fold_of"].items() if f != k and t not in val]))
    edges = np.r_[0, np.cumsum(sizes)]
    r_train = np.concatenate([np.full(n, train_share[k]) for n, k in zip(sizes, prevalence.FOLDS)])
    base = prevalence.draw_metrics

    def skill(p, y, r):
        b_ref = float(np.mean((r - y) ** 2))
        return None if b_ref == 0 else 1.0 - float(np.mean((p - y) ** 2)) / b_ref

    def draw_metrics(p, y):
        """The prevalence experiment's per-draw metrics, plus Brier skill under the rule and at the training share.
        A pooled draw is folds 1-4 in order, each its own test count (`prevalence.score_source`)."""
        if len(y) != edges[-1]:
            raise SystemExit(f"prevalence: draw of {len(y)} tests, expected {edges[-1]}")
        y = np.asarray(y, float)
        r_rule = np.concatenate([np.full(b - a, y[a:b].mean()) for a, b in zip(edges[:-1], edges[1:])])
        return {**base(p, y), "brier_skill_rule": skill(p, y, r_rule), "brier_skill_train": skill(p, y, r_train)}

    prevalence.draw_metrics = draw_metrics
    prevalence.METRICS = tuple(prevalence.METRICS) + ("brier_skill_rule", "brier_skill_train")
    shares, drawn = prevalence.load(prevalence.ROOT / prevalence.RESAMPLE_DIR / "flakebench.npz")
    pub = json.loads((prevalence.OUT / "prevalence.json").read_text(encoding="utf-8"))
    models, bad = {}, []

    def score(key, label, kind, seed, src):
        s = prevalence.summarise(prevalence.score_source(src, labels, drawn, shares), shares)
        models.setdefault(key, {"label": label, "kind": kind, "per_seed": {}})["per_seed"][seed] = s["per_share"]
        ref = pub["models"][key]["per_seed"][seed]["per_share"]
        for sh, d in s["per_share"].items():
            for m, mets in d["methods"].items():
                for x in prevalence.ROBUST + ("brier_skill",):
                    for q in ("mean", "lo", "hi"):
                        if not two_level.close(mets[x][q], ref[sh]["methods"][m][x][q]):
                            bad.append((key, seed, sh, m, x, q))
        print(f"  prevalence {label} {seed}", flush=True)

    for run, label in prevalence.RUN_MODELS.items():
        for seed in prevalence.SEEDS:
            if prevalence.laya_sweeps.complete(run, seed):
                score(run, label, "trained", str(seed), prevalence.run_folds(run, seed, by_id, "binary"))
    for name, (question, label) in prevalence.HOSTED.items():
        score(name, label, "zero-shot", "zero-shot", prevalence.hosted_folds(name, question, by_id, folds))
    two_level.enforce(bad, "prevalence against the published draws")
    result = {"part": "prevalence", "shares": [float(s) for s in shares], "n_draws": int(drawn[1][1].shape[1]),
              "train_share": train_share, "checked_against_published": True, "models": models}
    write("prevalence", result, out)
    return result


def robustness(per_seed, shares, method):
    """The criterion (project decision, 2026-11-03): robust at a share when the rule's Brier skill draw interval
    lies above zero on every seed; robust to prevalence when that holds at every share."""
    at = {}
    for sh in shares:
        cells = [s[str(sh)]["methods"][method]["brier_skill_rule"] for s in per_seed.values()
                 if method in s[str(sh)]["methods"]]
        at[str(sh)] = bool(cells) and all(c["lo"] > 0 for c in cells)
    return {"at_share": at, "robust": all(at.values()), "shares_robust": [s for s, v in at.items() if v]}


# ---------------------------------------------------------------- output

def write(part, result, out=OUT):
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{part}.json").write_text(json.dumps(result, indent=1, default=float) + "\n", encoding="utf-8")


def _f(x, nd=3):
    return "—" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:+.{nd}f}" if x < 0 else f"{x:.{nd}f}"


def _iv(s, nd=3):
    return f"{_f(s['point'], nd)} [{_f(s['lo'], nd)}, {_f(s['hi'], nd)}]"


def _seeds(row):
    pts = [u["point"] for u in row.get("per_unit", [])]
    if len(pts) > 1:
        return f"{np.mean(pts):.3f} ± {np.std(pts, ddof=1):.3f}"
    return _f(row["point"])


def brier_tables(b):
    rows = b["rows"]
    L = []
    pairs = _pairs(rows, lambda base: True)

    def table(title, select, note):
        L.extend([f"### {title}", "", note, "",
                  "| Cell | Method | Published reference | Rule (own fold shares) | Rule, 95% interval (published / two-level) "
                  "| k/3 above / below | Verdict, published → rule |", "|---|---|---|---|---|---|---|"])
        for base, (a, c) in pairs.items():
            if not select(base):
                continue
            ra, rc = rows[a], rows[c]
            mi = 5 if base[0] == "category_transfer" else 3                     # the method's place in the key without its statistic
            label = " / ".join(str(x).replace("level:", "") for i, x in enumerate(base) if i >= 1 and i != mi)
            L.append(f"| {label} | {base[mi]} | {_seeds(ra)} | "
                     f"{_seeds(rc)} | {_iv(rc['old'])} / {_iv(rc['new'])} | {rc.get('k_above', '—')} / "
                     f"{rc.get('k_below', '—')} | {ra.get('old_verdict', '—')} → {rc.get('old_verdict', '—')} |")
        L.append("")

    table("ReproFlake four-way: each model's Brier skill against zero", lambda base: base[0] == "reproflake_scores",
          "Published reference: each fold's training shares. Rule: each test fold's own shares. Trained models: seed "
          "mean ± SD; Jev: run 1 (the published answers), its repeat run enters the two-level interval.")
    table("Context experiment, ReproFlake: arms against zero and context effects",
          lambda base: base[0] == "context" and base[1] == "reproflake",
          "Published reference: each fold's training shares. Differences are context minus test only (Kev-4B, "
          "length-only) and Jev's three (context, the sentence, combined).")
    table("Context experiment, IDoFT (binary): arms against zero and context effects",
          lambda base: base[0] == "context" and base[1] == "idoft",
          "Published reference: the pooled flaky share. Rule: each test fold's own flaky share.")
    table("Category transfer: transfer and in-dataset arms against zero", lambda base: base[0] == "category_transfer",
          "Published reference: the target's training shares over the mapped classes (ID, OD, TD).")
    return L


def report(out=OUT):
    present = {p: json.loads((out / f"{p}.json").read_text(encoding="utf-8")) for p in PARTS if (out / f"{p}.json").exists()}
    L = ["# Metric definitions checked in code", "",
         "`python scripts/metric_definitions.py {brier,mcc,prevalence,report}`. Brier skill's reference follows "
         "the rule fixed on 2026-11-01: each test fold's own share, and for categories each category's share in that "
         "fold. Training-share skill is shown beside it for ReproFlake, the category transfer and the prevalence "
         "experiments (2026-11-03). The second preliminary analysis keeps its published numbers.", "", "## Definitions in the code", "",
         "| What | Where | Definition |", "|---|---|---|"]
    L += [f"| {w} | `{f}:{n}` | {d} |" for w, f, n, _, d in DEFINITIONS]
    L.append("")
    summary = {"parts": sorted(present)}
    if "brier" in present:
        b = present["brier"]
        L += ["## Brier skill under the rule", "",
              f"{b['resamples']:,} project resamples (the published draws). Intervals: published = project-only with the "
              "published fits; two-level = projects, seeds and Jev's runs drawn and calibrators refitted (`two_level.py`). "
              "The published-reference rows reproduce the ReproFlake scores, the two-level context rows and the "
              "category transfer exactly (the part stops otherwise). A "
              "fine-tuned verdict needs 3/3 seeds, as published.", ""]
        L += brier_tables(b)
        diffs = b["differences"]
        flips = sum(d["sign_flips"] for d in diffs)
        L += ["### Differences: signs and equivalence", "",
              f"Within each resample both sides of a difference share one reference, so switching reference rescales "
              f"the difference without changing its sign: {flips} sign changes over "
              f"{sum(d['n'] for d in diffs):,} resample values. Zero-exclusion verdicts of differences therefore "
              "cannot move; claims of skill above zero and comparisons against a fixed size can.", "",
              "| Difference | Rule point | Rule 90% interval | Against ±0.04 |", "|---|---|---|---|"]
        for d in diffs:
            if d["which"] == "new" and "tost" in d:
                L.append(f"| {' / '.join(str(x) for x in d['base'][1:])} | {_f(d['rule_point'])} | "
                         f"[{_f(d['rule_ci90_old'][0])}, {_f(d['rule_ci90_old'][1])}] | {d['tost']} |")
        L.append("")
        moved = [r for r in b["rows"] if "old_verdict" in r]
        summary["brier"] = {"sign_flips": flips,
                            "verdict_changes": [list(base) for base, (a, c) in _pairs(b["rows"], lambda base: True).items()
                                                if b["rows"][a].get("old_verdict") != b["rows"][c].get("old_verdict")],
                            "cells": len(moved)}
        L += [f"**Verdicts that move with the reference (published rule):** {len(summary['brier']['verdict_changes'])}.", ""]
        L += [f"- {' / '.join(str(x) for x in v)}" for v in summary["brier"]["verdict_changes"]] + [""]
    if "mcc" in present:
        m = present["mcc"]
        L += ["## MCC", "",
              "Validation-fixed threshold: per fold and seed, the score cut with the highest MCC on that fold's "
              "validation tests, applied to its test fold (a monotone calibration leaves it unchanged, so one value "
              "per model). Top 5%: the usefulness budget on the pooled ranking (tied group at the cut in proportion), and per "
              "fold beside. The published MCC column is at 0.5 on the probabilities (`src/eval/metrics.py:165`).", "",
              "| Dataset | Model | Threshold, fold mean | Threshold, pooled | Top 5%, pooled | Top 5%, per fold |",
              "|---|---|---|---|---|---|"]
        ms = lambda s: "—" if s["mean"] is None else (f"{s['mean']:.3f} ± {s['sd']:.3f}" if s["sd"] is not None else f"{s['mean']:.3f}")
        for ds, d in m["datasets"].items():
            for name, r in d["models"].items():
                s = r["summary"]
                L.append(f"| {ds} | {name} | {ms(s['threshold_fold_mean'])} | {ms(s['threshold_pooled'])} | "
                         f"{ms(s['budget_pooled'])} | {ms(s['budget_per_fold'])} |")
        L.append("")
    if "prevalence" in present:
        p = present["prevalence"]
        shares = p["shares"]
        L += ["## Prevalence: one criterion", "",
              "Criterion (project decision, 2026-11-03): robust at a share when Brier skill under the rule (each fold's own share "
              "in the draw) has its 2.5–97.5% draw interval above zero on every seed; robust to prevalence when so at "
              f"every share. {p['n_draws']} pooled draws per share. Training-share skill uses each fold's training "
              "portion (" + ", ".join(f"fold {k} {v:.4f}" for k, v in p["train_share"].items()) + ").", "",
              "| Model | Method | " + " | ".join(f"{100 * s:g}%: rule / training" for s in shares) +
              " | Robust at | Robust |", "|---|---|" + "---|" * len(shares) + "---|---|"]
        summary["prevalence"] = {}
        for key, mod in p["models"].items():
            per = mod["per_seed"]
            methods = next(iter(per.values()))[str(shares[0])]["methods"]
            for meth in methods:
                rb = robustness(per, shares, meth)
                summary["prevalence"][f"{key}:{meth}"] = rb
                cells = []
                for s in shares:
                    rule = np.mean([x[str(s)]["methods"][meth]["brier_skill_rule"]["mean"] for x in per.values()])
                    tr = np.mean([x[str(s)]["methods"][meth]["brier_skill_train"]["mean"] for x in per.values()])
                    cells.append(f"{_f(float(rule))} / {_f(float(tr))}")
                at = ", ".join(f"{100 * float(s):g}%" for s in rb["shares_robust"]) or "none"
                L.append(f"| {mod['label']} | {METHOD_NAMES.get(meth, meth)} | " + " | ".join(cells) + f" | {at} | {'yes' if rb['robust'] else 'no'} |")
        n_rob = sum(v["robust"] for v in summary["prevalence"].values())
        L += ["", f"**Robust to prevalence under the criterion:** {n_rob} of {len(summary['prevalence'])} model-method rows.", "",
              "Proposed text (the study design and the prevalence figure's caption are edited elsewhere): \"A model is robust to prevalence if its "
              "Brier skill, against a constant forecast at each test fold's own flaky share, stays above zero (draw "
              "interval, every seed) at every flaky share; flaky-class ECE is shown beside it.\"", ""]
    text = "\n".join(L) + "\n"
    (out / "metric_definitions.md").write_text(text, encoding="utf-8")
    (out / "metric_definitions.json").write_text(json.dumps(summary, indent=1, default=float) + "\n", encoding="utf-8")
    print(text)
    return summary


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("part", choices=PARTS + ("report",))
    ap.add_argument("--workers", type=int, default=two_level.WORKERS)
    a = ap.parse_args(argv)
    if a.part == "brier":
        run_brier(a.workers)
    elif a.part == "mcc":
        run_mcc()
    elif a.part == "prevalence":
        run_prevalence()
    else:
        report()


if __name__ == "__main__":
    main()
