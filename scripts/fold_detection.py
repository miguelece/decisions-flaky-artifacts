"""Detection AUPRC, pooled beside fold-averaged.

Every detection row of the usefulness tables on FlakeBench and IDoFT, raw scores, beside each baseline (length-only;
length + surface features), on the same 1,000 project resamples:
  * AUPRC pooled (the first preliminary analysis's and the usefulness tables') and fold-averaged (the ranking measure), each with
    the paired difference against each baseline: seed-mean interval and, for fine-tuned models, k/3 above / below;
  * a flag wherever the verdict (3/3 for fine-tuned models; the single interval for hosted ones) differs between
    pooled and fold-averaged;
  * a random-ranking row: pooled AUPRC = the flaky share, fold-averaged = the mean of the folds' shares;
  * on IDoFT (85% flaky), AUPRC with non-flaky as the positive class (ranked by 1 - P(flaky)), pooled and
    fold-averaged, with the random row at the non-flaky share.
    python scripts/fold_detection.py      # -> results/fold_detection/fold_detection.{json,md}
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

OUT = ROOT / "results" / "fold_detection"
DATASETS = ("flakebench", "idoft")
COMPARED = ("auprc_pooled", "auprc_fold")


def _module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def stats_fn(score, y, fold, folds, per_category, names_in_input, nonflaky):
    """f(w) -> {statistic: value}; with `nonflaky`, also AUPRC with non-flaky as the positive class."""
    rank = per_category.Ranking(score)
    neg = per_category.Ranking(-score) if nonflaky else None

    def f(w):
        out = {"auprc_pooled": rank.ap(y, w), "auprc_fold": names_in_input.fold_mean_ap(rank, y, w, fold, folds)}
        if neg is not None:
            out["nf_auprc_pooled"] = neg.ap(1 - y, w)
            out["nf_auprc_fold"] = names_in_input.fold_mean_ap(neg, 1 - y, w, fold, folds)
        return out
    return f


def verdict(d, ka, kb, k_of):
    if k_of > 1:
        return "ahead" if ka == k_of else "behind" if kb == k_of else "level"
    return "ahead" if d["lo"] > 0 else "behind" if d["hi"] < 0 else "level"


def score_dataset(dataset, usefulness, names_in_input, top_pairs, zeroshot):
    from src.eval.bootstrap import project_resamples
    ids, y, groups, fold = usefulness.detection_panel(dataset)
    folds = sorted(np.unique(fold).tolist())
    nonflaky = y.mean() > 0.5
    cols, seeds_of, bases = {}, {}, []
    for _, name, src in usefulness.DETECTION[dataset]:
        if src[0] == "run":
            maps = {str(s): usefulness.run_scores(src[1], src[2], s) for s in src[3]}
        elif src[0] == "hosted":
            maps = {"zero-shot": usefulness.hosted_scores(src[1], src[2], zeroshot)}
        else:
            maps = {"fit": usefulness.csv_scores(src[1])}
            bases.append(name)
        seeds_of[name] = list(maps)
        for s, m in maps.items():
            cols[name, s] = np.array([m[t] for t in ids], float)
    fns = {k: stats_fn(v, y, fold, folds, usefulness.per_category, names_in_input, nonflaky) for k, v in cols.items()}
    n = len(ids)
    nan = lambda x: np.nan if x is None else float(x)
    point = {k: f(np.ones(n)) for k, f in fns.items()}
    keys = list(next(iter(point.values())))
    draws = {k: {s: [] for s in keys} for k in fns}
    for idx in project_resamples(groups):
        w = np.bincount(idx, minlength=n).astype(float)
        for k, f in fns.items():
            v = f(w)
            for s in keys:
                draws[k][s].append(nan(v[s]))
    models = {}
    for name, seeds in seeds_of.items():
        mean_d = {s: np.mean([draws[name, sd][s] for sd in seeds], axis=0) for s in keys}
        row = {"seeds": seeds, "values": {s: top_pairs.interval(float(np.mean([point[name, sd][s] for sd in seeds])), mean_d[s])
                                          for s in keys}}
        if name not in bases:
            for base in bases:
                comp = {}
                for s in COMPARED:
                    b0, bd = point[base, "fit"][s], np.asarray(draws[base, "fit"][s])
                    per = {sd: top_pairs.interval(point[name, sd][s] - b0, np.asarray(draws[name, sd][s]) - bd) for sd in seeds}
                    d = top_pairs.interval(row["values"][s]["point"] - b0, mean_d[s] - bd)
                    ka, kb = sum(v["lo"] > 0 for v in per.values()), sum(v["hi"] < 0 for v in per.values())
                    comp[s] = {"diff": d, "k_ahead": ka, "k_behind": kb, "k_of": len(seeds), "verdict": verdict(d, ka, kb, len(seeds))}
                comp["verdict_changes"] = comp["auprc_pooled"]["verdict"] != comp["auprc_fold"]["verdict"]
                row[f"minus {base}"] = comp
        models[name] = row
    shares = [float(y[fold == k].mean()) for k in folds]
    random = {"auprc_pooled": float(y.mean()), "auprc_fold": float(np.mean(shares))}
    if nonflaky:
        random.update({"nf_auprc_pooled": float(1 - y.mean()), "nf_auprc_fold": float(np.mean([1 - s for s in shares]))})
    return {"n": n, "n_flaky": int(y.sum()), "random": random, "models": models}


def main(out=OUT):
    usefulness, names_in_input, top_pairs, zeroshot = (
        _module(n) for n in ("usefulness", "names_in_input", "top_pairs", "hosted_zeroshot_score"))
    res = {ds: score_dataset(ds, usefulness, names_in_input, top_pairs, zeroshot) for ds in DATASETS}
    out.mkdir(parents=True, exist_ok=True)
    (out / "fold_detection.json").write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8")
    (out / "fold_detection.md").write_text(render(res), encoding="utf-8")
    return res


def render(r):
    f = lambda v: f"{v['point']:.3f} [{v['lo']:.3f}, {v['hi']:.3f}]"

    def d(c):
        x = c["diff"]
        s = f"{x['point']:+.3f} [{x['lo']:+.3f}, {x['hi']:+.3f}]" + (f" {c['k_ahead']}/{c['k_behind']}" if c["k_of"] > 1 else "")
        return f"**{s}**" if c["verdict"] == "ahead" else s

    L = ["# Detection AUPRC, pooled beside fold-averaged", "",
         "`python scripts/fold_detection.py`. Raw scores, frozen folds, 1,000 project resamples. Pooled ranks the "
         "four test folds together (each scored by its own model and calibration-free raw scores); fold-averaged "
         "averages the four per-fold AUPRCs (the ranking measure for the second preliminary analysis). Differences: model minus baseline, "
         "seed mean [95% interval], k/3 above / below for fine-tuned models; **bold** = ahead (3/3, or the single "
         "interval for hosted models). ⚑ = the verdict differs between pooled and fold-averaged.", ""]
    changes = []
    for ds, x in r.items():
        rnd = x["random"]
        L += [f"## {'FlakeBench' if ds == 'flakebench' else 'IDoFT (binary subset)'}: {x['n']:,} tests, "
              f"{x['n_flaky']:,} flaky", "",
              "| Model | AUPRC pooled | − length-only | − length + surface | AUPRC fold-avg | − length-only | − length + surface |",
              "|---|---|---|---|---|---|---|"]
        for name, m in x["models"].items():
            v = m["values"]
            if "minus Length-only" not in m:
                L.append(f"| {name} | {f(v['auprc_pooled'])} | | | {f(v['auprc_fold'])} | | |")
                continue
            cells = []
            for s in ("auprc_pooled", "auprc_fold"):
                cells.append(f(v[s]))
                for base in ("Length-only", "Length + surface features"):
                    c = m[f"minus {base}"]
                    flag = " ⚑" if c["verdict_changes"] and s == "auprc_fold" else ""
                    cells.append(d(c[s]) + flag)
                    if c["verdict_changes"] and s == "auprc_fold":
                        changes.append((ds, name, base, c["auprc_pooled"]["verdict"], c["auprc_fold"]["verdict"],
                                        d(c["auprc_pooled"]), d(c["auprc_fold"])))
            L.append(f"| {name} | " + " | ".join(cells) + " |")
        L.append(f"| *random ranking* | {rnd['auprc_pooled']:.3f} | | | {rnd['auprc_fold']:.3f} | | |")
        L.append("")
        if "nf_auprc_pooled" in rnd:
            L += ["### IDoFT, non-flaky as the positive class (ranked by 1 − P(flaky))", "",
                  "| Model | AUPRC pooled | AUPRC fold-avg |", "|---|---|---|"]
            L += [f"| {name} | {f(m['values']['nf_auprc_pooled'])} | {f(m['values']['nf_auprc_fold'])} |"
                  for name, m in x["models"].items()]
            L += [f"| *random ranking* | {rnd['nf_auprc_pooled']:.3f} | {rnd['nf_auprc_fold']:.3f} |", ""]
    L += ["## Verdicts that change from pooled to fold-averaged", ""]
    if changes:
        L += [f"- {('FlakeBench' if ds == 'flakebench' else 'IDoFT')}, {n} minus {b}: pooled {pv} ({pd}) → "
              f"fold-averaged {fv} ({fd})." for ds, n, b, pv, fv, pd, fd in changes]
    else:
        L.append("None.")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    main()
