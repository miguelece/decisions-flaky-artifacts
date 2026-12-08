"""Fix categories with fixed-twin false-positive rates: detection confidence by fix category at IDoFT's base rate.

The fix-category analysis reported, per FlakyFix fix category, the mean Platt P(flaky) of IDoFT flaky tests and the
share with P >= 0.5. At IDoFT's 85% flaky share a constant forecast of 0.85 scores 100% on that share, so the share
says nothing alone. This script adds, for the fix-category analysis's `_xfb` models (seeds 42-44, Platt per fold, its
`run_probs`):
  * the **fixed-twin false-positive rate**: among the fixed (non-flaky) versions of the category's tests (the context
    experiment's twin pairs, both kept in the frozen folds), the share with P(flaky) >= 0.5, and their mean P(flaky);
  * the within-pair gap: mean P(flaky) of the category's flaky tests minus that of their fixed twins;
  * 95% project-clustered intervals (1,000 resamples of IDoFT projects; the seed mean on each resample);
  * reference rows: a constant 0.847 forecast (IDoFT's flaky share) and all IDoFT non-flaky tests;
  * the FlakyFix-vs-rest gap: mean P(flaky) of the FlakyFix-matched flaky tests minus that of IDoFT's other flaky
    tests, with its interval.
The 44 both-label pairs (identical test code) are kept; a model cannot separate those by construction.
    python scripts/fix_category_twins.py      # -> results/fix_category_twins/fix_category_twins.{json,md}
"""
import csv
import importlib.util
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

OUT = ROOT / "results" / "fix_category_twins"
MAPPING = ROOT / "results/fix_categories/mapping.csv"
TWINS = ROOT / "results/context/idoft_twins.csv"
NAMES = {"kev4b_idoft_xfb": "Kev-4B", "codebert_focal_idoft_xfb": "FlakyLens focal",
         "laya512_ce_idoft_xfb": "CE-only Laya-512", "laya512_rlcd_advnone_idoft_xfb": "RLCD Laya-512"}
SMALL = 10


def _module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def groups_and_twins(ids, y):
    """{group: [flaky test indices]}, {flaky index: fixed-twin index} on the panel's order."""
    pos = {t: i for i, t in enumerate(ids)}
    twin = {}
    with open(TWINS, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["both_kept"] == "True" and r["flaky_test_id"] in pos and r["fixed_test_id"] in pos:
                twin[pos[r["flaky_test_id"]]] = pos[r["fixed_test_id"]]
    groups = defaultdict(list)
    matched = set()
    with open(MAPPING, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["test_id"] not in pos:
                continue
            i = pos[r["test_id"]]
            matched.add(i)
            for c in filter(None, r["categories"].split(";")):
                groups[c].append(i)
            groups["(all FlakyFix-matched)"].append(i)
    groups["(IDoFT flaky, not in FlakyFix)"] = [i for i in np.nonzero(y == 1)[0] if i not in matched]
    return dict(groups), twin


def group_stats(p, w, members, twin):
    """Weighted: mean P and share >= 0.5 on the members; on their fixed twins; and the within-pair gap."""
    m = np.asarray(members)
    t = np.array([twin[i] for i in members if i in twin], int)
    pm = np.array([i for i in members if i in twin], int)
    def wmean(v, ix):
        ww = w[ix]
        return float(np.sum(ww * v) / ww.sum()) if len(ix) and ww.sum() > 0 else np.nan
    return {"mean_p": wmean(p[m], m), "tpr": wmean((p[m] >= 0.5).astype(float), m),
            "twin_mean_p": wmean(p[t], t), "twin_fpr": wmean((p[t] >= 0.5).astype(float), t),
            "pair_gap": wmean(p[pm], pm) - wmean(p[t], t) if len(t) else np.nan}


def interval(point, draws):
    v = np.asarray(draws, float)
    v = v[~np.isnan(v)]
    if not len(v) or np.isnan(point):
        return {"point": None, "lo": None, "hi": None}
    lo, hi = np.quantile(v, [0.025, 0.975])
    return {"point": float(point), "lo": float(lo), "hi": float(hi)}


def main(out=OUT):
    usefulness, fix_categories = _module("usefulness"), _module("fix_categories")
    from src.eval.bootstrap import project_resamples
    ids, y, groups_arr, _ = usefulness.detection_panel("idoft")
    groups, twin = groups_and_twins(ids, y)
    nonflaky = np.nonzero(y == 0)[0]
    boots = [np.bincount(idx, minlength=len(ids)).astype(float) for idx in project_resamples(groups_arr)]
    ones = np.ones(len(ids))
    order = sorted([g for g in groups if not g.startswith("(")], key=lambda g: (-len(groups[g]), g)) + \
        ["(all FlakyFix-matched)", "(IDoFT flaky, not in FlakyFix)"]
    res = {"groups": {g: {"n": len(groups[g]), "n_twins": sum(i in twin for i in groups[g])} for g in order},
           "models": {}}
    for run, name in NAMES.items():
        ps = []
        for s in (42, 43, 44):
            pr = fix_categories.run_probs(run, s)
            if pr is None:
                continue
            ps.append(np.array([pr[t][1] for t in ids], float))
        mean_stats = lambda w, g: {k: np.mean([group_stats(p, w, groups[g], twin)[k] for p in ps]) for k in
                                   ("mean_p", "tpr", "twin_mean_p", "twin_fpr", "pair_gap")}
        rows = {}
        for g in order:
            pt = mean_stats(ones, g)
            dr = [mean_stats(b, g) for b in boots]
            rows[g] = {k: interval(pt[k], [d[k] for d in dr]) for k in pt}
        fpr = lambda w: np.mean([float(np.sum(w[nonflaky] * (p[nonflaky] >= 0.5)) / w[nonflaky].sum()) for p in ps])
        rows["(all IDoFT non-flaky)"] = {"fpr": interval(fpr(ones), [fpr(b) for b in boots])}
        a, r_ = groups["(all FlakyFix-matched)"], groups["(IDoFT flaky, not in FlakyFix)"]
        gap = lambda w: np.mean([float(np.sum(w[a] * p[a]) / w[a].sum() - np.sum(w[r_] * p[r_]) / w[r_].sum()) for p in ps])
        res["models"][name] = {"seeds": len(ps), "rows": rows,
                               "flakyfix_minus_rest": interval(gap(ones), [gap(b) for b in boots])}
        print(f"  {name}", flush=True)
    res["constant"] = {"forecast": float(y.mean()), "tpr": 1.0, "twin_fpr": 1.0, "pair_gap": 0.0}
    out.mkdir(parents=True, exist_ok=True)
    (out / "fix_category_twins.json").write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8")
    (out / "fix_category_twins.md").write_text(render(res, order), encoding="utf-8")
    return res


def render(r, order):
    f = lambda v, nd=2: "—" if v is None or v.get("point") is None else f"{v['point']:.{nd}f} [{v['lo']:.{nd}f}, {v['hi']:.{nd}f}]"
    s = lambda v: "—" if v is None or v.get("point") is None else f"{v['point']:+.2f} [{v['lo']:+.2f}, {v['hi']:+.2f}]"
    c = r["constant"]
    L = ["# Fix categories at IDoFT's base rate, with fixed-twin false-positive rates", "",
         "`python scripts/fix_category_twins.py`. IDoFT, Platt P(flaky) per fold, mean over seeds 42-44, 95% project-"
         "clustered intervals. For each FlakyFix fix category: its flaky tests' mean P(flaky) and share with P ≥ 0.5 "
         "(the fix-category analysis's columns); the same on their fixed (non-flaky) twins, the share being a "
         "false-positive rate; and the within-pair gap (flaky minus fixed twin). † fewer than 10 tests. The constant "
         "row is a forecast of "
         f"{c['forecast']:.3f} for every test: it flags every flaky test and every fixed twin, with no gap.", ""]
    for name, m in r["models"].items():
        L += [f"## {name}", "", "| Category | n (twins) | Flaky: mean P | Flaky: share ≥ 0.5 | Fixed twin: mean P | "
              "Fixed twin: share ≥ 0.5 (FPR) | Pair gap |", "|---|---|---|---|---|---|---|"]
        for g in order:
            x, n = m["rows"][g], r["groups"][g]
            tag = " †" if not g.startswith("(") and n["n"] < SMALL else ""
            L.append(f"| {g}{tag} | {n['n']} ({n['n_twins']}) | {f(x['mean_p'])} | {f(x['tpr'])} | {f(x['twin_mean_p'])} | "
                     f"{f(x['twin_fpr'])} | {s(x['pair_gap'])} |")
        L.append(f"| (all IDoFT non-flaky) | | | | | {f(m['rows']['(all IDoFT non-flaky)']['fpr'])} | |")
        L.append(f"| *constant {c['forecast']:.2f}* | | {c['forecast']:.2f} | 1.00 | {c['forecast']:.2f} | 1.00 | +0.00 |")
        L += ["", f"FlakyFix-matched minus other IDoFT flaky tests, mean P(flaky): {s(m['flakyfix_minus_rest'])}.", ""]
    return "\n".join(L)


if __name__ == "__main__":
    main()
