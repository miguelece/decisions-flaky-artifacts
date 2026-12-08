"""Decision value under realistic failure shares.

The decision analysis (`decisions.py`) asked whether a model's labels save review effort at FlakeBench's own mix, 3.4%
flaky. Among real CI failures the flaky share is far higher, so this reruns the cost analysis on a population of
failures with flaky share pi in SHARES:

  probabilities  each decision-analysis model's calibrated P(flaky) (Platt; for the hosted models on their six-way
                 P(flaky)) and length-only's, with known-prior correction from the source share (FlakeBench's
                 276 / 8,210; the validation folds are prevalence-matched to it) to pi (`reweight`, a pure class-prior
                 change);
  population     the 8,210 tests reweighted to share pi: flaky tests by pi / pi_s, non-flaky by (1 - pi) / (1 - pi_s).
                 This assumes a flaky test's score does not depend on whether it failed (not testable here);
  cost           per 1,000 failures, the decision analysis's rule: label flaky iff P(flaky) > C / (C + 1); a
                 non-flaky failure labelled flaky costs C (a missed real failure), a flaky one labelled non-flaky
                 costs 1 (a needless review). Reviewing every failure costs 1000 * pi. Saving = review-all minus model
                 cost, at C = 10 and 50 with a 95% project-clustered interval (seed mean, 1,000 resamples);
  break-even     the cost ratio C (log grid, 1 to 1,000) up to which the seed-mean saving stays positive from C = 1.
Budgets (the usefulness tables): at each top-1/5/10% budget of the raw ranking, TPR (recall) and FPR, and the precision
those imply at each share, pi * TPR / (pi * TPR + (1 - pi) * FPR) (the same score threshold, applied to a population
with share pi).
Top 100: Kev-4B's binary head, raw: non-flaky tests among its 100 highest P(flaky), per seed (ties counted in
proportion, as the usefulness tables count them).
    python scripts/decision_shares.py      # -> results/decision_shares/decision_shares.{json,md}
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.calibration.posthoc import reweight
from src.data.folds import project_key
from src.eval.bootstrap import project_resamples
from src.pipeline import BASELINES, LENGTH_BASELINES_DIR, LOADERS

OUT = ROOT / "results" / "decision_shares"
SHARES = (0.034, 0.10, 0.25, 0.50, 0.75)
RATIOS = (10, 50)
GRID = np.logspace(0, 3, 601)
NAMES = {"codebert_ce": "CodeBERT CE", "codebert_focal_flakebench": "FlakyLens focal", "laya512_rlcd_advnone": "RLCD Laya-512", "laya512_ce": "CE-only Laya-512",
         "kev4b": "Kev-4B (binary head)", "clef": "Clef (six-way P(flaky))", "clef-flash": "Clef-flash (six-way P(flaky))",
         "jev": "Jev (six-way P(flaky))", "length": "Length-only"}


def _module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- cost at a share

def shift(p, source, target):
    """Binary P(flaky) under a class-prior change from `source` to `target`."""
    P = np.column_stack([1 - p, p])
    return reweight(P, [1 - source, source], [1 - target, target])[:, 1]


def weights(y, source, target):
    """Per-test weights that turn a sample with flaky share `source` into one with share `target` (mean 1)."""
    return np.where(y == 1, target / source, (1 - target) / (1 - source))


def cost(p, y, w, ratio):
    """Per 1,000 weighted tests: the cost of the decision analysis's labels and of reviewing every failure."""
    flag = p > ratio / (ratio + 1)
    c = ratio * (flag & (y == 0)) + (~flag & (y == 1))
    W = w.sum()
    return 1000 * float(np.sum(w * c)) / W, 1000 * float(np.sum(w * y)) / W


def saving(p, y, w, ratio):
    model, review = cost(p, y, w, ratio)
    return review - model


def first_loss(grid, savings):
    """The last C of the run of positive savings that starts at the grid's first C (None if that one does not
    save). Savings are not monotone in C: as the threshold C / (C + 1) nears 1, a model may flag a handful of tests
    that happen to be flaky and edge back above zero, so a later positive stretch is not a break-even."""
    last = None
    for c, s in zip(grid, savings):
        if s <= 1e-9:
            break
        last = float(c)
    return last


def break_even(ps, y, w, grid=GRID):
    """The cost ratio up to which the mean saving over `ps` (one P(flaky) per seed) stays positive from C = 1."""
    return first_loss(grid, [np.mean([saving(p, y, w, c) for p in ps]) for c in grid])


# ---------------------------------------------------------------- budgets

def tpr_fpr(budget, y, w, frac):
    """TPR and FPR of flagging the top `frac` of the weight (`usefulness.py`'s `Budget.found`, ties in proportion)."""
    found, n = budget.found(y, w, frac)
    pos, neg = float(np.sum(w * y)), float(np.sum(w * (1 - y)))
    return {"tpr": found / pos if pos > 0 else None, "fpr": (n - found) / neg if neg > 0 else None}


def precision_at(tpr, fpr, share):
    d = share * tpr + (1 - share) * fpr
    return share * tpr / d if d > 0 else None


# ---------------------------------------------------------------- sources

def sources():
    """{name: {seed: (ids, calibrated P(flaky))}} for the decision analysis's models and length-only, plus by_id."""
    decisions = _module("decisions")
    by_id = {r["test_id"]: r for r in LOADERS["flakebench"]()}
    runs, missing = decisions.run_sources(by_id)
    if missing:
        raise FileNotFoundError(f"decision-analysis runs missing: {missing}")
    src = {}
    for key, per in {**runs, **decisions.hosted_sources(by_id)}.items():
        src[NAMES[key]] = {str(s): (ids, probs[primary]) for s, (ids, probs, primary) in per.items()}
    length = pd.read_csv(LENGTH_BASELINES_DIR / BASELINES["length"].format(dataset="flakebench")).set_index("test_id")["p_flaky"]
    ids = next(iter(src.values()))["42"][0]
    src[NAMES["length"]] = {"fit": (ids, length.loc[ids].to_numpy(float))}
    return src, by_id


def aligned(src, by_id):
    """One test order for every model: {name: [P per seed]}, y, groups, ids."""
    first = next(iter(src.values()))
    ids = sorted(next(iter(first.values()))[0])
    out = {}
    for name, per in src.items():
        arr = []
        for _, (tid, p) in per.items():
            where = {t: i for i, t in enumerate(tid)}
            if set(where) != set(ids):
                raise ValueError(f"{name}: test sets differ")
            arr.append(np.asarray(p, float)[[where[t] for t in ids]])
        out[name] = arr
    y = np.array([by_id[t]["label_binary"] for t in ids])
    groups = np.array([project_key(by_id[t]["project"]) for t in ids])
    return out, y, groups, ids


def interval(point, draws):
    v = np.asarray(draws, float)
    lo, hi = np.quantile(v[~np.isnan(v)], [0.025, 0.975])
    return {"point": float(point), "lo": float(lo), "hi": float(hi)}


def main(out=OUT):
    usefulness = _module("usefulness")
    src, by_id = sources()
    models, y, groups, ids = aligned(src, by_id)
    n = len(y)
    pi_s = float(y.mean())
    resamples = list(project_resamples(groups))
    boots = [np.bincount(idx, minlength=n).astype(float) for idx in resamples]

    # Cost and break-even per share.
    cost_rows = {}
    for share in SHARES:
        w = weights(y, pi_s, share)
        for name, ps in models.items():
            shifted = [shift(p, pi_s, share) for p in ps]
            row = {"break_even": break_even(shifted, y, w)}
            for c in RATIOS:
                point = float(np.mean([saving(p, y, w, c) for p in shifted]))
                draws = [np.mean([saving(p, y, w * b, c) for p in shifted]) for b in boots]
                per_seed = [saving(p, y, w, c) for p in shifted]
                row[f"{c}x"] = {"review_all": cost(shifted[0], y, w, c)[1], "saving": interval(point, draws),
                                "saving_per_seed": per_seed,
                                "flagged_share": float(np.mean([np.sum(w * (p > c / (c + 1))) / w.sum() for p in shifted]))}
            cost_rows.setdefault(str(share), {})[name] = row
        print(f"  share {share}", flush=True)

    # TPR / FPR at the usefulness budgets (raw ranking, the usefulness rows) and precision against the prior.
    budget_rows = {}
    for _, name, s in usefulness.DETECTION["flakebench"]:
        if s[0] == "run":
            maps = [usefulness.run_scores(s[1], s[2], seed) for seed in s[3]]
        elif s[0] == "hosted":
            maps = [usefulness.hosted_scores(s[1], s[2], _module("hosted_zeroshot_score"))]
        else:
            maps = [usefulness.csv_scores(s[1])]
        budgets = [usefulness.Budget(np.array([m[t] for t in ids], float)) for m in maps]
        row = {}
        for frac in usefulness.CUTS:
            key = f"top{int(round(100 * frac))}"
            pts = [tpr_fpr(b, y, np.ones(n), frac) for b in budgets]
            tpr, fpr = np.mean([p["tpr"] for p in pts]), np.mean([p["fpr"] for p in pts])
            dr = []
            for b in boots:
                q = [tpr_fpr(bb, y, b, frac) for bb in budgets]
                dr.append((np.mean([x["tpr"] for x in q]), np.mean([x["fpr"] for x in q])))
            dr = np.array(dr)
            row[key] = {"tpr": interval(tpr, dr[:, 0]), "fpr": interval(fpr, dr[:, 1]),
                        "precision": {str(sh): interval(precision_at(tpr, fpr, sh),
                                                        [precision_at(a, f, sh) for a, f in dr]) for sh in SHARES}}
        budget_rows[name] = row

    # Top 100, Kev-4B binary head, raw.
    kev = [usefulness.Budget(np.array([usefulness.run_scores("kev4b", "binary", s)[t] for t in ids], float))
           for s in usefulness.SEEDS]
    per_seed = {str(s): 100 - b.found(y, np.ones(n), 100 / n)[0] for s, b in zip(usefulness.SEEDS, kev)}
    draws = [np.mean([100 - b.found(y, w, 100 / w.sum())[0] for b in kev]) for w in boots]
    top100 = {"per_seed": per_seed, "mean": interval(float(np.mean(list(per_seed.values()))), draws)}

    result = {"shares": list(SHARES), "source_share": pi_s, "ratios": list(RATIOS), "cost": cost_rows,
              "budgets": budget_rows, "top100_kev4b_binary_nonflaky": top100,
              "assumption": "a flaky test's score does not depend on whether it failed"}
    out.mkdir(parents=True, exist_ok=True)
    (out / "decision_shares.json").write_text(json.dumps(result, indent=1, default=float) + "\n", encoding="utf-8")
    (out / "decision_shares.md").write_text(render(result), encoding="utf-8")
    return result


# ---------------------------------------------------------------- report

def render(r):
    sh = r["shares"]
    pct = lambda s: f"{100 * float(s):g}%"
    L = ["# Decision value at realistic failure shares", "",
         "`python scripts/decision_shares.py`. Population: failing tests whose flaky share is "
         + ", ".join(pct(s) for s in sh) + f". Each model's calibrated P(flaky) is prior-corrected from FlakeBench's "
         f"{100 * r['source_share']:.1f}% to that share, and the 8,210 tests are reweighted to it; this assumes a "
         "flaky test's score does not depend on whether it failed. A non-flaky failure labelled flaky costs C (a "
         "missed real failure); a flaky failure labelled non-flaky costs 1 (a needless review); reviewing every "
         "failure costs 1,000 × share per 1,000 failures. Saving = review-all minus model cost; 95% project-clustered "
         "interval of the seed mean. Break-even = the cost ratio up to which the saving stays positive, counting up from C = 1 (savings are not monotone in C; a later stretch where a model flags a few tests that happen to be flaky does not count).", "",
         "## Break-even cost ratio", "", "| Model | " + " | ".join(pct(s) for s in sh) + " |",
         "|---" * (len(sh) + 1) + "|"]
    names = list(r["cost"][str(sh[0])])
    be = lambda v: "none" if v is None else ("> 1,000" if v >= 999 else f"{v:.0f}")
    for n in names:
        L.append(f"| {n} | " + " | ".join(be(r["cost"][str(s)][n]["break_even"]) for s in sh) + " |")
    for c in r["ratios"]:
        L += ["", f"## Saving per 1,000 failures at {c}× (review all = 1,000 × share)", "",
              "| Model | " + " | ".join(f"{pct(s)} (review all {1000 * float(s):.0f})" for s in sh) + " |",
              "|---" * (len(sh) + 1) + "|"]
        for n in names:
            cells = []
            for s in sh:
                v = r["cost"][str(s)][n][f"{c}x"]["saving"]
                cells.append(f"{v['point']:+.1f} [{v['lo']:+.1f}, {v['hi']:+.1f}]")
            L.append(f"| {n} | " + " | ".join(cells) + " |")
    L += ["", "## TPR and FPR at the usefulness tables' review budgets (raw ranking, FlakeBench)", "",
          "| Model | Top 1%: TPR / FPR | Top 5%: TPR / FPR | Top 10%: TPR / FPR |", "|---|---|---|---|"]
    f = lambda v: f"{v['point']:.3f} [{v['lo']:.3f}, {v['hi']:.3f}]"
    for n, row in r["budgets"].items():
        L.append(f"| {n} | " + " | ".join(f"{f(row[k]['tpr'])} / {f(row[k]['fpr'])}" for k in ("top1", "top5", "top10")) + " |")
    L += ["", "## Precision against the flaky share (the same score threshold as each budget)", "",
          "Flaky tests per 100 flagged when the threshold that flags the top 5% of FlakeBench is applied to a "
          "population with the given flaky share.", "",
          "| Model | " + " | ".join(pct(s) for s in sh) + " |", "|---" * (len(sh) + 1) + "|"]
    for n, row in r["budgets"].items():
        L.append(f"| {n} | " + " | ".join(
            f"{100 * row['top5']['precision'][str(s)]['point']:.0f} [{100 * row['top5']['precision'][str(s)]['lo']:.0f}, "
            f"{100 * row['top5']['precision'][str(s)]['hi']:.0f}]" for s in sh) + " |")
    t = r["top100_kev4b_binary_nonflaky"]
    L += ["", "## Top 100 (Kev-4B, binary head, raw)", "",
          f"Non-flaky tests among the 100 FlakeBench tests Kev-4B rates most likely flaky: "
          + ", ".join(f"seed {s} {v:.1f}" for s, v in t["per_seed"].items())
          + f"; mean {t['mean']['point']:.1f} [{t['mean']['lo']:.1f}, {t['mean']['hi']:.1f}]. They are tests, not "
          "failures: FlakeBench labels every test, failing or not.", ""]
    return "\n".join(L)


if __name__ == "__main__":
    res = main()
    print(json.dumps(res["top100_kev4b_binary_nonflaky"], default=float))
