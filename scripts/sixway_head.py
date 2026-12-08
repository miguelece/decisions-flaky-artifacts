"""Kev-4B's six-way head against the surface baseline.

Kev-4B's six-way head, P(flaky) = 1 - P(non-flaky), raw, on FlakeBench, minus each baseline (length-only; length +
surface features), paired on the same 1,000 project resamples, per seed (k/3) and for the seed mean:
  * AUPRC fold-averaged (the ranking measure; `names_in_input.py` computed it, and this reproduces it), and pooled
    (0.152);
  * flaky tests found per 100 reviewed at the usefulness tables' top-1/5/10% budgets (ranked pooled, ties in
    proportion).
The binary head beside it, on the same statistics, for comparison. The binary head stays primary unless the six-way
head clears 3/3 against length + surface features (project decision, 2026-11-01).
    python scripts/sixway_head.py      # -> results/sixway_head/sixway_head.{json,md}
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

OUT = ROOT / "results" / "sixway_head"
HEADS = {"Kev-4B (six-way head)": ("kev4b_sixway", "sixway"), "Kev-4B (binary head)": ("kev4b", "binary")}
BASES = {"Length-only": "predictions_flakebench_fresh_length.csv",
         "Length + surface features": "predictions_flakebench_fresh_length_plus_boundary.csv"}


def _module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def stats_fn(score, y, fold, folds, usefulness, names_in_input):
    """f(w) -> {statistic: value} for one score column."""
    rank, budget = usefulness.per_category.Ranking(score), usefulness.Budget(score)

    def f(w):
        out = {"auprc_fold": names_in_input.fold_mean_ap(rank, y, w, fold, folds), "auprc_pooled": rank.ap(y, w)}
        for frac in usefulness.CUTS:
            found, n = budget.found(y, w, frac)
            out[f"top{int(round(100 * frac))}_per_100"] = 100 * found / n if n > 0 else None
        return out
    return f


def main(out=OUT):
    usefulness, names_in_input, top_pairs = (_module(n) for n in ("usefulness", "names_in_input", "top_pairs"))
    from src.eval.bootstrap import project_resamples
    ids, y, groups, fold = usefulness.detection_panel("flakebench")
    folds = sorted(np.unique(fold).tolist())
    cols = {}
    for name, (run, head) in HEADS.items():
        for s in usefulness.SEEDS:
            m = usefulness.run_scores(run, head, s)
            cols[name, str(s)] = np.array([m[t] for t in ids], float)
    for name, f in BASES.items():
        m = usefulness.csv_scores(f)
        cols[name, "fit"] = np.array([m[t] for t in ids], float)
    fns = {k: stats_fn(v, y, fold, folds, usefulness, names_in_input) for k, v in cols.items()}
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
    res = {}
    for head in HEADS:
        res[head] = {}
        for base in BASES:
            res[head][base] = {}
            for s in keys:
                b0, bd = point[base, "fit"][s], np.asarray(draws[base, "fit"][s])
                per = {seed: top_pairs.interval(point[head, seed][s] - b0, np.asarray(draws[head, seed][s]) - bd)
                       for seed in map(str, usefulness.SEEDS)}
                mean_p = np.mean([point[head, seed][s] for seed in per])
                mean_d = np.mean([draws[head, seed][s] for seed in per], axis=0)
                res[head][base][s] = {"head": float(mean_p), "baseline": float(b0),
                                      "diff": top_pairs.interval(mean_p - b0, mean_d - bd), "per_seed": per,
                                      "k_ahead": sum(v["lo"] > 0 for v in per.values()),
                                      "k_behind": sum(v["hi"] < 0 for v in per.values())}
    six = res["Kev-4B (six-way head)"]["Length + surface features"]
    result = {"results": res, "clears_3_of_3": {s: six[s]["k_ahead"] == 3 for s in keys},
              "primary_question_open": six["auprc_fold"]["k_ahead"] == 3}
    out.mkdir(parents=True, exist_ok=True)
    (out / "sixway_head.json").write_text(json.dumps(result, indent=1, default=float) + "\n", encoding="utf-8")
    (out / "sixway_head.md").write_text(render(result), encoding="utf-8")
    return result


LABELS = {"auprc_fold": "AUPRC, fold-averaged (ranking)", "auprc_pooled": "AUPRC, pooled",
          "top1_per_100": "Top 1%: flaky per 100 reviewed", "top5_per_100": "Top 5%: flaky per 100 reviewed",
          "top10_per_100": "Top 10%: flaky per 100 reviewed"}


def render(r):
    L = ["# Kev-4B's six-way head against the surface baseline", "",
         "`python scripts/sixway_head.py`. FlakeBench detection, raw P(flaky); each head is the mean over seeds "
         "42-44; difference = head minus baseline, paired on the same 1,000 project resamples, 95% interval; k/3 = "
         "seeds whose own interval is above / below zero. The binary head stays primary unless the six-way head clears "
         "3/3 against length + surface features (project decision, 2026-11-01).", ""]
    for head, by in r["results"].items():
        L += [f"## {head}", "", "| Statistic | Baseline | Head | Baseline value | Difference [95% CI] | k/3 above / below |",
              "|---|---|---|---|---|---|"]
        for base, st in by.items():
            for s, v in st.items():
                nd = 3 if s.startswith("auprc") else 1
                d = v["diff"]
                L.append(f"| {LABELS[s]} | {base} | {v['head']:.{nd}f} | {v['baseline']:.{nd}f} | "
                         f"{d['point']:+.{nd}f} [{d['lo']:+.{nd}f}, {d['hi']:+.{nd}f}] | {v['k_ahead']} / {v['k_behind']} |")
        L.append("")
    c = r["clears_3_of_3"]
    L += ["## Verdict", "",
          "Six-way head against length + surface features, 3/3 seeds ahead: "
          + ", ".join(f"{LABELS[s]} {'yes' if v else 'no'}" for s, v in c.items()) + ".",
          "Ranking (fold-averaged AUPRC) clears 3/3: " + ("**yes — which head is primary is left to a project decision**." if
                                                       r["primary_question_open"] else "no; the binary head stays primary."), ""]
    return "\n".join(L)


if __name__ == "__main__":
    res = main()
    print(res["clears_3_of_3"], res["primary_question_open"])
