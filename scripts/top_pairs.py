"""Paired tests among the top models.

Every pair in {Kev-4B, Jev, Clef, Clef-flash}, paired on the same project resample (1,000, seed 20261013; the
resamples of the margins over the floor and of the ReproFlake ID/OD/TD ranking), raw and BCTS, one Holm family per
table (metric x method, 6 pairs):

  fb_macro_f1     FlakeBench flaky-only macro-F1 (as in the per-category results and the margins: argmax over the
                  five flaky categories, flaky tests).
  fb_top1         FlakeBench top-1 accuracy over the flaky categories, on flaky tests (`usefulness.py`'s `topk_stats`).
  rf_idodtd       ReproFlake ID/OD/TD macro-F1 (`reproflake_idodtd.py`; `per_category.py`'s `macro_f1_secondary`).
  rf_four_way     ReproFlake four-way macro-F1, the flagged column.
  fb_det_auprc    FlakeBench detection AUPRC, fold-averaged, of P(flaky) = 1 - P(non-flaky) from each model's six-way
                  output: the one score definition every model shares (Clef's six-way score, project decision,
                  2026-11-01).

Fine-tuned Kev-4B: the statistic is its mean over seeds 42-44 on each resample, and k/3 counts the seeds whose own
paired interval excludes zero with Kev-4B ahead (or behind). The two-sided p-value of a difference is
2 * min((#d <= 0) + 1, (#d >= 0) + 1) / (n + 1) over the resamples where it is defined, capped at 1; Holm adjusts
within the table. A difference is "ahead" when its 95% interval excludes zero and, after Holm, when its adjusted p is
below 0.05. Meaningful also needs a size above the metric's threshold (from the rerun noise, approved on 2026-11-02,
per metric and dataset: macro-F1 FlakeBench 0.12, ReproFlake 0.05; top-1 FlakeBench 0.11; FlakeBench AUPRC 0.03).
    python scripts/top_pairs.py      # -> results/top_pairs/top_pairs.{json,md}
"""
import importlib.util
import itertools
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.eval.bootstrap import project_resamples

OUT = ROOT / "results" / "top_pairs"
MODELS = ("Kev-4B", "Jev", "Clef", "Clef-flash")
ALPHA = 0.05
THRESHOLDS = {"fb_macro_f1": 0.12, "fb_top1": 0.11, "rf_idodtd": 0.05, "rf_four_way": 0.05, "fb_det_auprc": 0.03}
TABLES = {"fb_macro_f1": "FlakeBench flaky-only macro-F1", "fb_top1": "FlakeBench top-1 accuracy (flaky tests)",
          "rf_idodtd": "ReproFlake ID/OD/TD macro-F1", "rf_four_way": "ReproFlake four-way macro-F1 (flagged)",
          "fb_det_auprc": "FlakeBench detection AUPRC, fold-averaged (six-way P(flaky))"}
# Finding 2's "{hosted models, Kev-4B} > Laya > CodeBERT" (project decision, 2026-11-02): every top-group model against
# each Laya variant, and each Laya variant against CodeBERT CE, on the categorization tables.
GROUPS = {"Laya": ("RLCD Laya-512", "CE-only Laya-512"), "CodeBERT": ("CodeBERT CE",)}
GROUP_PAIRS = [(a, b) for a in MODELS for b in GROUPS["Laya"]] + [(a, b) for a in GROUPS["Laya"] for b in GROUPS["CodeBERT"]]
GROUP_TABLES = ("fb_macro_f1", "rf_idodtd", "rf_four_way")


def _module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


statistics = _module("writeup_statistics")
per_category = statistics.per_category


# ---------------------------------------------------------------- tests on resampled differences

def p_two_sided(d):
    d = np.asarray(d, float)
    d = d[~np.isnan(d)]
    n = len(d)
    if n == 0:
        return None
    return float(min(1.0, 2 * min(np.sum(d <= 0) + 1, np.sum(d >= 0) + 1) / (n + 1)))


def holm(ps):
    """Holm-adjusted p-values in input order (None stays None)."""
    idx = [i for i, p in enumerate(ps) if p is not None]
    order = sorted(idx, key=lambda i: ps[i])
    m, out, run = len(order), [None] * len(ps), 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (m - rank) * ps[i]))
        out[i] = run
    return out


def interval(point, draws):
    v = np.asarray(draws, float)
    kept = v[~np.isnan(v)]
    lo, hi = np.quantile(kept, [0.025, 0.975])
    return {"point": float(point), "lo": float(lo), "hi": float(hi), "dropped": int(len(v) - len(kept))}


# ---------------------------------------------------------------- statistics per model and seed

def collect(stat_fns, groups, n):
    """{(model, seed): (point, [value per resample])} for `stat_fns` {(model, seed): f(w) -> float or None}."""
    nan = lambda x: np.nan if x is None else float(x)
    point = {k: nan(f(np.ones(n))) for k, f in stat_fns.items()}
    draws = {k: [] for k in stat_fns}
    for idx in project_resamples(groups):
        w = np.bincount(idx, minlength=n).astype(float)
        for k, f in stat_fns.items():
            draws[k].append(nan(f(w)))
    return {k: (point[k], np.asarray(draws[k])) for k in stat_fns}


def pair_rows(values, metric, pairs=None):
    """The pairs of one table (default: the six among MODELS), Holm-adjusted together. `values` {(model, seed):
    (point, draws)}. Two fine-tuned models are paired seed by seed for k/3 (same training seed)."""
    pairs = list(pairs or itertools.combinations(MODELS, 2))
    names = {m for p in pairs for m in p}
    seeds = {m: [s for (mm, s) in values if mm == m] for m in names}
    mean_point = lambda m: float(np.mean([values[m, s][0] for s in seeds[m]]))
    mean_draws = lambda m: np.mean([values[m, s][1] for s in seeds[m]], axis=0)
    rows = []
    for a, b in pairs:
        d = mean_draws(a) - mean_draws(b)
        point = mean_point(a) - mean_point(b)
        r = {"a": a, "b": b, "a_value": mean_point(a), "b_value": mean_point(b), "diff": interval(point, d),
             "p": p_two_sided(d)}
        if len(seeds[a]) > 1 or len(seeds[b]) > 1:            # k/3 over the fine-tuned side's seeds
            per = {}
            for s in seeds[a] if len(seeds[a]) > 1 else seeds[b]:
                da = values[a, s][1] if len(seeds[a]) > 1 else mean_draws(a)
                db = values[b, s][1] if len(seeds[b]) > 1 else mean_draws(b)
                pa = values[a, s][0] if len(seeds[a]) > 1 else mean_point(a)
                pb = values[b, s][0] if len(seeds[b]) > 1 else mean_point(b)
                per[str(s)] = interval(pa - pb, da - db)
            r["per_seed"] = per
            r["k_ahead"] = sum(v["lo"] > 0 for v in per.values())
            r["k_behind"] = sum(v["hi"] < 0 for v in per.values())
        rows.append(r)
    for r, q in zip(rows, holm([r["p"] for r in rows])):
        excl = r["diff"]["lo"] > 0 or r["diff"]["hi"] < 0
        r["p_holm"] = q
        r["excludes_zero"] = bool(excl)
        r["holm"] = bool(q is not None and q < ALPHA)
        r["above_threshold"] = bool(abs(r["diff"]["point"]) > THRESHOLDS[metric])
        r["meaningful"] = bool(excl and r["holm"] and r["above_threshold"])
        r["p_ci_disagree"] = bool(excl != (r["p"] < ALPHA))
    return rows


def model_stats(fb_panel, fb_models, rf_panel, rf_models, names=MODELS, tables=tuple(TABLES)):
    """{(table, method): ({(model, seed): f(w)}, dataset)} for `names` on `tables`."""
    usefulness = _module("usefulness")
    fl = fb_panel.flaky.astype(float)
    NIO = rf_panel.labels.index("NIO")
    sec = [c for c in rf_panel.cats if c != NIO]
    sec_keep = rf_panel.flaky & (rf_panel.y != NIO)
    every = np.ones(len(rf_panel.ids), bool)
    y_det = fb_panel.flaky.astype(float)
    folds = fb_panel.folds
    out = {}
    for meth in statistics.METHODS:
        fns = {t: {} for t in TABLES}
        for name in names:
            for s, d in fb_models[name]["per_seed"].items():
                P = d[meth]
                bank = statistics.F1Bank(statistics.argmax_labels(P, fb_panel.cats)[None], fb_panel.y, fb_panel.flaky,
                                         fb_panel.cats)
                fns["fb_macro_f1"][name, s] = (lambda b: lambda w: float(b.macro(w)[0]))(bank)
                fns["fb_top1"][name, s] = (
                    lambda P: lambda w: usefulness.topk_stats(P, fb_panel.y, fb_panel.cats, fl, w)["top1"])(P)
                rank = per_category.Ranking(1.0 - P[:, 0])
                fns["fb_det_auprc"][name, s] = (lambda r: lambda w: _fold_mean(r, y_det, w, fb_panel.fold, folds))(rank)
            for s, d in rf_models[name]["per_seed"].items():
                P = d[meth]
                b4 = statistics.F1Bank(statistics.argmax_labels(P, rf_panel.cats)[None], rf_panel.y, every,
                                       rf_panel.cats)
                b3 = statistics.F1Bank(statistics.argmax_labels(P, sec)[None], rf_panel.y, sec_keep, sec)
                fns["rf_four_way"][name, s] = (lambda b: lambda w: float(b.macro(w)[0]))(b4)
                fns["rf_idodtd"][name, s] = (lambda b: lambda w: float(b.macro(w)[0]))(b3)
        for t, f in fns.items():
            if t in tables:
                out[t, meth] = (f, "reproflake" if t.startswith("rf") else "flakebench")
    return out


def group_verdict(rows):
    """Whether the order top group > Laya > CodeBERT holds pair by pair: every top-minus-Laya and every
    Laya-minus-CodeBERT difference positive, its interval above zero and surviving Holm."""
    def holds(kind):
        sel = [r for r in rows if (r["a"] in MODELS) == (kind == "top_laya") and r["b"] in GROUPS[
            "Laya" if kind == "top_laya" else "CodeBERT"]]
        return {"pairs": len(sel), "ahead_holm": sum(r["holm"] and r["diff"]["lo"] > 0 for r in sel),
                "ahead_raw": sum(r["diff"]["lo"] > 0 for r in sel)}
    return {"top_minus_laya": holds("top_laya"), "laya_minus_codebert": holds("laya_codebert")}


def _fold_mean(rank, y, w, fold, folds):
    vals = [rank.ap(y, w * (fold == k)) for k in folds]
    return None if any(v is None for v in vals) else float(np.mean(vals))


def main(out=OUT):
    fb_panel, by_id, folds = per_category.flakebench_panel()
    fb_models = per_category.flakebench_models(fb_panel, by_id, folds, default=False)
    reproflake_scores = per_category._module("reproflake_scores")
    rf_panel, data = per_category.reproflake_panel(reproflake_scores)
    rf_models = per_category.reproflake_models(rf_panel, data, reproflake_scores)
    panels = {"flakebench": fb_panel, "reproflake": rf_panel}
    result = {"models": list(MODELS), "alpha": ALPHA, "thresholds": THRESHOLDS, "thresholds_status": "approved, 2026-11-02 (rerun noise)",
              "tables": {}}
    for (t, meth), (fns, ds) in model_stats(fb_panel, fb_models, rf_panel, rf_models).items():
        p = panels[ds]
        print(f"  {t} {meth}", flush=True)
        values = collect(fns, p.groups, len(p.ids))
        result["tables"].setdefault(t, {})[meth] = pair_rows(values, t)
    # Finding 2's group order: top group against Laya, Laya against CodeBERT, one Holm family per table.
    everyone = MODELS + GROUPS["Laya"] + GROUPS["CodeBERT"]
    result["groups"] = {"pairs": [list(p) for p in GROUP_PAIRS], "tables": {}}
    for (t, meth), (fns, ds) in model_stats(fb_panel, fb_models, rf_panel, rf_models, everyone, GROUP_TABLES).items():
        p = panels[ds]
        print(f"  groups {t} {meth}", flush=True)
        rows = pair_rows(collect(fns, p.groups, len(p.ids)), t, GROUP_PAIRS)
        result["groups"]["tables"].setdefault(t, {})[meth] = {"rows": rows, "verdict": group_verdict(rows)}
    out.mkdir(parents=True, exist_ok=True)
    (out / "top_pairs.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    (out / "top_pairs.md").write_text(render(result), encoding="utf-8")
    return result


# ---------------------------------------------------------------- report

def _verdict(r):
    if not r["excludes_zero"]:
        return "no difference shown"
    lead = r["a"] if r["diff"]["point"] > 0 else r["b"]
    if not r["holm"]:
        return f"{lead} ahead before Holm only"
    return f"**{lead} ahead**" + ("" if r["above_threshold"] else " (below threshold)")


def render(r):
    L = ["# Paired tests among the top models", "",
         "`python scripts/top_pairs.py`. Every pair in {Kev-4B, Jev, Clef, Clef-flash}, paired on the same 1,000 "
         "project resamples (seed 20261013); difference = first minus second, 95% percentile interval. Kev-4B is "
         "the mean over seeds 42-44; k/3 = its seeds whose own paired interval is above / below zero. p: two-sided, "
         "from the resampled differences; Holm within each table (6 pairs). Thresholds (rerun noise, approved "
         "on 2026-11-02): macro-F1 FlakeBench 0.12, ReproFlake 0.05; top-1 FlakeBench 0.11; FlakeBench AUPRC 0.03. "
         "A difference is meaningful when its interval excludes zero, it "
         "survives Holm, and it is above the threshold (project decision, 2026-11-01).", ""]
    for t, title in TABLES.items():
        for meth in statistics.METHODS:
            rows = r["tables"][t][meth]
            vals = {}
            for x in rows:
                vals[x["a"]], vals[x["b"]] = x["a_value"], x["b_value"]
            order = " > ".join(f"{m} {v:.3f}" for m, v in sorted(vals.items(), key=lambda kv: -kv[1]))
            L += [f"## {title}, {'raw' if meth == 'raw' else 'BCTS'}", "", f"Values: {order}.", "",
                  "| Pair | Difference [95% CI] | k/3 above / below | p | p Holm | Verdict |", "|---|---|---|---|---|---|"]
            for x in rows:
                k = f"{x['k_ahead']} / {x['k_behind']}" if "k_ahead" in x else "—"
                flag = " ‡" if x["p_ci_disagree"] else ""
                L.append(f"| {x['a']} − {x['b']} | {statistics.c(x['diff'], sign=True)} | {k} | {x['p']:.3f}{flag} | "
                         f"{x['p_holm']:.3f} | {_verdict(x)} |")
            L.append("")
    g = r.get("groups")
    if g:
        L += ["# Group order: top group > Laya > CodeBERT", "",
              "Finding 2's order, pair by pair: each of Kev-4B, Jev, Clef and Clef-flash against each Laya variant "
              "(8 pairs), and each Laya variant against CodeBERT CE (2 pairs); Holm over the 10 pairs of a table. Two "
              "fine-tuned models are paired seed by seed for k/3.", ""]
        for t in GROUP_TABLES:
            for meth in statistics.METHODS:
                x = g["tables"][t][meth]
                v = x["verdict"]
                L += [f"## {TABLES[t]}, {'raw' if meth == 'raw' else 'BCTS'}", "",
                      f"Top group ahead of Laya: {v['top_minus_laya']['ahead_holm']} of {v['top_minus_laya']['pairs']} "
                      f"pairs after Holm ({v['top_minus_laya']['ahead_raw']} before). Laya ahead of CodeBERT CE: "
                      f"{v['laya_minus_codebert']['ahead_holm']} of {v['laya_minus_codebert']['pairs']} after Holm "
                      f"({v['laya_minus_codebert']['ahead_raw']} before).", "",
                      "| Pair | Values | Difference [95% CI] | k/3 above / below | p Holm | Verdict |",
                      "|---|---|---|---|---|---|"]
                for y in x["rows"]:
                    k = f"{y['k_ahead']} / {y['k_behind']}" if "k_ahead" in y else "—"
                    L.append(f"| {y['a']} − {y['b']} | {y['a_value']:.3f} / {y['b_value']:.3f} | "
                             f"{statistics.c(y['diff'], sign=True)} | {k} | {y['p_holm']:.3f} | {_verdict(y)} |")
                L.append("")
    L += ["‡: the interval and the unadjusted p disagree at the 5% border (percentile interval against the +1-corrected "
          "p); the interval decides the raw verdict.", ""]
    return "\n".join(L)


if __name__ == "__main__":
    res = main()
    for t, by in res["groups"]["tables"].items():
        for meth, x in by.items():
            print("groups", t, meth, x["verdict"])
    for t, by in res["tables"].items():
        for meth, rows in by.items():
            for x in rows:
                if x["excludes_zero"]:
                    print(t, meth, x["a"], "-", x["b"], statistics.c(x["diff"], sign=True), "holm" if x["holm"] else "raw only")
