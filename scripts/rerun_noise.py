"""Rerun noise per metric and a smallest meaningful difference (project decision, 2026-11-01).

Rerun noise is how much a statistic moves when the same configuration runs again with the same seed, data and
folds. Sources on disk, no new runs:
  trained models, same config and seed retrained (GPU training is not bit-reproducible):
    FlakeBench detection  CodeBERT CE retrained with the same seeds (`codebert_ce_saved`, which only saves weights),
                          seeds 42-44;
    FlakeBench six-way    the category-transfer retraining's `*_sixway_xrf` runs (CodeBERT CE, RLCD and CE-only
                          Laya-512), which also score ReproFlake and train identically, seeds 42-44;
    ReproFlake four-way   the category-transfer retraining's `*_reproflake_xfb` runs (CodeBERT CE, FlakyLens focal,
                          RLCD and CE-only Laya-512), seeds 42-44;
    IDoFT detection       the IDoFT -> FlakeBench transfer's `*_idoft_xfb` seed-42 reruns of the IDoFT detection runs
                          at seed 42 (CodeBERT CE, RLCD and CE-only Laya-512); only seed 42 has an original;
  Jev, its repeat run of the context arms (three arms per dataset, `results/jev_repeat/repeat.json`).
Not measurable here: Kev-4B (its runs were rescored, never retrained; a rescore moves at most 1.2e-4), Clef and
Clef-flash (identical answers on repeated requests), and the hosted models on FlakeBench (the repeat run covered
IDoFT and ReproFlake only).

Statistics, each as the ranking tables compute it: fold-averaged detection AUPRC (six-way heads: 1 - P(non-flaky)),
flaky per 100 reviewed at the top 1/5/10%, Platt Brier skill (fitted per fold on validation ids; reference: the
pooled test set's own flaky share), FlakeBench flaky-only macro-F1 and top-1, ReproFlake four-way and ID/OD/TD
macro-F1 and top-1; categories raw and BCTS (fix_absent).
For each pair, d = rerun - original. Per metric, over the pairs of trained models: RMS(d), the largest |d|, and the
single-run noise SD sigma = RMS(d) / sqrt(2). A difference between two models' three-seed means carries rerun noise
of SD sigma * sqrt(2/3); one between two single runs (a per-seed verdict), sigma * sqrt(2). The proposed threshold
per SESOI key is the larger of the starting point set in advance and 1.96 * sigma * sqrt(2/3) (the three-seed-mean
noise band, which the equivalence tests and the ranking claims use), rounded up to the starting point's step. Jev's
repeat is shown beside it.
    python scripts/rerun_noise.py       # -> results/rerun_noise/rerun_noise.{json,md}
"""
import importlib.util
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.calibration.posthoc import PlattScaling
from src.eval.metrics import brier_skill_score

OUT = ROOT / "results" / "rerun_noise"
RUNS = ROOT / "results" / "runs"
SEEDS = (42, 43, 44)
# (table, model, original run, rerun, head, seeds)
PAIRS = [
    ("flakebench", "CodeBERT CE", "codebert_ce", "codebert_ce_saved", "binary", SEEDS),
    ("flakebench", "CodeBERT CE", "codebert_ce_sixway", "codebert_ce_sixway_xrf", "sixway", SEEDS),
    ("flakebench", "RLCD Laya-512", "laya512_rlcd_advnone_sixway", "laya512_rlcd_advnone_sixway_xrf", "sixway", SEEDS),
    ("flakebench", "CE-only Laya-512", "laya512_ce_sixway", "laya512_ce_sixway_xrf", "sixway", SEEDS),
    ("idoft", "CodeBERT CE", "codebert_ce_idoft", "codebert_ce_idoft_xfb", "binary", (42,)),
    ("idoft", "RLCD Laya-512", "laya512_rlcd_advnone_idoft", "laya512_rlcd_advnone_idoft_xfb", "binary", (42,)),
    ("idoft", "CE-only Laya-512", "laya512_ce_idoft", "laya512_ce_idoft_xfb", "binary", (42,)),
    ("reproflake", "CodeBERT CE", "codebert_ce_reproflake", "codebert_ce_reproflake_xfb", "fourway", SEEDS),
    ("reproflake", "FlakyLens focal", "codebert_focal_reproflake", "codebert_focal_reproflake_xfb", "fourway", SEEDS),
    ("reproflake", "RLCD Laya-512", "laya512_rlcd_advnone_reproflake", "laya512_rlcd_advnone_reproflake_xfb", "fourway", SEEDS),
    ("reproflake", "CE-only Laya-512", "laya512_ce_reproflake", "laya512_ce_reproflake_xfb", "fourway", SEEDS),
]
# statistic -> metric key (the equivalence tests split macro_f1 and topk by dataset)
KEY = {("flakebench", "auprc_fold"): "fb_auprc", ("idoft", "auprc_fold"): "idoft_auprc",
       ("flakebench", "brier_skill"): "brier_skill", ("idoft", "brier_skill"): "brier_skill",
       ("flakebench", "top1_per_100"): "per_100", ("flakebench", "top5_per_100"): "per_100",
       ("flakebench", "top10_per_100"): "per_100",
       ("flakebench", "macro_f1|raw"): "macro_f1", ("flakebench", "macro_f1|bcts"): "macro_f1",
       ("reproflake", "four_way|raw"): "macro_f1", ("reproflake", "four_way|bcts"): "macro_f1",
       ("reproflake", "idodtd|raw"): "macro_f1", ("reproflake", "idodtd|bcts"): "macro_f1",
       ("flakebench", "top1|raw"): "topk", ("flakebench", "top1|bcts"): "topk",
       ("reproflake", "top1|raw"): "topk", ("reproflake", "top1|bcts"): "topk"}
# Jev's repeat statistics (repeat.json) -> (SESOI key, label); IDoFT AUPRC there is pooled
JEV_KEYS ={("idoft", "raw", "auprc"): ("idoft_auprc", "AUPRC (pooled), raw"),
          ("idoft", "platt", "brier_skill"): ("brier_skill", "Brier skill, Platt"),
          ("reproflake", "raw", "macro_f1"): ("macro_f1", "four-way macro-F1, raw"),
          ("reproflake", "bcts", "macro_f1"): ("macro_f1", "four-way macro-F1, BCTS"),
          ("reproflake", "raw", "macro_f1_three_way"): ("macro_f1", "ID/OD/TD macro-F1, raw"),
          ("reproflake", "bcts", "macro_f1_three_way"): ("macro_f1", "ID/OD/TD macro-F1, BCTS")}
Z = 1.96
# The starting points set in advance, the floor of each proposal
START = {"fb_auprc": 0.02, "idoft_auprc": 0.01, "macro_f1": 0.05, "brier_skill": 0.02, "topk": 0.03, "per_100": 3.0}


def _module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


# ---------------------------------------------------------------- detection

def _binary_z(logits, head):
    """Two-column logits for Platt: the binary head's own, or (log P(non-flaky), log P(flaky)) from six-way."""
    z = np.asarray(logits, float)
    if head == "binary":
        return z
    p = np.exp(z - z.max(1, keepdims=True))
    p0 = np.clip(p[:, 0] / p.sum(1), 1e-12, 1 - 1e-12)
    return np.stack([np.log(p0), np.log1p(-p0)], axis=1)


def detection_run(run, head, seed, ids, by_id):
    """(raw P(flaky), Platt P(flaky)) in `ids` order; Platt fitted per fold on that fold's validation predictions."""
    raw, platt = {}, {}
    for k in range(1, 5):
        d = RUNS / run / f"fold{k}_seed{seed}"
        val, test = _read_jsonl(d / "predictions_val.jsonl"), _read_jsonl(d / "predictions_test.jsonl")
        zv, zt = _binary_z([r["logits"] for r in val], head), _binary_z([r["logits"] for r in test], head)
        yv = [int(by_id[r["test_id"]]["label_binary"]) for r in val]
        cal = PlattScaling().fit(zv, yv, [r["test_id"] for r in val])
        pt = cal.apply(zt, [r["test_id"] for r in test])[:, 1]
        for r, q in zip(test, pt):                   # raw as usefulness.run_scores reads it
            raw[r["test_id"]] = float(r["probs"][1] if head == "binary" else 1.0 - r["probs"][0])
            platt[r["test_id"]] = float(q)
    if set(raw) != set(ids):
        raise ValueError(f"{run} seed {seed}: predictions cover {len(raw)} tests, the panel {len(ids)}")
    return np.array([raw[t] for t in ids]), np.array([platt[t] for t in ids])


def detection_stats(raw, platt, y, fold, usefulness, names_in_input, sixway_head):
    folds = sorted(np.unique(fold).tolist())
    s = sixway_head.stats_fn(raw, y, fold, folds, usefulness, names_in_input)(np.ones(len(y)))
    return {"auprc_fold": s["auprc_fold"], **{f"top{c}_per_100": s[f"top{c}_per_100"] for c in (1, 5, 10)},
            "brier_skill": brier_skill_score(platt, y)}


# ---------------------------------------------------------------- categories

def flakebench_category_probs(run, seed, panel, by_id, folds, per_category, category_metrics):
    ids, probs, _ = category_metrics.run_probs(run, seed, (1, 2, 3, 4), by_id)
    z = {split: {k: {r["test_id"]: np.asarray(r["logits"], float)
                     for r in _read_jsonl(RUNS / run / f"fold{k}_seed{seed}" / f"predictions_{split}.jsonl")}
                 for k in range(1, 5)} for split in ("val", "test")}
    return {"raw": per_category.aligned(panel, ids, probs["raw"]),
            "bcts": per_category.fix_absent_probs(panel, by_id, folds, z["val"], z["test"])}


def category_stats(P, panel, table, statistics, usefulness):
    """Macro-F1 (FlakeBench flaky-only; ReproFlake four-way and ID/OD/TD) and top-1, as the paired tests among the top
    models and the usefulness tables compute them."""
    w = np.ones(len(panel.ids))
    fl = panel.flaky.astype(float)
    bank = lambda cats, keep: statistics.F1Bank(statistics.argmax_labels(P, cats)[None], panel.y, keep, cats)
    out = {}
    if table == "flakebench":
        out["macro_f1"] = float(bank(panel.cats, panel.flaky).macro(w)[0])
    else:
        NIO = panel.labels.index("NIO")
        sec = [c for c in panel.cats if c != NIO]
        every = np.ones(len(panel.ids), bool)
        out["four_way"] = float(bank(panel.cats, every).macro(w)[0])
        out["idodtd"] = float(bank(sec, panel.flaky & (panel.y != NIO)).macro(w)[0])
    out["top1"] = usefulness.topk_stats(P, panel.y, panel.cats, fl, w)["top1"]
    return out


# ---------------------------------------------------------------- noise

def noise(diffs):
    """{n, rms, max_abs, sigma, band_mean3, band_single} of a list of rerun - original differences."""
    d = np.asarray(diffs, float)
    rms = float(np.sqrt(np.mean(d ** 2)))
    sigma = rms / math.sqrt(2)
    return {"n": int(len(d)), "rms": rms, "max_abs": float(np.max(np.abs(d))), "sigma": sigma,
            "band_mean3": Z * sigma * math.sqrt(2 / 3), "band_single": Z * sigma * math.sqrt(2)}


def propose(start, band):
    """The larger of the starting point and `band`, rounded up to the starting point's step."""
    step = 0.01 if start < 1 else 1.0
    return max(start, math.ceil(band / step - 1e-9) * step)


def collect():
    usefulness, names_in_input, sixway_head, per_category, category_metrics, top_pairs = (
        _module(n) for n in ("usefulness", "names_in_input", "sixway_head", "per_category", "category_metrics",
                             "top_pairs"))
    reproflake_scores = per_category._module("reproflake_scores")
    stats = lambda P, panel, table: category_stats(P, panel, table, top_pairs.statistics, usefulness)
    det ={ds: usefulness.detection_panel(ds) for ds in ("flakebench", "idoft")}
    recs = {ds: {r["test_id"]: r for r in usefulness.LOADERS[ds]()} for ds in det}
    fb_panel, fb_by_id, fb_folds = per_category.flakebench_panel()
    rf_panel, rf_data = per_category.reproflake_panel(reproflake_scores)
    rows = []
    for table, model, orig, rerun, head, seeds in PAIRS:
        for seed in seeds:
            vals = {}
            for which, run in (("original", orig), ("rerun", rerun)):
                v = {}
                if table in det:
                    ids, y, _, fold = det[table]
                    raw, platt = detection_run(run, head, seed, ids, recs[table])
                    v.update(detection_stats(raw, platt, y, fold, usefulness, names_in_input, sixway_head))
                    if table == "idoft":
                        v = {k: v[k] for k in ("auprc_fold", "brier_skill")}
                if head == "sixway":
                    for meth, P in flakebench_category_probs(run, seed, fb_panel, fb_by_id, fb_folds, per_category,
                                                             category_metrics).items():
                        v.update({f"{k}|{meth}": x for k, x in stats(P, fb_panel, "flakebench").items()})
                if head == "fourway":
                    lg = reproflake_scores.trained_logits(run, seed)
                    if lg is None:
                        raise FileNotFoundError(f"{run} seed {seed}")
                    raw, cal, _ = reproflake_scores.probabilities(lg, rf_data)
                    for meth, P in (("raw", raw), ("bcts", cal)):
                        v.update({f"{k}|{meth}": x for k, x in stats(P, rf_panel, "reproflake").items()})
                vals[which] = v
            for stat in vals["original"]:
                a, b = vals["original"][stat], vals["rerun"][stat]
                if a is None or b is None:
                    continue
                rows.append({"table": table, "model": model, "head": head, "original": orig, "rerun": rerun, "seed": seed,
                             "stat": stat, "key": KEY[table, stat], "value_original": a, "value_rerun": b, "d": b - a})
            print(f"  {table} {model} {head} seed {seed}", flush=True)
    return rows


def jev_rows(path=ROOT / "results" / "jev_repeat" / "repeat.json"):
    r = json.loads(path.read_text(encoding="utf-8"))
    out = []
    for (ds, meth, stat), (key, label) in JEV_KEYS.items():
        pts = r["datasets"][ds]["methods"][meth]["points"]
        for arm in ("test_only", "no_sentence", "sentence"):
            a, b = pts[f"{arm}@1"][stat], pts[f"{arm}@2"][stat]
            out.append({"table": ds, "model": "Jev", "arm": arm, "stat": label, "key": key, "value_original": a,
                        "value_rerun": b, "d": b - a})
    return out


def summarize(rows, jev, start):
    by_key = defaultdict(list)
    by_stat = defaultdict(list)
    for x in rows:
        by_key[x["key"]].append(x["d"])
        by_stat[x["table"], x["stat"]].append(x["d"])
    jev_key = defaultdict(list)
    for x in jev:
        jev_key[x["key"]].append(x["d"])
    keys = {}
    for k, s in start.items():
        n = noise(by_key[k]) if by_key[k] else None
        keys[k] = {"start": s, "trained": n, "jev": noise(jev_key[k]) if jev_key[k] else None,
                   "proposed": propose(s, n["band_mean3"]) if n else s,
                   "basis": "trained-model reruns, three-seed-mean band" if n else "no rerun measures it; starting point kept"}
    by_table = defaultdict(list)
    for x in rows:
        by_table[x["key"], x["table"]].append(x["d"])
    per_table = {}
    for (k, t), d in sorted(by_table.items()):
        n = noise(d)
        per_table[f"{k} | {t}"] = {**n, "proposed": propose(start[k], n["band_mean3"])}
    return {"keys": keys, "per_table": per_table,
            "per_statistic": {f"{t} | {s}": noise(v) for (t, s), v in by_stat.items()}}


def main(out=OUT):
    rows = collect()
    jev = jev_rows()
    res = {"pairs": rows, "jev": jev, **summarize(rows, jev, START), "sesoi_start": START}
    out.mkdir(parents=True, exist_ok=True)
    (out / "rerun_noise.json").write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8")
    (out / "rerun_noise.md").write_text(render(res), encoding="utf-8")
    return res


NAMES = {"fb_auprc": "FlakeBench detection AUPRC (fold-averaged)", "idoft_auprc": "IDoFT detection AUPRC (fold-averaged)",
         "macro_f1": "Macro-F1 (FlakeBench flaky-only; ReproFlake four-way and ID/OD/TD)", "brier_skill": "Brier skill (Platt)",
         "topk": "Top-1 accuracy (share)", "per_100": "Flaky per 100 reviewed (top 1/5/10%)"}


def _f(x, nd=3):
    return "—" if x is None else f"{x:.{nd}f}"


def render(r):
    L = ["# Rerun noise per metric and a smallest meaningful difference", "",
         "`python scripts/rerun_noise.py`. Rerun noise: how much a statistic moves when the same configuration runs "
         "again with the same seed, data and folds (GPU training is not bit-reproducible). Each pair is an original run "
         "and its same-seed retrain; d = rerun − original. σ = RMS(d) / √2 is one run's noise SD. A difference between two "
         "models' three-seed means carries noise SD σ·√(2/3); between two single runs (a per-seed verdict), σ·√2. "
         "Proposed threshold: the larger of the starting point set in advance and 1.96·σ·√(2/3), rounded up to its "
         "step.", "",
         "Not measured here: Kev-4B (rescored, never retrained; a rescore moves at most 1.2e-4), Clef and Clef-flash "
         "(identical answers on repeated requests), and the hosted models on FlakeBench.", "",
         "## Proposed thresholds (for approval)", "",
         "| SESOI key | Statistic | Starting point | Pairs | Largest \\|d\\| | σ (one run) | Noise band, 3-seed means | "
         "Noise band, single runs | Jev: largest \\|d\\| (pairs) | Proposed |", "|---|---|---|---|---|---|---|---|---|---|"]
    for k, v in r["keys"].items():
        n, j = v["trained"], v["jev"]
        nd = 1 if k == "per_100" else 3
        L.append(f"| {k} | {NAMES[k]} | {v['start']:g} | {n['n'] if n else 0} | {_f(n and n['max_abs'], nd)} | "
                 f"{_f(n and n['sigma'], nd)} | {_f(n and n['band_mean3'], nd)} | {_f(n and n['band_single'], nd)} | "
                 f"{_f(j and j['max_abs'], nd)}{f' ({j[chr(110)]})' if j else ''} | **{v['proposed']:g}** |")
    L += ["", "## The same by dataset (trained models)", "",
          "| SESOI key | Dataset | Pairs | Largest \\|d\\| | σ (one run) | Noise band, 3-seed means | Proposed for this dataset |",
          "|---|---|---|---|---|---|---|"]
    for name, n in r["per_table"].items():
        k, t = name.split(" | ")
        nd = 1 if k == "per_100" else 3
        L.append(f"| {k} | {t} | {n['n']} | {_f(n['max_abs'], nd)} | {_f(n['sigma'], nd)} | {_f(n['band_mean3'], nd)} | "
                 f"{n['proposed']:g} |")
    L += ["", "## Per statistic (trained models)", "", "| Table | Statistic | Pairs | RMS(d) | Largest \\|d\\| | σ |",
          "|---|---|---|---|---|---|"]
    for name, n in r["per_statistic"].items():
        t, s = name.split(" | ")
        nd = 1 if "per_100" in s else 3
        L.append(f"| {t} | {s} | {n['n']} | {_f(n['rms'], nd)} | {_f(n['max_abs'], nd)} | {_f(n['sigma'], nd)} |")
    L += ["", "## Pairs", "", "| Table | Model | Original → rerun | Seed | Statistic | Original | Rerun | d |",
          "|---|---|---|---|---|---|---|---|"]
    for x in r["pairs"]:
        nd = 1 if "per_100" in x["stat"] else 3
        L.append(f"| {x['table']} | {x['model']} | `{x['original']}` → `{x['rerun']}` | {x['seed']} | {x['stat']} | "
                 f"{x['value_original']:.{nd}f} | {x['value_rerun']:.{nd}f} | {x['d']:+.{nd}f} |")
    L += ["", "## Jev's repeat run", "", "| Table | Arm | Statistic | Run 1 | Run 2 | d |", "|---|---|---|---|---|---|"]
    for x in r["jev"]:
        L.append(f"| {x['table']} | {x['arm']} | {x['stat']} | {x['value_original']:.3f} | {x['value_rerun']:.3f} | {x['d']:+.3f} |")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    print(json.dumps({k: v["proposed"] for k, v in main()["keys"].items()}))
