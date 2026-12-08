"""Follow-up L5 (the project decisions of 2026-11-24, approved "Run the checks"): A6's cost model with a cost for
false negatives. Per 1,000 failures, relative to investigating every failure (the feedback answers, point 3):

    saving = 1000 * [P(flaky, called flaky) * 1 - P(real, called flaky) * r - P(flaky, called not flaky) * d]

r = 10 and 50 (a real failure called flaky is a missed regression); d = 0, 1 and 5 (a flaky failure called not flaky
misdirects the debugging, in review units); flaky shares 3.4, 10, 25, 50 and 75%; Kev-4B's binary head, Jev and Clef
(six-way P(flaky)), each after Platt. Everything else is A6's (`scripts/decision_shares.py`): T9's calibrated
probabilities, the known-prior shift to each share, the population reweighted to it, the seed mean, and a 95%
project-clustered interval over A6's 1,000 resamples.

For each model, share, r and d:
  decision rule   label flaky iff P(flaky) > r / (r + 1 + d), the rule that minimizes the expected cost for a calibrated
                  probability (at d = 0, T9's C / (C + 1)); its saving with the interval;
  best threshold  the threshold on the grid 0, 0.001, ..., 0.999 plus the rule's own (and "flag nothing") whose
                  seed-mean saving is highest, with that saving. In-sample, so it is optimistic: a description, not a
                  recommendation;
and per model, share and d:
  break-even      A6's: the cost ratio C (log grid, 1 to 1,000) up to which the seed-mean saving under the rule
                  C / (C + 1 + d) stays positive from C = 1 (None: it does not pay even at C = 1).
At d = 0 the script reproduces A6's saved break-even points, savings and intervals for the three models, or stops.

    python scripts/false_negative_cost.py      # -> results/label_conflicts/l5.{json,md}
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.eval.bootstrap import project_resamples

OUT = ROOT / "results" / "label_conflicts"
A6_JSON = ROOT / "results" / "decision_shares" / "decision_shares.json"
MODELS = ("Kev-4B (binary head)", "Jev (six-way P(flaky))", "Clef (six-way P(flaky))")
SHORT = {"Kev-4B (binary head)": "Kev-4B", "Jev (six-way P(flaky))": "Jev", "Clef (six-way P(flaky))": "Clef"}
RATIOS = (10, 50)
DS = (0, 1, 5)
THRESHOLDS = np.round(np.arange(0, 1000) / 1000, 3)
TOL = 1e-9
BARRED = ("issue", "T4", "A22",
          "review", "Review", "P6", "lesson", "Lesson", "pass_")


def _module(name):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def rule(r, d):
    """The cost-minimizing threshold for a calibrated P(flaky): flag iff p * (1 + d) > (1 - p) * r."""
    return r / (r + 1 + d)


def saving(flag, y, w, r, d):
    """Per 1,000 weighted failures. `w` may be one weight vector or a matrix of them (one row per resample)."""
    tp, fp, fn = flag & (y == 1), flag & (y == 0), ~flag & (y == 1)
    W = np.atleast_2d(w)
    s = 1000 * (W @ tp - r * (W @ fp) - d * (W @ fn)) / W.sum(axis=1)
    return s if np.ndim(w) == 2 else float(s[0])


def counts_at(p, y, w, thresholds):
    """Weighted TP, FP and FN (per 1,000) of flagging p > t, for every t, by one sort."""
    order = np.argsort(p, kind="mergesort")
    ps, ys, ws = p[order], y[order], w[order]
    pos_tail = np.concatenate([np.cumsum((ws * ys)[::-1])[::-1], [0.0]])
    neg_tail = np.concatenate([np.cumsum((ws * (1 - ys))[::-1])[::-1], [0.0]])
    start = np.searchsorted(ps, thresholds, side="right")              # first index with p > t
    W = ws.sum()
    tp, fp = pos_tail[start], neg_tail[start]
    return 1000 * tp / W, 1000 * fp / W, 1000 * (pos_tail[0] - tp) / W


def best_threshold(ps, y, w, r, d, thresholds=THRESHOLDS):
    """(threshold or None for "flag nothing", seed-mean saving) maximizing the seed-mean saving on the grid."""
    s = np.mean([tp - r * fp - d * fn for tp, fp, fn in (counts_at(p, y, w, thresholds) for p in ps)], axis=0)
    flag_none = -d * 1000 * float(np.sum(w * y)) / float(w.sum())
    i = int(np.argmax(s))
    if flag_none > s[i] + TOL:
        return None, flag_none
    return float(thresholds[i]), float(s[i])


def break_even(ps, y, w, d, grid):
    """A6's break-even with the d-aware rule: the last C of the positive run from C = 1 (None if C = 1 loses)."""
    A6 = _module("decision_shares")
    th = np.array([rule(c, d) for c in grid])
    s = np.mean([tp - c_fp - d * fn for tp, c_fp, fn in
                 ((tp, grid * fp, fn) for tp, fp, fn in (counts_at(p, y, w, th) for p in ps))], axis=0)
    return A6.first_loss(grid, s)


def compute(A6):
    src, by_id = A6.sources()
    models, y, groups, ids = A6.aligned(src, by_id)
    n, pi_s = len(y), float(y.mean())
    boots = np.array([np.bincount(idx, minlength=n).astype(float) for idx in project_resamples(groups)])
    out = {}
    for share in A6.SHARES:
        w = A6.weights(y, pi_s, share)
        for name in MODELS:
            shifted = [A6.shift(p, pi_s, share) for p in models[name]]
            cell = {}
            for d in DS:
                row = {"break_even": break_even(shifted, y, w, d, A6.GRID)}
                for r in RATIOS:
                    t = rule(r, d)
                    flags = [p > t for p in shifted]
                    point = float(np.mean([saving(f, y, w, r, d) for f in flags]))
                    draws = np.mean([saving(f, y, boots * w, r, d) for f in flags], axis=0)
                    bt, bs = best_threshold(shifted, y, w, r, d, np.union1d(THRESHOLDS, [t]))
                    row[f"r{r}"] = {"rule_threshold": t, "saving": A6.interval(point, draws),
                                    "saving_per_seed": [saving(f, y, w, r, d) for f in flags],
                                    "flagged_share": float(np.mean([np.sum(w * f) / w.sum() for f in flags])),
                                    "best_threshold": bt, "best_saving": bs}
                cell[f"d{d}"] = row
            out.setdefault(str(share), {})[name] = cell
        print(f"  share {share}", flush=True)
    return {"shares": list(A6.SHARES), "ratios": list(RATIOS), "d": list(DS), "source_share": pi_s, "cells": out,
            "resamples": int(len(boots))}


def check_against_a6(r, a6):
    """At d = 0 the rule, savings, intervals and break-even points are A6's."""
    bad = []
    for share, per in r["cells"].items():
        for name, cell in per.items():
            ref = a6["cost"][share][name]
            got = cell["d0"]
            be, rbe = got["break_even"], ref["break_even"]
            if (be is None) != (rbe is None) or (be is not None and abs(be - rbe) > TOL):
                bad.append(f"{share} {name} break-even {be} vs {rbe}")
            for c in RATIOS:
                g, f = got[f"r{c}"]["saving"], ref[f"{c}x"]["saving"]
                if any(abs(g[k] - f[k]) > 1e-7 for k in ("point", "lo", "hi")):
                    bad.append(f"{share} {name} r={c} saving {g} vs {f}")
    return bad


def check_monotone(r):
    """More cost per false negative never raises the best saving: at every threshold the saving falls with d, so its
    maximum does too. (The rule's saving need not: its threshold moves with d.)"""
    bad = []
    for share, per in r["cells"].items():
        for name, cell in per.items():
            for c in RATIOS:
                b = [cell[f"d{d}"][f"r{c}"]["best_saving"] for d in DS]
                if any(b[i + 1] > b[i] + TOL for i in range(len(DS) - 1)):
                    bad.append(f"{share} {name} r={c}: best saving rises with d")
                if any(cell[f"d{d}"][f"r{c}"]["best_saving"] + 1e-6 < cell[f"d{d}"][f"r{c}"]["saving"]["point"]
                       for d in DS):                        # the rule's threshold is on the searched grid
                    bad.append(f"{share} {name} r={c}: the rule beats the best threshold")
    return bad


def fmt(x, nd=1):
    return "—" if x is None else f"{x:+.{nd}f}"


def render(r):
    L = ["# L5: the cost model with a cost for false negatives", "",
         "Generated by `python scripts/false_negative_cost.py` (the project decisions of 2026-11-24; approved on "
         "2026-11-24). Per 1,000 failures, relative to investigating every failure: saving = flaky failures called "
         "flaky x 1 - real failures called flaky x r - flaky failures called not flaky x d. Calibrated P(flaky) "
         "(Platt), shifted to each flaky share, seed mean; 95% project-clustered interval over "
         f"{r['resamples']} resamples. At d = 0 every value equals the earlier cost analysis (checked).", "",
         "**Rule** = flag iff P(flaky) > r / (r + 1 + d), the cost-minimizing threshold for a calibrated probability. "
         "**Best** = the threshold on a 0.001 grid with the highest seed-mean saving on these tests (in-sample, so "
         "optimistic; \"none\" = flagging nothing is best). **Break-even** = the cost ratio up to which the rule's "
         "saving stays positive from 1 (— = it does not pay at 1).", ""]
    for name in MODELS:
        L += [f"## {SHORT[name]}", "",
              "| Share | d | Break-even | r = 10: rule saving [95%] | best threshold (saving) | "
              "r = 50: rule saving [95%] | best threshold (saving) |", "|---|---|---|---|---|---|---|"]
        for share in r["cells"]:
            for d in r["d"]:
                c = r["cells"][share][name][f"d{d}"]
                cells = []
                for k in RATIOS:
                    x = c[f"r{k}"]
                    s = x["saving"]
                    cells += [f"{s['point']:+.1f} [{s['lo']:+.1f}, {s['hi']:+.1f}]",
                              f"{'none' if x['best_threshold'] is None else format(x['best_threshold'], '.3f')} "
                              f"({x['best_saving']:+.1f})"]
                be = c["break_even"]
                L.append(f"| {100 * float(share):g}% | {d} | {'—' if be is None else format(be, '.2f')} | "
                         + " | ".join(cells) + " |")
        L.append("")
    return "\n".join(L)


def main(out=OUT):
    A6 = _module("decision_shares")
    r = compute(A6)
    bad = check_against_a6(r, json.loads(A6_JSON.read_text(encoding="utf-8"))) + check_monotone(r)
    if bad:
        raise SystemExit(f"L5: checks failed: {bad[:10]}")
    md, js = render(r), json.dumps(r, indent=1, default=float) + "\n"
    barred_found = [w for w in BARRED if w in md + js]
    if barred_found:
        raise SystemExit(f"L5: barred words in the shared output: {barred_found}")
    out.mkdir(parents=True, exist_ok=True)
    (out / "false_negative_cost.json").write_text(js, encoding="utf-8")
    (out / "false_negative_cost.md").write_text(md, encoding="utf-8")
    return r


if __name__ == "__main__":
    main()
