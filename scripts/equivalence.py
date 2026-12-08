"""Equivalence tests for the report's "no difference" claims.

For each claim that two things do not differ, the paired project-clustered difference is bootstrapped once (1,000
resamples, seed 20261013) and read twice: its 90% interval (TOST at alpha = 0.05) against +-SESOI, and its 95%
interval against zero.
  equivalent    the 90% interval lies inside (-SESOI, +SESOI);
  different     otherwise, and the 95% interval excludes zero;
  inconclusive  neither: the data rule out only differences beyond the 90% interval, which the replacement
                sentence states.
SESOI: the rerun-noise thresholds per metric and dataset (`rerun_noise.py`), approved on 2026-11-02: detection
AUPRC FlakeBench 0.03, IDoFT 0.02; macro-F1 FlakeBench 0.12, ReproFlake 0.05; top-1 accuracy FlakeBench 0.11,
ReproFlake 0.03; Brier skill 0.04; flaky per 100 reviewed 5.
Fine-tuned models: the statistic is the mean over seeds 42-44 on each resample. Sources: the statistics of the six-way
head comparison (`sixway_head.py`) and of the paired tests among the top models (`top_pairs.py`) for detection, top-1
and the model pairs; the context experiment's own scoring (`context_score.py`, `paired_bootstrap` at alpha 0.10 and 0.05)
for the context claims.
    python scripts/equivalence.py      # -> results/equivalence/equivalence.{json,md}
"""
import functools
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.eval.bootstrap import paired_bootstrap, project_resamples

OUT = ROOT / "results" / "equivalence"
SESOI = {"fb_auprc": 0.03, "idoft_auprc": 0.02, "fb_macro_f1": 0.12, "rf_macro_f1": 0.05, "brier_skill": 0.04,
         "fb_topk": 0.11, "rf_topk": 0.03, "per_100": 5.0}
SESOI_STATUS = "approved, 2026-11-02 (rerun noise, per metric and dataset)"


def _module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- the decision

def verdict(ci90, ci95, sesoi):
    if -sesoi < ci90[0] and ci90[1] < sesoi:
        return "equivalent"
    if ci95[0] > 0 or ci95[1] < 0:
        return "different"
    return "inconclusive"


def row(cid, claim, where, what, point, draws, sesoi_key, unit=""):
    d = np.asarray(draws, float)
    d = d[~np.isnan(d)]
    ci90 = [float(x) for x in np.quantile(d, [0.05, 0.95])]
    ci95 = [float(x) for x in np.quantile(d, [0.025, 0.975])]
    return from_intervals(cid, claim, where, what, point, ci90, ci95, sesoi_key, unit)


def from_intervals(cid, claim, where, what, point, ci90, ci95, sesoi_key, unit=""):
    s = SESOI[sesoi_key]
    v = verdict(ci90, ci95, s)
    nd = 1 if sesoi_key == "per_100" else 3
    replace = ""
    if v == "inconclusive":
        replace = (f"The data rule out a difference below {ci90[0]:+.{nd}f}{unit} or above {ci90[1]:+.{nd}f}{unit} "
                   f"(90% interval), not one of the size that would matter ({s:g}{unit}).")
    return {"id": cid, "claim": claim, "where": where, "what": what, "point": float(point), "ci90": ci90, "ci95": ci95,
            "sesoi": s, "sesoi_key": sesoi_key, "verdict": v, "replacement": replace, "nd": nd}


# ---------------------------------------------------------------- detection against the surface baseline

def detection_rows(usefulness, names_in_input, top_pairs, sixway_head, zeroshot):
    ids, y, groups, fold = usefulness.detection_panel("flakebench")
    folds = sorted(np.unique(fold).tolist())
    cols = {}
    for _, name, src in usefulness.DETECTION["flakebench"]:
        if src[0] == "run":
            maps = {str(s): usefulness.run_scores(src[1], src[2], s) for s in src[3]}
        elif src[0] == "hosted":
            maps = {"zero-shot": usefulness.hosted_scores(src[1], src[2], zeroshot)}
        else:
            maps = {"fit": usefulness.csv_scores(src[1])}
        for s, m in maps.items():
            cols[name, s] = np.array([m[t] for t in ids], float)
    fns = {}
    for k, v in cols.items():
        f = sixway_head.stats_fn(v, y, fold, folds, usefulness, names_in_input)
        fns[k + ("auprc",)] = (lambda f: lambda w: f(w)["auprc_fold"])(f)
        fns[k + ("top1",)] = (lambda f: lambda w: f(w)["top1_per_100"])(f)
    vals = top_pairs.collect(fns, groups, len(ids))
    base = "Length + surface features"
    rows = []
    for name in dict.fromkeys(n for n, _ in cols):
        if name.startswith("Length"):
            continue
        seeds = [s for (n, s) in cols if n == name]
        for stat, cid, key, claim, where, unit in (
                ("auprc", "surface_auprc", "fb_auprc", "no model beats a slightly richer surface baseline (AUPRC)",
                 "the report, finding 1", ""),
                ("top1", "surface_top1", "per_100", "at the top 1% no model can be told apart from the surface baseline",
                 "the report, usefulness in absolute terms", " per 100")):
            pt = np.mean([vals[name, s, stat][0] for s in seeds]) - vals[base, "fit", stat][0]
            dr = np.mean([vals[name, s, stat][1] for s in seeds], axis=0) - vals[base, "fit", stat][1]
            rows.append(row(cid, claim, where, f"{name} − {base}, FlakeBench", pt, dr, key, unit))
    return rows


# ---------------------------------------------------------------- ReproFlake top-1 against the most common cause

def reproflake_top1_rows(usefulness):
    per_category = usefulness.per_category
    reproflake_scores = per_category._module("reproflake_scores")
    panel, data = per_category.reproflake_panel(reproflake_scores)
    models = per_category.reproflake_models(panel, data, reproflake_scores)
    fl = panel.flaky.astype(float)
    ID = panel.labels.index("ID")
    rows = []
    boots = [np.bincount(i, minlength=len(panel.ids)).astype(float) for i in project_resamples(panel.groups)]
    floor = lambda w: float(np.sum(w * fl * (panel.y == ID)) / np.sum(w * fl))     # always answering ID
    for meth in ("raw", "bcts"):
        Ps = [d[meth] for d in models["Kev-4B"]["per_seed"].values()]
        top1 = lambda w: np.mean([usefulness.topk_stats(P, panel.y, panel.cats, fl, w)["top1"] for P in Ps])
        one = np.ones(len(panel.ids))
        rows.append(row("reproflake_top1", "on ReproFlake no first guess clearly beats always naming the most common cause",
                        "the report, usefulness in absolute terms", f"Kev-4B top-1 − always ID, {meth}",
                        top1(one) - floor(one), [top1(b) - floor(b) for b in boots], "rf_topk"))
    return rows


# ---------------------------------------------------------------- model pairs (the paired tests' statistics)

def pair_rows(top_pairs):
    per_category = top_pairs.per_category
    fb_panel, by_id, folds = per_category.flakebench_panel()
    fb_models = per_category.flakebench_models(fb_panel, by_id, folds, default=False)
    reproflake_scores = per_category._module("reproflake_scores")
    rf_panel, data = per_category.reproflake_panel(reproflake_scores)
    rf_models = per_category.reproflake_models(rf_panel, data, reproflake_scores)
    stats = top_pairs.model_stats(fb_panel, fb_models, rf_panel, rf_models, names=("Kev-4B", "Jev", "Clef"),
                                  tables=("fb_macro_f1", "fb_top1", "rf_idodtd"))
    panels = {"flakebench": fb_panel, "reproflake": rf_panel}
    claims = {"fb_top1": ("hosted_top1", "the zero-shot Clef and Jev are level with Kev-4B on the first guess (FlakeBench)",
                          "the report, usefulness in absolute terms (the sentence that names Jev)", "fb_topk"),
              "fb_macro_f1": ("top_models", "Kev-4B, Jev and Clef cannot be told apart (FlakeBench flaky-only macro-F1)",
                              "the proposed wording for finding 2 (`top_pairs.py`)", "fb_macro_f1"),
              "rf_idodtd": ("top_models", "Kev-4B, Jev and Clef cannot be told apart (ReproFlake ID/OD/TD macro-F1)",
                            "the proposed wording for finding 2 (`top_pairs.py`)", "rf_macro_f1")}
    rows = []
    for (t, meth), (fns, ds) in stats.items():
        cid, claim, where, key = claims[t]
        p = panels[ds]
        v = top_pairs.collect(fns, p.groups, len(p.ids))
        mean = lambda m: (np.mean([v[k][0] for k in v if k[0] == m]), np.mean([v[k][1] for k in v if k[0] == m], axis=0))
        pairs = (("Kev-4B", "Clef"), ("Kev-4B", "Jev")) if t == "fb_top1" else (("Kev-4B", "Jev"), ("Kev-4B", "Clef"), ("Jev", "Clef"))
        for a, b in pairs:
            (pa, da), (pb, db) = mean(a), mean(b)
            rows.append(row(cid, claim, where, f"{a} − {b}, {'raw' if meth == 'raw' else 'BCTS'}", pa - pb, da - db, key))
    return rows


# ---------------------------------------------------------------- context (the context experiment's scoring at two levels)

CONTEXT = {"reproflake": (("macro_f1_three_way", "rf_macro_f1", "ID/OD/TD macro-F1"), ("brier_skill", "brier_skill", "Brier skill")),
           "idoft": (("auprc", "idoft_auprc", "AUPRC"), ("brier_skill", "brier_skill", "Brier skill"))}


def context_rows(context_score):
    orig = context_score.paired_bootstrap
    res = {}
    for alpha in (0.10, 0.05):
        context_score.paired_bootstrap = functools.partial(orig, alpha=alpha)
        try:
            res[alpha] = {"reproflake": context_score.score_reproflake(), "idoft": context_score.score_idoft()}
        finally:
            context_score.paired_bootstrap = orig
    rows = []
    claim = "adding context: neither model improves in a way that holds across projects and seeds"
    for ds, stats in CONTEXT.items():
        for stat, key, label in stats:
            meth_k = context_score.PRIMARY[ds] if ds == "reproflake" else context_score.PRIMARY[ds][stat]
            for who in ("kev", "jev"):
                get = lambda a: (res[a][ds]["kev"]["methods"][meth_k]["seed_mean"][stat] if who == "kev"
                                 else res[a][ds]["jev"]["methods"][meth_k]["differences"]["context"][stat])
                c90, c95 = get(0.10), get(0.05)
                rows.append(from_intervals("context", claim, "the report, more context (the context experiment's summary)",
                                           f"{'Kev-4B' if who == 'kev' else 'Jev'}: with context − test only, "
                                           f"{'ReproFlake' if ds == 'reproflake' else 'IDoFT'} {label} ({meth_k})",
                                           c95["point"], [c90["lo"], c90["hi"]], [c95["lo"], c95["hi"]], key))
    return rows


def main(out=OUT):
    usefulness, names_in_input, top_pairs, sixway_head, zeroshot, context_score = (
        _module(n) for n in ("usefulness", "names_in_input", "top_pairs", "sixway_head", "hosted_zeroshot_score",
                             "context_score"))
    rows = (detection_rows(usefulness, names_in_input, top_pairs, sixway_head, zeroshot)
            + reproflake_top1_rows(usefulness) + pair_rows(top_pairs) + context_rows(context_score))
    res = {"sesoi": SESOI, "sesoi_status": SESOI_STATUS, "rows": rows,
           "counts": {v: sum(r["verdict"] == v for r in rows) for v in ("equivalent", "different", "inconclusive")}}
    out.mkdir(parents=True, exist_ok=True)
    (out / "equivalence.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    (out / "equivalence.md").write_text(render(res), encoding="utf-8")
    return res


def render(r):
    L = ["# Equivalence tests for the \"no difference\" claims", "",
         "`python scripts/equivalence.py`. Each difference is bootstrapped once over project resamples and read "
         "twice: the 90% interval against ±SESOI (TOST at α = 0.05) and the 95% interval against zero. **Equivalent**: "
         "the 90% interval lies inside ±SESOI. **Different**: otherwise, and the 95% interval excludes zero. "
         "**Inconclusive**: neither. SESOI " + SESOI_STATUS + ": " +
         ", ".join(f"{k.replace('_', ' ')} {v:g}" for k, v in r["sesoi"].items()) + ".", "",
         "Verdicts: " + ", ".join(f"{n} {v}" for v, n in r["counts"].items()) + ".", ""]
    claims = {}
    for x in r["rows"]:
        claims.setdefault((x["id"], x["claim"], x["where"]), []).append(x)
    for (cid, claim, where), xs in claims.items():
        L += [f"## Claim: \"{claim}\"", "", f"Source: {where}.", "",
              "| Comparison | Difference | 90% interval | 95% interval | SESOI | Verdict |", "|---|---|---|---|---|---|"]
        for x in xs:
            nd = x["nd"]
            L.append(f"| {x['what']} | {x['point']:+.{nd}f} | [{x['ci90'][0]:+.{nd}f}, {x['ci90'][1]:+.{nd}f}] | "
                     f"[{x['ci95'][0]:+.{nd}f}, {x['ci95'][1]:+.{nd}f}] | ±{x['sesoi']:g} | {x['verdict']} |")
        inc = [x for x in xs if x["verdict"] == "inconclusive"]
        if inc:
            L += ["", "Replacement sentences for the inconclusive comparisons:", ""]
            L += [f"- {x['what']}: {x['replacement']}" for x in inc]
        L.append("")
    return "\n".join(L)


if __name__ == "__main__":
    print(main()["counts"])
