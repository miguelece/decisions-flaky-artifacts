"""Statistics for the write-up.

Margins  Cross-dataset margins with intervals. Per model and method (raw, BCTS):
    * FlakeBench flaky-only macro-F1 minus its better floor, categories drawn at each test fold's training shares
      (the per-category results' 1,000 draws, `per_category.py::prior_draws`, recomputed on every resample);
    * ReproFlake four-way macro-F1 minus its better floor, always ID (`reproflake_scores.py::baselines`);
    each paired: model and floor on the same project resample. Then the share of FlakeBench's margin lost on
    ReproFlake (1 - ReproFlake margin / FlakeBench margin) and the margin difference. The two datasets have no
    resampling unit in common, so FlakeBench resample r is paired with ReproFlake resample PAIR[r], a fixed
    permutation (seed PAIR_SEED). A resample whose FlakeBench margin is not positive is dropped from the share.
Sensitivities  Intervals on the ReproFlake sensitivity columns (`results/reproflake/scores/scores.md`
    "Sensitivities"): ReproFlake four-way macro-F1 without the 651 IDoFT-overlap tests, and ID/OD/NIO macro-F1
    on the iDoFT-sourced tests (argmax over those three columns), each with its value, minus length-only and minus always-ID on the same subset.
Ranks  The ranks behind every cross-dataset ranking claim, raw beside BCTS.
Fold AUPRC  Mean category AUPRC pooled against averaged within folds, raw and BCTS, read from the per-category results
    (`results/per_category/per_category.json`); nothing is recomputed.

Models, calibration and test order are `per_category.py`'s (`flakebench_models`, `reproflake_models`): FlakeBench
BCTS keeps an absent class's bias at 0 (project decision, 2026-10-26). Intervals: 1,000 project resamples (seed 20261013), 95% percentile;
a resample is a weight per test. Fine-tuned models: the statistic is the mean over seeds 42-44 on each resample,
and k/3 counts the seeds whose own interval excludes zero with the model ahead. Macro-F1 counts a category with
no test and no prediction on a resample as 0 (sklearn, zero_division=0), as the per-category and ReproFlake results do.

    python scripts/writeup_statistics.py      # -> results/statistics/statistics.{json,md}
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.eval.bootstrap import N_RESAMPLES, project_resamples

OUT = ROOT / "results" / "statistics"
PER_CATEGORY_JSON = ROOT / "results" / "per_category" / "per_category.json"
PAIR_SEED = 20261030
METHODS = ("raw", "bcts")


def _module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


per_category = _module("per_category")


# ---------------------------------------------------------------- weighted macro-F1 for many predictions at once

class F1Bank:
    """Macro-F1 over `cats` of every row of `preds` (label indices, one row per prediction vector) on the tests in
    `keep`, for any test weights: each test counts w[i] times, as when its project is drawn w[i] times."""

    def __init__(self, preds, y, keep, cats):
        keep = np.asarray(keep, bool)
        self.keep, self.cats = keep, list(cats)
        preds, y = np.atleast_2d(preds)[:, keep], np.asarray(y)[keep]
        self.npred = [(preds == c).astype(float) for c in self.cats]
        self.tp = [m * (y == c) for m, c in zip(self.npred, self.cats)]
        self.npos = np.stack([(y == c).astype(float) for c in self.cats])
        self._last = (None, None)

    def macro(self, w):
        if self._last[0] is w:                    # a bank shared by several arms is computed once per resample
            return self._last[1]
        out = self._macro(w)
        self._last = (w, out)
        return out

    def _macro(self, w):
        w = np.asarray(w, float)[self.keep]
        pos = self.npos @ w
        f1 = []
        for tp, npred, p in zip(self.tp, self.npred, pos):
            t, n = tp @ w, npred @ w
            f1.append(np.divide(2 * t, n + p, out=np.zeros_like(t), where=(n + p) > 0))
        return np.mean(f1, axis=0)


def argmax_labels(P, cats):
    """The most probable of `cats` per test (label indices)."""
    cats = np.asarray(cats)
    return cats[np.asarray(P, float)[:, cats].argmax(1)]


def drawn_predictions(panel, n_draws=per_category.N_DRAWS, seed=per_category.DRAW_SEED):
    """`prior_draws`'s draws as a (n_draws, n_tests) label matrix: each flaky test's category drawn at its test
    fold's training shares, from the same generator in the same order, so the mean matches its floor exactly."""
    rng = np.random.default_rng(seed)
    fl = np.nonzero(panel.flaky)[0]
    fold = panel.fold[fl]
    cats = np.asarray(panel.cats)
    out = np.full((n_draws, len(panel.ids)), -1)
    for d in range(n_draws):
        for k in panel.folds:
            m = fold == k
            c = panel.train_counts[k]
            out[d, fl[m]] = rng.choice(cats, m.sum(), p=c / c.sum())
    return out


# ---------------------------------------------------------------- bootstrap summaries

def interval(point, values):
    """{point, lo, hi, dropped} over the resample values (NaN = undefined, dropped)."""
    v = np.asarray(values, float)
    kept = v[~np.isnan(v)]
    lo, hi = np.quantile(kept, [0.025, 0.975]) if len(kept) else (np.nan, np.nan)
    return {"point": None if point is None or np.isnan(point) else float(point), "lo": float(lo), "hi": float(hi),
            "dropped": int(len(v) - len(kept))}


def ahead(s):
    return bool(s["lo"] > 0)


class Arm:
    """One model's prediction rows (one per seed) against a reference on one dataset subset; collects the
    seed-mean value, the reference, their difference and per-seed differences on every resample."""

    def __init__(self, preds_by_seed, ref, y, keep, cats, ref_mean=False):
        """`ref` is an F1Bank on the same tests and categories, shared between arms."""
        self.seeds = list(preds_by_seed)
        self.bank = F1Bank(np.stack([preds_by_seed[s] for s in self.seeds]), y, keep, cats)
        self.ref = ref
        self.ref_mean = ref_mean
        self.draws = []

    def values(self, w):
        m = self.bank.macro(w)
        r = self.ref.macro(w)
        r = float(r.mean()) if self.ref_mean else float(r[0])
        return m, r

    def add(self, w):
        self.draws.append(self.values(w))

    def summary(self, n):
        m0, r0 = self.values(np.ones(n))
        ms = np.stack([d[0] for d in self.draws])
        rs = np.array([d[1] for d in self.draws])
        per_seed = {str(s): interval(m0[i] - r0, ms[:, i] - rs) for i, s in enumerate(self.seeds)}
        return {"value": interval(m0.mean(), ms.mean(1)), "sd": float(np.std(m0, ddof=1)) if len(m0) > 1 else None,
                "reference": interval(r0, rs), "margin": interval(m0.mean() - r0, ms.mean(1) - rs),
                "per_seed_margin": per_seed, "k_ahead": sum(ahead(v) for v in per_seed.values()),
                "margin_draws": (ms.mean(1) - rs).tolist()}


def run_arms(arms, groups, n):
    for idx in project_resamples(groups):
        w = np.bincount(idx, minlength=n).astype(float)
        for a in arms:
            a.add(w)


def margin_share_lost(fb_draws, rf_draws, fb_point, rf_point, pair):
    """1 - ReproFlake margin / FlakeBench margin, on paired resamples; resamples whose FlakeBench margin is not
    positive are dropped (the share is undefined there). Also the difference of the margins."""
    fb, rf = np.asarray(fb_draws, float), np.asarray(rf_draws, float)[pair]
    share = np.where(fb > 0, 1 - rf / np.where(fb > 0, fb, 1.0), np.nan)
    point = 1 - rf_point / fb_point if fb_point > 0 else np.nan
    return {"share_lost": interval(point, share), "difference": interval(fb_point - rf_point, fb - rf)}


# ---------------------------------------------------------------- fold AUPRC from the per-category results

def fold_auprc_table(per_category_result):
    """Per dataset, model and method: mean category AUPRC pooled, and the mean of the per-category fold averages
    (on flaky tests only as well, where the dataset has non-flaky tests)."""
    out = {}
    for ds, d in per_category_result["datasets"].items():
        cats = list(d["facts"])
        out[ds] = {}
        for name, m in d["models"].items():
            row = {}
            for meth in METHODS:
                if meth not in m:
                    continue
                s = m[meth]
                r = {"pooled": s["mean_auprc"]["point"],
                     "fold_mean": float(np.mean([s[f"{c}|auprc_fold_mean"]["point"] for c in cats]))}
                if "mean_auprc_flaky_only" in s:
                    r["pooled_flaky_only"] = s["mean_auprc_flaky_only"]["point"]
                    r["fold_mean_flaky_only"] = float(np.mean([s[f"{c}|auprc_flaky_only_fold_mean"]["point"]
                                                               for c in cats]))
                row[meth] = r
            out[ds][name] = row
    return out


# ---------------------------------------------------------------- main

def ranks(points):
    """{name: rank} by descending point, 1 = best; models without a value are left out."""
    order = sorted((v, k) for k, v in points.items() if v is not None)[::-1]
    return {k: i + 1 for i, (_, k) in enumerate(order)}


def main(out_dir=OUT):
    fb_panel, by_id, folds = per_category.flakebench_panel()
    fb_models = per_category.flakebench_models(fb_panel, by_id, folds, default=False)
    reproflake_scores = per_category._module("reproflake_scores")
    rf_panel, data = per_category.reproflake_panel(reproflake_scores)
    rf_models = per_category.reproflake_models(rf_panel, data, reproflake_scores)
    rf_all = np.ones(len(rf_panel.ids), bool)
    ID = rf_panel.labels.index("ID")
    idoft_cats = [rf_panel.labels.index(c) for c in ("ID", "OD", "NIO")]
    always_id = np.full((1, len(rf_panel.ids)), ID)

    fb_floor = F1Bank(drawn_predictions(fb_panel), fb_panel.y, fb_panel.flaky, fb_panel.cats)
    fb_arms, rf_arms = {}, {}
    for name, m in fb_models.items():
        for meth in METHODS:
            preds = {s: argmax_labels(d[meth], fb_panel.cats) for s, d in m["per_seed"].items()}
            fb_arms[name, meth] = Arm(preds, fb_floor, fb_panel.y, fb_panel.flaky, fb_panel.cats, ref_mean=True)
    length_P = rf_models["Length-only"]["per_seed"]["fit"]["raw"]
    subsets = {"all": (rf_all, rf_panel.cats), "without_idoft_overlap": (data.no_overlap, rf_panel.cats),
               "idoft_three_way": (data.idoft_three, idoft_cats)}
    refs = {sub: {"floor": F1Bank(always_id, rf_panel.y, keep, cats),
                  "length": F1Bank(argmax_labels(length_P, cats)[None], rf_panel.y, keep, cats)}
            for sub, (keep, cats) in subsets.items()}
    for name, m in rf_models.items():
        for meth in METHODS:
            if not all(meth in d for d in m["per_seed"].values()):
                continue
            for sub, (keep, cats) in subsets.items():
                preds = {s: argmax_labels(d[meth], cats) for s, d in m["per_seed"].items()}
                rf_arms[name, meth, sub, "floor"] = Arm(preds, refs[sub]["floor"], rf_panel.y, keep, cats)
                if sub != "all" and name != "Length-only":
                    rf_arms[name, meth, sub, "length"] = Arm(preds, refs[sub]["length"], rf_panel.y, keep, cats)
    print("resampling FlakeBench", flush=True)
    run_arms(fb_arms.values(), fb_panel.groups, len(fb_panel.ids))
    print("resampling ReproFlake", flush=True)
    run_arms(rf_arms.values(), rf_panel.groups, len(rf_panel.ids))
    fb = {k: a.summary(len(fb_panel.ids)) for k, a in fb_arms.items()}
    rf = {k: a.summary(len(rf_panel.ids)) for k, a in rf_arms.items()}

    pair = np.random.default_rng(PAIR_SEED).permutation(N_RESAMPLES)
    margins = {}
    for meth in METHODS:
        rows = {}
        for name in rf_models:
            if name == "Length-only":
                continue
            r = rf.get((name, meth, "all", "floor"))
            f = fb.get((name, meth))
            row = {"flakebench": None if f is None else {k: f[k] for k in ("value", "sd", "reference", "margin", "k_ahead")},
                   "reproflake": None if r is None else {k: r[k] for k in ("value", "sd", "reference", "margin", "k_ahead")}}
            # The share is a ratio over FlakeBench's margin: only shown where that margin's interval excludes zero.
            if f is not None and r is not None and f["margin"]["lo"] > 0:
                row.update(margin_share_lost(f["margin_draws"], r["margin_draws"], f["margin"]["point"],
                                             r["margin"]["point"], pair))
            rows[name] = row
        margins[meth] = {"rows": rows,
                    "rank_flakebench": ranks({n: (r["flakebench"] or {}).get("value", {}).get("point") for n, r in rows.items()}),
                    "rank_reproflake": ranks({n: (r["reproflake"] or {}).get("value", {}).get("point") for n, r in rows.items()})}

    sensitivities = {}
    for meth in METHODS:
        sensitivities[meth] = {}
        for name in rf_models:
            row = {}
            for sub in ("without_idoft_overlap", "idoft_three_way"):
                fl = rf.get((name, meth, sub, "floor"))
                if fl is None:
                    continue
                ln = rf.get((name, meth, sub, "length"))
                row[sub] = {"value": fl["value"], "sd": fl["sd"], "minus_floor": fl["margin"], "k_floor": fl["k_ahead"],
                            "floor": fl["reference"]}
                if ln is not None:
                    row[sub].update({"minus_length": ln["margin"], "k_length": ln["k_ahead"]})
            if row:
                sensitivities[meth][name] = row
    sensitivities_n = {"without_idoft_overlap": int(data.no_overlap.sum()),
                       "idoft_three_way": int(data.idoft_three.sum())}

    result = {"resamples": N_RESAMPLES, "pair_seed": PAIR_SEED,
              "fb_floor_point": float(fb_floor.macro(np.ones(len(fb_panel.ids))).mean()),
              "margins": margins, "sensitivities": sensitivities, "sensitivities_n": sensitivities_n,
              "fold_auprc": fold_auprc_table(json.loads(PER_CATEGORY_JSON.read_text(encoding="utf-8")))}
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "statistics.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    (out_dir / "statistics.md").write_text(render(result) + "\n", encoding="utf-8")
    print(render(result))
    return result


# ---------------------------------------------------------------- report

def c(s, nd=3, sign=False):
    """'point [lo, hi]', '†n' for dropped resamples."""
    if s is None or s.get("point") is None:
        return "—"
    f = f"{{:{'+' if sign else ''}.{nd}f}}"
    out = f"{f.format(s['point'])} [{f.format(s['lo'])}, {f.format(s['hi'])}]"
    return out + (f" †{s['dropped']}" if s.get("dropped") else "")


def _k(row, key, kind):
    return f" {row[key]}/3" if kind else ""


def render(r):
    L = ["# Statistics for the write-up", "",
         "`python scripts/writeup_statistics.py`. Point [95% project-cluster interval], 1,000 resamples (seed 20261013); "
         "fine-tuned models: interval of the mean over seeds 42-44, and k/3 seeds whose own interval excludes zero "
         "with the model ahead. Raw is each model's own probabilities; BCTS is refitted per fold on validation ids "
         "with an absent class's bias kept at 0 (both datasets). †n: resamples dropped as undefined.", "",
         "## Margins over the floor, both datasets", "",
         f"FlakeBench: flaky-only macro-F1 over five categories; floor = categories drawn at each test fold's training "
         f"shares (point {r['fb_floor_point']:.3f}, recomputed on every resample). ReproFlake: four-way macro-F1; "
         "floor = always ID (0.209). Margin = model minus floor on the same resample. **Share lost** = 1 - ReproFlake "
         "margin / FlakeBench margin, on randomly paired resamples of the two datasets (dropped where FlakeBench's "
         "margin is not positive; not shown where FlakeBench's margin interval includes zero). FB minus RF margin "
         "uses the same pairing.", ""]
    for meth in METHODS:
        s = r["margins"][meth]
        L += [f"### {meth.upper() if meth == 'bcts' else 'Raw'}", "",
              "| Model | FlakeBench macro-F1 | FB margin | ReproFlake macro-F1 | RF margin | Share of margin lost | "
              "FB minus RF margin | Rank FB / RF |", "|---|---|---|---|---|---|---|---|"]
        for name, row in s["rows"].items():
            f, p = row["flakebench"], row["reproflake"]
            ft = f is not None and f["sd"] is not None
            pt = p is not None and p["sd"] is not None
            L.append(f"| {name} | {c(f and f['value'])} | {c(f and f['margin'], sign=True)}{_k(f, 'k_ahead', ft) if f else ''} "
                     f"| {c(p and p['value'])} | {c(p and p['margin'], sign=True)}{_k(p, 'k_ahead', pt) if p else ''} "
                     f"| {c(row.get('share_lost'), nd=2)} | {c(row.get('difference'), sign=True)} "
                     f"| {s['rank_flakebench'].get(name, '—')} / {s['rank_reproflake'].get(name, '—')} |")
        L.append("")
    L += ["## Intervals on the ReproFlake sensitivity columns", "",
          f"Without IDoFT-overlap tests: four-way macro-F1 on {r['sensitivities_n']['without_idoft_overlap']} tests. "
          f"iDoFT-sourced: ID/OD/NIO macro-F1 on {r['sensitivities_n']['idoft_three_way']} tests, "
          "argmax over those three. "
          "Floor = always ID on the same tests; length-only is raw for both methods, as in the ReproFlake scores.", ""]
    for meth in METHODS:
        L += [f"### {meth.upper() if meth == 'bcts' else 'Raw'}", "",
              "| Model | Without overlap | minus length | minus floor | iDoFT-sourced ID/OD/NIO | minus length | minus floor |",
              "|---|---|---|---|---|---|---|"]
        for name, row in r["sensitivities"][meth].items():
            cells = []
            for sub in ("without_idoft_overlap", "idoft_three_way"):
                x = row[sub]
                tr = x["sd"] is not None
                cells += [c(x["value"]),
                          (c(x["minus_length"], sign=True) + (f" {x['k_length']}/3" if tr else "")) if "minus_length" in x else "",
                          c(x["minus_floor"], sign=True) + (f" {x['k_floor']}/3" if tr else "")]
            L.append(f"| {name} | " + " | ".join(cells) + " |")
        fl = next(iter(r["sensitivities"][meth].values()))
        L += [f"| floor: always ID | {c(fl['without_idoft_overlap']['floor'])} | | | "
              f"{c(fl['idoft_three_way']['floor'])} | | |", ""]
    L += ["## Mean category AUPRC, pooled against averaged within folds", "",
          "From `results/per_category/per_category.json` (which has every category with intervals). "
          "Fold mean = the mean over "
          "categories of each category's AUPRC averaged over the folds where it has positives and negatives. "
          "ReproFlake's fold mean includes NIO's, which is not meaningful (fold 1 holds 100 of its 105 tests).", ""]
    for ds, rows in r["fold_auprc"].items():
        fo = any("pooled_flaky_only" in m.get("raw", {}) for m in rows.values())
        head = "| Model | Raw pooled | Raw fold mean | BCTS pooled | BCTS fold mean |"
        if fo:
            head += " Flaky-only raw pooled / fold mean | Flaky-only BCTS pooled / fold mean |"
        L += [f"### {ds}", "", head, "|" + "---|" * (head.count("|") - 1)]
        for name, m in rows.items():
            g = lambda meth, k: f"{m[meth][k]:.3f}" if meth in m and m[meth].get(k) is not None else "—"
            line = f"| {name} | {g('raw', 'pooled')} | {g('raw', 'fold_mean')} | {g('bcts', 'pooled')} | {g('bcts', 'fold_mean')} |"
            if fo:
                line += (f" {g('raw', 'pooled_flaky_only')} / {g('raw', 'fold_mean_flaky_only')} |"
                         f" {g('bcts', 'pooled_flaky_only')} / {g('bcts', 'fold_mean_flaky_only')} |")
            L.append(line)
        L.append("")
    return "\n".join(L)


if __name__ == "__main__":
    main()
