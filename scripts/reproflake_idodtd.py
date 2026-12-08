"""ReproFlake ranked on ID/OD/TD macro-F1, without the fold-1 NIO artifact (project decision, 2026-11-01).

NIO is 105 tests, 100 of them one project tested in fold 1, where no validation test is NIO: BCTS keeps NIO's bias
at 0 there (`fix_absent`), which moves four-way macro-F1 through one category of one fold. This script reruns the
write-up statistics' margins over the floor and ranks with ReproFlake scored on ID/OD/TD macro-F1, raw and BCTS,
beside four-way:

  margins   per model and method, ReproFlake macro-F1 minus its floor on the same project resample:
            four-way against always ID (the margins' floor, so this column reproduces the margins), and ID/OD/TD
            (argmax over the three columns, NIO tests left out; the per-category results' `macro_f1_secondary`)
            against the better ID/OD/TD floor, categories drawn at each test fold's training shares
            (`per_category.py`'s `prior_draws(exclude=NIO)`, recomputed on every resample; 0.315 against always
            ID's 0.298).
  share     1 - ReproFlake margin / FlakeBench margin on the margins' paired resamples, for both ReproFlake metrics.
  pairs     Kev-4B minus each hosted model (Clef, Clef-flash, Jev), paired on the same resample, both metrics and
            methods: the paired check of "Jev leads after BCTS". `top_pairs.py` tests every pair with Holm.
  ranks     both metrics, raw and BCTS, and a revised ranking sentence built from them.
  NIO       each model's NIO F1 per test fold, four-way prediction, raw and BCTS (fix_absent), with the fold's NIO
            test and prediction counts.

Resamples, models, calibration, seeds and k/3 are the write-up statistics' (`scripts/writeup_statistics.py`).
    python scripts/reproflake_idodtd.py      # -> results/reproflake_idodtd/reproflake_idodtd.{json,md}
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.eval.bootstrap import N_RESAMPLES

OUT = ROOT / "results" / "reproflake_idodtd"
HOSTED = ("Clef", "Clef-flash", "Jev")
METRICS = {"four_way": "four-way macro-F1", "idodtd": "ID/OD/TD macro-F1"}


def _module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


statistics = _module("writeup_statistics")
per_category = statistics.per_category
METHODS = statistics.METHODS


def drawn_excluding(panel, exclude, n_draws=per_category.N_DRAWS, seed=per_category.DRAW_SEED):
    """`prior_draws(panel, exclude=...)`'s draws as a (n_draws, n_tests) label matrix (-1 outside the kept tests):
    the same generator, folds and order, so its mean macro-F1 matches the per-category results' `floors_secondary`
    exactly."""
    rng = np.random.default_rng(seed)
    cats = np.asarray([c for c in panel.cats if c != exclude])
    keep = panel.flaky & (panel.y != exclude)
    fl = np.nonzero(keep)[0]
    fold = panel.fold[fl]
    cols = [panel.cats.index(c) for c in cats]
    out = np.full((n_draws, len(panel.ids)), -1)
    for d in range(n_draws):
        for k in panel.folds:
            m = fold == k
            c = panel.train_counts[k][cols]
            out[d, fl[m]] = rng.choice(cats, m.sum(), p=c / c.sum())
    return out


def nio_per_fold(models, panel):
    """{model: {method: {fold: {f1 (seed mean), per_seed, n_nio, predicted (seed mean)}}}}; F1 is None for a fold
    with no NIO test."""
    NIO = panel.labels.index("NIO")
    out = {}
    for name, m in models.items():
        out[name] = {}
        for meth in METHODS:
            if not all(meth in d for d in m["per_seed"].values()):
                continue
            rows = {}
            for k in panel.folds:
                in_fold = panel.fold == k
                pos = (panel.y == NIO) & in_fold
                per, npred = {}, []
                for s, d in m["per_seed"].items():
                    pred = statistics.argmax_labels(d[meth], panel.cats)
                    hit = (pred == NIO) & in_fold
                    npred.append(int(hit.sum()))
                    per[str(s)] = None if not pos.any() else float(2 * np.sum(hit & pos) / (hit.sum() + pos.sum()))
                vals = [v for v in per.values() if v is not None]
                rows[int(k)] = {"f1": float(np.mean(vals)) if vals else None, "per_seed": per,
                                "n_nio": int(pos.sum()), "predicted": float(np.mean(npred))}
            out[name][meth] = rows
    return out


def summary_row(a, n):
    s = a.summary(n)
    return {k: s[k] for k in ("value", "sd", "reference", "margin", "k_ahead", "per_seed_margin")}, s["margin_draws"]


def sentence(r):
    """The revised ReproFlake ranking sentence, from the ranks and the paired Kev-4B differences."""
    parts = []
    for meth in METHODS:
        rk = r["ranks"][meth]["idodtd"]
        order = sorted(rk, key=rk.get)
        vals = {n: r["margins"][meth][n]["idodtd"]["value"]["point"] for n in order}
        parts.append(f"{'before' if meth == 'raw' else 'after'} calibration "
                     + " > ".join(f"{n} {vals[n]:.3f}" for n in order[:4]))
    jev = r["pairs"]["bcts"]["Jev"]["idodtd"]
    tie = jev["diff"]["lo"] <= 0 <= jev["diff"]["hi"]
    lead = "no model is ahead of the others" if tie else "the order holds"
    return (f"On ReproFlake's ID/OD/TD macro-F1 (NIO left out: 95% one project, tested almost only in fold 1), "
            f"{parts[0]}; {parts[1]}. Kev-4B minus Jev after calibration is {jev['diff']['point']:+.3f} "
            f"[{jev['diff']['lo']:+.3f}, {jev['diff']['hi']:+.3f}] ({jev['k_ahead']}/3 seeds ahead, "
            f"{jev['k_behind']}/3 behind), so among the leading models {lead}; which model leads depends on the "
            f"calibration and the metric.")


def main(out=OUT):
    fb_panel, by_id, folds = per_category.flakebench_panel()
    fb_models = per_category.flakebench_models(fb_panel, by_id, folds, default=False)
    reproflake_scores = per_category._module("reproflake_scores")
    rf_panel, data = per_category.reproflake_panel(reproflake_scores)
    rf_models = per_category.reproflake_models(rf_panel, data, reproflake_scores)
    n_fb, n_rf = len(fb_panel.ids), len(rf_panel.ids)
    ID, NIO = rf_panel.labels.index("ID"), rf_panel.labels.index("NIO")
    sec = [c for c in rf_panel.cats if c != NIO]
    sec_keep = rf_panel.flaky & (rf_panel.y != NIO)
    every = np.ones(n_rf, bool)

    fb_floor = statistics.F1Bank(statistics.drawn_predictions(fb_panel), fb_panel.y, fb_panel.flaky, fb_panel.cats)
    fb_arms = {}
    for name, m in fb_models.items():
        for meth in METHODS:
            preds = {s: statistics.argmax_labels(d[meth], fb_panel.cats) for s, d in m["per_seed"].items()}
            fb_arms[name, meth] = statistics.Arm(preds, fb_floor, fb_panel.y, fb_panel.flaky, fb_panel.cats, ref_mean=True)

    floors = {"four_way": statistics.F1Bank(np.full((1, n_rf), ID), rf_panel.y, every, rf_panel.cats),
              "idodtd": statistics.F1Bank(drawn_excluding(rf_panel, NIO), rf_panel.y, sec_keep, sec)}
    scope = {"four_way": (every, rf_panel.cats, False), "idodtd": (sec_keep, sec, True)}
    preds_of = {}
    for name, m in rf_models.items():
        for meth in METHODS:
            if all(meth in d for d in m["per_seed"].values()):
                for metric, (_, cats, _) in scope.items():
                    preds_of[name, meth, metric] = {s: statistics.argmax_labels(d[meth], cats) for s, d in m["per_seed"].items()}
    rf_arms = {}
    for (name, meth, metric), preds in preds_of.items():
        keep, cats, ref_mean = scope[metric]
        rf_arms["floor", name, meth, metric] = statistics.Arm(preds, floors[metric], rf_panel.y, keep, cats, ref_mean=ref_mean)
        if name == "Kev-4B":
            for h in HOSTED:
                ref = statistics.F1Bank(preds_of[h, meth, metric]["zero-shot"][None], rf_panel.y, keep, cats)
                rf_arms["pair", h, meth, metric] = statistics.Arm(preds, ref, rf_panel.y, keep, cats)
    print("resampling FlakeBench", flush=True)
    statistics.run_arms(fb_arms.values(), fb_panel.groups, n_fb)
    print("resampling ReproFlake", flush=True)
    statistics.run_arms(rf_arms.values(), rf_panel.groups, n_rf)

    pair = np.random.default_rng(statistics.PAIR_SEED).permutation(N_RESAMPLES)
    fb = {k: a.summary(n_fb) for k, a in fb_arms.items()}
    margins, ranks, pairs = {}, {}, {}
    for meth in METHODS:
        margins[meth] = {}
        for name in rf_models:
            if name == "Length-only" or ("floor", name, meth, "four_way") not in rf_arms:
                continue
            f = fb.get((name, meth))
            row = {"flakebench": None if f is None else {k: f[k] for k in ("value", "sd", "reference", "margin", "k_ahead")}}
            for metric in METRICS:
                r, draws = summary_row(rf_arms["floor", name, meth, metric], n_rf)
                if f is not None and f["margin"]["lo"] > 0:
                    r.update(statistics.margin_share_lost(f["margin_draws"], draws, f["margin"]["point"], r["margin"]["point"], pair))
                row[metric] = r
            margins[meth][name] = row
        ranks[meth] = {metric: statistics.ranks({n: r[metric]["value"]["point"] for n, r in margins[meth].items()})
                       for metric in METRICS}
        ranks[meth]["flakebench"] = statistics.ranks({n: (r["flakebench"] or {}).get("value", {}).get("point")
                                             for n, r in margins[meth].items()})
        pairs[meth] = {}
        for h in HOSTED:
            pairs[meth][h] = {}
            for metric in METRICS:
                s = rf_arms["pair", h, meth, metric].summary(n_rf)
                behind = sum(v["hi"] < 0 for v in s["per_seed_margin"].values())
                pairs[meth][h][metric] = {"diff": s["margin"], "k_ahead": s["k_ahead"], "k_behind": behind,
                                          "per_seed": s["per_seed_margin"]}
    result = {"resamples": N_RESAMPLES, "pair_seed": statistics.PAIR_SEED,
              "floors": {"four_way_always_id": float(floors["four_way"].macro(np.ones(n_rf))[0]),
                         "idodtd_drawn": float(floors["idodtd"].macro(np.ones(n_rf)).mean()),
                         "n_idodtd_tests": int(sec_keep.sum())},
              "margins": margins, "ranks": ranks, "pairs": pairs, "nio_per_fold": nio_per_fold(rf_models, rf_panel)}
    result["sentence"] = sentence(result)
    out.mkdir(parents=True, exist_ok=True)
    (out / "reproflake_idodtd.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    (out / "reproflake_idodtd.md").write_text(render(result), encoding="utf-8")
    return result


# ---------------------------------------------------------------- report

def c(s, nd=3, sign=False):
    return statistics.c(s, nd, sign)


def render(r):
    L = ["# ReproFlake ranked on ID/OD/TD macro-F1", "",
         "`python scripts/reproflake_idodtd.py`. Point [95% project-clustered interval], 1,000 resamples, the "
         "write-up statistics' resamples and pairing; fine-tuned models: the mean over seeds 42-44, k/3 seeds whose own interval excludes "
         "zero with the model ahead. BCTS keeps an absent class's bias at 0.", "",
         f"Floors: four-way, always ID ({r['floors']['four_way_always_id']:.3f}, the margins' floor); ID/OD/TD, categories drawn at "
         f"each test fold's training shares ({r['floors']['idodtd_drawn']:.3f}, better than always ID), on the "
         f"{r['floors']['n_idodtd_tests']} non-NIO tests. Share lost = 1 − ReproFlake margin / FlakeBench margin, "
         "shown where FlakeBench's margin interval excludes zero.", "",
         "## Revised ranking sentence", "", r["sentence"], ""]
    for meth in METHODS:
        rk = r["ranks"][meth]
        L += [f"## Margins and ranks, {'raw' if meth == 'raw' else 'BCTS'}", "",
              "| Model | FlakeBench margin | ID/OD/TD macro-F1 | ID/OD/TD margin | Share lost (ID/OD/TD) | "
              "Four-way macro-F1 | Four-way margin | Share lost (four-way) | Rank FB / ID/OD/TD / four-way |",
              "|---|---|---|---|---|---|---|---|---|"]
        for name, row in r["margins"][meth].items():
            f = row["flakebench"]
            kk = lambda x: f" {x['k_ahead']}/3" if x and x.get("sd") is not None else ""
            cells = [c(f and f["margin"], sign=True) + kk(f)]
            for metric in ("idodtd", "four_way"):
                x = row[metric]
                cells += [c(x["value"]), c(x["margin"], sign=True) + kk(x), c(x.get("share_lost"), nd=2)]
            L.append(f"| {name} | " + " | ".join(cells) + f" | {rk['flakebench'].get(name, '—')} / "
                     f"{rk['idodtd'].get(name, '—')} / {rk['four_way'].get(name, '—')} |")
        L.append("")
    L += ["## Kev-4B minus each hosted model (paired, same resamples)", "",
          "| Method | Hosted model | ID/OD/TD: Kev-4B minus it | k/3 ahead / behind | Four-way: Kev-4B minus it | "
          "k/3 ahead / behind |", "|---|---|---|---|---|---|"]
    for meth in METHODS:
        for h, p in r["pairs"][meth].items():
            L.append(f"| {'raw' if meth == 'raw' else 'BCTS'} | {h} | {c(p['idodtd']['diff'], sign=True)} | "
                     f"{p['idodtd']['k_ahead']} / {p['idodtd']['k_behind']} | {c(p['four_way']['diff'], sign=True)} | "
                     f"{p['four_way']['k_ahead']} / {p['four_way']['k_behind']} |")
    L += ["", "## NIO F1 per test fold (four-way prediction)", "",
          "Seed mean; fold 1 holds 100 of NIO's 105 tests and no NIO validation test, so BCTS keeps NIO's bias at 0 "
          "there. Predicted = tests the model labels NIO in that fold (seed mean). — = no NIO test in the fold.", "",
          "| Model | Method | " + " | ".join(f"Fold {k}: F1 (NIO tests, predicted)" for k in (1, 2, 3, 4)) + " |",
          "|---|---|---|---|---|---|"]
    for name, m in r["nio_per_fold"].items():
        for meth, rows in m.items():
            cells = [f"{'—' if v['f1'] is None else format(v['f1'], '.3f')} ({v['n_nio']}, {v['predicted']:.1f})"
                     for v in rows.values()]
            L.append(f"| {name} | {'raw' if meth == 'raw' else 'BCTS'} | " + " | ".join(cells) + " |")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    r = main()
    print(r["sentence"])
