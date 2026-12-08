"""Seed verdicts for the usefulness budget differences, and intervals for Jev.

The usefulness tables gave each model's budget values with intervals, and an earlier comparison of Kev-4B with the
surface baseline used the seed mean only (+7.2 [+0.6, +14.0] at the top 5%). Here every FlakeBench detection row of
the usefulness tables minus each baseline, at the top 1/5/10% budgets (flaky per 100 reviewed) and on fold-averaged
AUPRC, paired on the same 1,000 project resamples (the statistics of `sixway_head.py`): the seed-mean difference with
its interval and, for fine-tuned models, k/3 (seeds whose own interval is above / below zero). A difference counts
only at 3/3 for fine-tuned models; a hosted model answers once, so its single interval decides. The one usefulness
sentence that names Jev now carries intervals (`usefulness.py`).
    python scripts/budget_seeds.py      # -> results/budget_seeds/budget_seeds.{json,md}
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

OUT = ROOT / "results" / "budget_seeds"
STATS = ("top1_per_100", "top5_per_100", "top10_per_100", "auprc_fold")
LABELS = {"top1_per_100": "Top 1%", "top5_per_100": "Top 5%", "top10_per_100": "Top 10%", "auprc_fold": "AUPRC (fold-avg)"}


def _module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def verdict(d, k_ahead, k_behind, k_of):
    """'ahead' / 'behind' / 'level' by the rule: 3/3 for fine-tuned models, the single interval for hosted ones."""
    if k_of > 1:
        return "ahead" if k_ahead == k_of else "behind" if k_behind == k_of else "level"
    return "ahead" if d["lo"] > 0 else "behind" if d["hi"] < 0 else "level"


def main(out=OUT):
    usefulness, names_in_input, top_pairs, sixway_head = (
        _module(n) for n in ("usefulness", "names_in_input", "top_pairs", "sixway_head"))
    zeroshot = _module("hosted_zeroshot_score")
    from src.eval.bootstrap import project_resamples
    ids, y, groups, fold = usefulness.detection_panel("flakebench")
    folds = sorted(np.unique(fold).tolist())
    cols, seeds_of, bases = {}, {}, []
    for family, name, src in usefulness.DETECTION["flakebench"]:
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
    fns = {k: sixway_head.stats_fn(v, y, fold, folds, usefulness, names_in_input) for k, v in cols.items()}
    n = len(ids)
    nan = lambda x: np.nan if x is None else float(x)
    point = {k: f(np.ones(n)) for k, f in fns.items()}
    draws = {k: {s: [] for s in STATS} for k in fns}
    for idx in project_resamples(groups):
        w = np.bincount(idx, minlength=n).astype(float)
        for k, f in fns.items():
            v = f(w)
            for s in STATS:
                draws[k][s].append(nan(v[s]))
    res = {}
    for name, seeds in seeds_of.items():
        if name in bases:
            continue
        res[name] = {}
        for base in bases:
            res[name][base] = {}
            for s in STATS:
                b0, bd = point[base, "fit"][s], np.asarray(draws[base, "fit"][s])
                per = {sd: top_pairs.interval(point[name, sd][s] - b0, np.asarray(draws[name, sd][s]) - bd) for sd in seeds}
                mean_d = np.mean([draws[name, sd][s] for sd in seeds], axis=0) - bd
                d = top_pairs.interval(float(np.mean([point[name, sd][s] for sd in seeds])) - b0, mean_d)
                ka, kb = sum(v["lo"] > 0 for v in per.values()), sum(v["hi"] < 0 for v in per.values())
                res[name][base][s] = {"diff": d, "k_ahead": ka, "k_behind": kb, "k_of": len(seeds),
                                      "verdict": verdict(d, ka, kb, len(seeds))}
    useful = json.loads((ROOT / "results/usefulness/usefulness.json").read_text(encoding="utf-8"))["categorization"]["FlakeBench"]
    jev = {m: {meth: {k: useful["models"][m][meth]["top1"][k] for k in ("point", "lo", "hi")} for meth in ("raw", "bcts")}
           for m in ("Kev-4B", "Clef", "Jev")}
    result = {"differences": res, "top1_categorization": jev}
    out.mkdir(parents=True, exist_ok=True)
    (out / "budget_seeds.json").write_text(json.dumps(result, indent=1, default=float) + "\n", encoding="utf-8")
    (out / "budget_seeds.md").write_text(render(result), encoding="utf-8")
    return result


def render(r):
    L = ["# Seed verdicts for the usefulness budget differences", "",
         "`python scripts/budget_seeds.py`. FlakeBench detection, raw scores. Each cell: model minus baseline, "
         "flaky tests found per 100 reviewed at the budget (AUPRC fold-averaged in the last column), seed mean "
         "[95% project-clustered interval], then k/3 above / below for fine-tuned models. **Bold** = ahead by the "
         "rule (3/3 for fine-tuned models; the single interval for the hosted ones, which answer once).", ""]
    for base in next(iter(r["differences"].values())):
        L += [f"## Minus {base}", "", "| Model | " + " | ".join(LABELS[s] for s in STATS) + " |",
              "|---" * (len(STATS) + 1) + "|"]
        for name, by in r["differences"].items():
            cells = []
            for s in STATS:
                v = by[base][s]
                nd = 3 if s.startswith("auprc") else 1
                d = v["diff"]
                txt = f"{d['point']:+.{nd}f} [{d['lo']:+.{nd}f}, {d['hi']:+.{nd}f}]"
                if v["k_of"] > 1:
                    txt += f" {v['k_ahead']}/{v['k_behind']}"
                cells.append(f"**{txt}**" if v["verdict"] == "ahead" else txt)
            L.append(f"| {name} | " + " | ".join(cells) + " |")
        L.append("")
    t = r["top1_categorization"]
    f = lambda v: f"{100 * v['point']:.0f} [{100 * v['lo']:.0f}, {100 * v['hi']:.0f}]"
    L += ["## The usefulness sentence that names Jev (FlakeBench top-1, flaky tests, per 100)", "",
          "| Model | Raw | BCTS |", "|---|---|---|"]
    L += [f"| {m} | {f(v['raw'])} | {f(v['bcts'])} |" for m, v in t.items()]
    L += ["", "The usefulness sentence now reads with these intervals and says only that the paired differences with "
          "Kev-4B include zero (`top_pairs.py`), since \"similar\" would be an equivalence claim (`equivalence.py`).", ""]
    return "\n".join(L)


if __name__ == "__main__":
    main()
