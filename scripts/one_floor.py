"""One floor rule on both datasets.

"Floor" meant two things: FlakeBench's margins (the margins over the floor) are over categories drawn at each test
fold's training shares, ReproFlake's four-way margins over always answering ID. This reports both kinds per dataset
and metric and applies one rule everywhere: the higher of the two (the default), which on every dataset and metric
here is the drawn floor. Names: **drawn floor** (categories drawn at each test fold's training shares, mean over 1,000
draws, `per_category.py`'s `prior_draws`) and **majority floor** (always the fold's most common training category).
  * Margins over the drawn floor, paired on the margins' resamples: FlakeBench flaky-only macro-F1 (the margins',
    reproduced), ReproFlake four-way (new: the margins used always ID) and ID/OD/TD (the ReproFlake ID/OD/TD
    ranking's, reproduced); the share of FlakeBench's margin lost on ReproFlake under the one rule, with the old
    numbers of both beside it.
  * The category transfer's mapped three-class comparison (ID, OD, TD on both datasets): each model's in-dataset
    margin over the prior-shares floor on FlakeBench and on ReproFlake (category transfer), and the share lost
    (points; the category transfer keeps k/3, and intervals for the hosted models only).
    python scripts/one_floor.py      # -> results/one_floor/one_floor.{json,md}
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.eval.bootstrap import N_RESAMPLES

OUT = ROOT / "results" / "one_floor"
FLOOR_NAMES = {"drawn": "drawn floor (categories drawn at each test fold's training shares)",
               "majority": "majority floor (always the fold's most common training category)"}


def _module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _json(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def floors_table(per_cat, transfer):
    """{dataset/metric: {drawn, majority, higher}} from the per-category results' and the category transfer's saved
    floors."""
    fb, rf = per_cat["datasets"]["FlakeBench"], per_cat["datasets"]["ReproFlake"]
    rows = {"FlakeBench flaky-only macro-F1": (fb["floors"]["drawn_macro_f1"]["mean"], fb["floors"]["majority_macro_f1"]),
            "ReproFlake four-way macro-F1": (rf["floors"]["drawn_macro_f1"]["mean"], rf["floors"]["majority_macro_f1"]),
            "ReproFlake ID/OD/TD macro-F1": (rf["floors_secondary"]["drawn_macro_f1"]["mean"],
                                             rf["floors_secondary"]["majority_macro_f1"])}
    for d, name in (("reproflake_to_flakebench", "FlakeBench, category transfer's mapped ID/OD/TD"),
                    ("flakebench_to_reproflake", "ReproFlake, category transfer's mapped ID/OD/TD")):
        fl = transfer["main"][d]["floors"]
        rows[name] = (fl["prior_shares"], fl["majority"])
    return {k: {"drawn": d, "majority": m, "higher": "drawn" if d >= m else "majority"} for k, (d, m) in rows.items()}


def mapped_shrink(transfer):
    """Per model: in-dataset margin over the prior-shares floor on the category transfer's mapped classes, FlakeBench
    and ReproFlake, and the share lost; raw and BCTS."""
    fbd, rfd = transfer["main"]["reproflake_to_flakebench"], transfer["main"]["flakebench_to_reproflake"]
    out = {}
    for meth in ("raw", "bcts"):
        out[meth] = {}
        for name in rfd["models"]:
            if name not in fbd["models"]:
                continue
            fb = fbd["models"][name]["summary"][meth]["in_dataset_minus_floor"]
            rf = rfd["models"][name]["summary"][meth]["in_dataset_minus_floor"]
            out[meth][name] = {"flakebench": fb["point_mean"], "flakebench_k": fb["k_above"],
                               "reproflake": rf["point_mean"], "reproflake_k": rf["k_above"],
                               "share_lost": 1 - rf["point_mean"] / fb["point_mean"] if fb["point_mean"] > 0 else None}
        for name in rfd["hosted"]:
            fb = fbd["hosted"][name][meth]["in_dataset_minus_floor"]
            rf = rfd["hosted"][name][meth]["in_dataset_minus_floor"]
            out[meth][name] = {"flakebench": fb["point"], "flakebench_ci": [fb["lo"], fb["hi"]],
                               "reproflake": rf["point"], "reproflake_ci": [rf["lo"], rf["hi"]],
                               "share_lost": 1 - rf["point"] / fb["point"] if fb["point"] > 0 else None}
    return out


def margins(statistics, reproflake_idodtd):
    """The margins' arms with ReproFlake four-way over the drawn floor (the one new comparison); FlakeBench and
    ID/OD/TD as in the margins and the ReproFlake ID/OD/TD ranking, so the old numbers are reproduced on the same
    resamples."""
    per_category = statistics.per_category
    fb_panel, by_id, folds = per_category.flakebench_panel()
    fb_models = per_category.flakebench_models(fb_panel, by_id, folds, default=False)
    reproflake_scores = per_category._module("reproflake_scores")
    rf_panel, data = per_category.reproflake_panel(reproflake_scores)
    rf_models = per_category.reproflake_models(rf_panel, data, reproflake_scores)
    n_fb, n_rf = len(fb_panel.ids), len(rf_panel.ids)
    NIO = rf_panel.labels.index("NIO")
    sec = [c for c in rf_panel.cats if c != NIO]
    sec_keep = rf_panel.flaky & (rf_panel.y != NIO)
    every = np.ones(n_rf, bool)
    fb_floor = statistics.F1Bank(statistics.drawn_predictions(fb_panel), fb_panel.y, fb_panel.flaky, fb_panel.cats)
    floors = {"four_way": statistics.F1Bank(statistics.drawn_predictions(rf_panel), rf_panel.y, every, rf_panel.cats),
              "idodtd": statistics.F1Bank(reproflake_idodtd.drawn_excluding(rf_panel, NIO), rf_panel.y, sec_keep, sec)}
    scope = {"four_way": (every, rf_panel.cats), "idodtd": (sec_keep, sec)}
    fb_arms, rf_arms = {}, {}
    for name, m in fb_models.items():
        for meth in statistics.METHODS:
            preds = {s: statistics.argmax_labels(d[meth], fb_panel.cats) for s, d in m["per_seed"].items()}
            fb_arms[name, meth] = statistics.Arm(preds, fb_floor, fb_panel.y, fb_panel.flaky, fb_panel.cats,
                                                 ref_mean=True)
    for name, m in rf_models.items():
        if name == "Length-only":
            continue
        for meth in statistics.METHODS:
            for metric, (keep, cats) in scope.items():
                preds = {s: statistics.argmax_labels(d[meth], cats) for s, d in m["per_seed"].items()}
                rf_arms[name, meth, metric] = statistics.Arm(preds, floors[metric], rf_panel.y, keep, cats,
                                                             ref_mean=True)
    statistics.run_arms(fb_arms.values(), fb_panel.groups, n_fb)
    statistics.run_arms(rf_arms.values(), rf_panel.groups, n_rf)
    pair = np.random.default_rng(statistics.PAIR_SEED).permutation(N_RESAMPLES)
    fb = {k: a.summary(n_fb) for k, a in fb_arms.items()}
    out = {"floor_points": {"flakebench": float(fb_floor.macro(np.ones(n_fb)).mean()),
                            "four_way": float(floors["four_way"].macro(np.ones(n_rf)).mean()),
                            "idodtd": float(floors["idodtd"].macro(np.ones(n_rf)).mean())}, "rows": {}}
    for meth in statistics.METHODS:
        out["rows"][meth] = {}
        for name in rf_models:
            if name == "Length-only":
                continue
            f = fb.get((name, meth))
            row = {"flakebench": None if f is None else {k: f[k] for k in ("value", "margin", "k_ahead")}}
            for metric in scope:
                r = rf_arms[name, meth, metric].summary(n_rf)
                x = {k: r[k] for k in ("value", "margin", "k_ahead")}
                if f is not None and f["margin"]["lo"] > 0:
                    x.update(statistics.margin_share_lost(f["margin_draws"], r["margin_draws"], f["margin"]["point"],
                                                          r["margin"]["point"], pair))
                row[metric] = x
            out["rows"][meth][name] = row
    return out


def main(out=OUT):
    statistics, reproflake_idodtd = _module("writeup_statistics"), _module("reproflake_idodtd")
    per_cat, transfer = _json("results/per_category/per_category.json"), _json("results/category_transfer/transfer.json")
    old_margins = _json("results/statistics/statistics.json")["margins"]
    idodtd = _json("results/reproflake_idodtd/reproflake_idodtd.json")
    res = {"floor_names": FLOOR_NAMES, "floors": floors_table(per_cat, transfer),
           "margins": margins(statistics, reproflake_idodtd), "mapped": mapped_shrink(transfer),
           "old": {meth: {n: {"four_way_always_id_share": (r.get("share_lost") or {}).get("point"),
                              "idodtd_drawn_share": (idodtd["margins"][meth].get(n, {}).get("idodtd", {})
                                                     .get("share_lost") or {}).get("point")}
                          for n, r in old_margins[meth]["rows"].items()} for meth in ("raw", "bcts")}}
    out.mkdir(parents=True, exist_ok=True)
    (out / "one_floor.json").write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8")
    (out / "one_floor.md").write_text(render(res), encoding="utf-8")
    return res


def render(r):
    c = lambda v, nd=3, sign=False: "—" if v is None or v.get("point") is None else (
        f"{v['point']:{'+' if sign else ''}.{nd}f} [{v['lo']:{'+' if sign else ''}.{nd}f}, {v['hi']:{'+' if sign else ''}.{nd}f}]")
    L = ["# One floor rule on both datasets", "", "`python scripts/one_floor.py`.", "",
         "## Floor names", ""] + [f"- **{k}**: {v}." for k, v in r["floor_names"].items()]
    L += ["", "Rule: quote the higher of the two. Here it is the drawn floor on every dataset and metric.", "",
          "## Both floors per dataset (macro-F1)", "", "| Dataset and metric | Drawn | Majority | Higher |", "|---|---|---|---|"]
    L += [f"| {k} | {v['drawn']:.3f} | {v['majority']:.3f} | {v['higher']} |" for k, v in r["floors"].items()]
    old = r["old"]
    for meth in ("raw", "bcts"):
        L += ["", f"## Margins over the drawn floor, {'raw' if meth == 'raw' else 'BCTS'}", "",
              "Share lost = 1 − ReproFlake margin / FlakeBench margin (the margins' pairing), shown where FlakeBench's "
              "margin interval excludes zero. Old: four-way over always ID (the margins over the floor); ID/OD/TD over "
              "the drawn floor (the ReproFlake ID/OD/TD ranking).", "",
              "| Model | FlakeBench margin | Four-way margin | Share lost, four-way (old: always ID) | ID/OD/TD margin | "
              "Share lost, ID/OD/TD (old: ID/OD/TD ranking) |", "|---|---|---|---|---|---|"]
        for name, row in r["margins"]["rows"][meth].items():
            f, fw, it = row["flakebench"], row["four_way"], row["idodtd"]
            k = lambda x: f" {x['k_ahead']}/3" if x and name not in ("Clef", "Clef-flash", "Jev") else ""
            o = old[meth].get(name, {})
            ow = o.get("four_way_always_id_share")
            oi = o.get("idodtd_drawn_share")
            L.append(f"| {name} | {c(f and f['margin'], sign=True)}{k(f)} | {c(fw['margin'], sign=True)}{k(fw)} | "
                     f"{c(fw.get('share_lost'), 2)} ({'—' if ow is None else format(ow, '.2f')}) | "
                     f"{c(it['margin'], sign=True)}{k(it)} | {c(it.get('share_lost'), 2)} "
                     f"({'—' if oi is None else format(oi, '.2f')}) |")
    for meth in ("raw", "bcts"):
        L += ["", f"## Category transfer's mapped ID/OD/TD, in-dataset margin over the prior-shares floor, "
                  f"{'raw' if meth == 'raw' else 'BCTS (flagged, as in the category transfer)'}",
              "", "| Model | FlakeBench margin | ReproFlake margin | Share lost |", "|---|---|---|---|"]
        for name, x in r["mapped"][meth].items():
            fbm = f"{x['flakebench']:+.3f}" + (f" ({x['flakebench_k']}/3)" if "flakebench_k" in x else
                                               f" [{x['flakebench_ci'][0]:+.3f}, {x['flakebench_ci'][1]:+.3f}]")
            rfm = f"{x['reproflake']:+.3f}" + (f" ({x['reproflake_k']}/3)" if "reproflake_k" in x else
                                               f" [{x['reproflake_ci'][0]:+.3f}, {x['reproflake_ci'][1]:+.3f}]")
            sl = "—" if x["share_lost"] is None else f"{x['share_lost']:.2f}"
            L.append(f"| {name} | {fbm} | {rfm} | {sl} |")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    main()
