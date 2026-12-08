"""Borderline intervals at 10,000 resamples, with Monte Carlo SEs (project decisions of 2026-11-03).

Scope (project decision, 2026-11-03: "Both", "1.0 per 100"):
* every verdict the two-level intervals recompute (`two_level.py`: the margins over the floor, the sensitivity
  columns, the usefulness budget differences, the context experiment, the category transfer), under both rules: the
  published one (the project-only interval; for fine-tuned models all three seeds' own intervals, 3/3) and the
  two-level one (the two-level interval and, for fine-tuned models, 3/3 as well; `two_level.py::new_verdict`).
A cell is **borderline** when a bound of its project-only, two-level or per-seed interval at the published 1,000
resamples is within 0.01 of zero, or within 1.0 on the budget differences' per-100 statistics.

Resamples: the two-level machinery at 10,000 resamples, read as ten replicates of 1,000. Replicate 0 is the two-level
run's own draws (the published project draws, its seed and run draws), so it must reproduce every published interval
and verdict; the report stops if one differs. Replicates 1-9 draw projects, seeds and Jev's runs from per-resample
generators (`two_level.py::project_draws`, `seed_pick`, `run_pick`). Every verdict cell is resampled, borderline or
not.

The Monte Carlo SE of a bound comes from the order statistics of its 10,000 values (`mcse`). A cell's verdict is
**not stable** under a rule when the ten replicates do not all give the same verdict, when 10,000 resamples give a
different verdict from the published 1,000, or when moving any bound the verdict rests on by 2 Monte Carlo SEs across
zero could change it.

    python scripts/borderline.py run categories   # -> results/borderline/categories.json (also budget_seeds,
                                                  #    context, category_transfer)
    python scripts/borderline.py report           # -> results/borderline/borderline.{json,md}
"""
import argparse
import importlib.util
import itertools
import json
import os
import sys
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

# One BLAS thread per process, before numpy, as in `two_level.py` (many small calibration fits in forked workers).
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

_spec = importlib.util.spec_from_file_location("two_level", ROOT / "scripts" / "two_level.py")
two_level = importlib.util.module_from_spec(_spec)
sys.modules["two_level"] = two_level   # the worker pool pickles `two_level._chunk` by module name
_spec.loader.exec_module(two_level)

OUT = ROOT / "results" / "borderline"
TWO_LEVEL_OUT = ROOT / "results" / "two_level"
RESAMPLES = 10_000
REPLICATE = two_level.N_RESAMPLES          # replicate size; replicate 0 is the published draws
NEAR, NEAR_PER_100 = 0.01, 1.0       # "within 0.01 of zero"; the budget differences' per-100 statistics
                                     # (project decision, 2026-11-03)
MC_Z = 2                             # a bound within 2 Monte Carlo SEs of zero could fall on either side
CHECK_TOL = two_level.CHECK_TOL
PARTS = two_level.PARTS

# Examples named when the analysis was set up, as two-level keys.
EXAMPLES = {
    "Sensitivity, Clef BCTS vs floor [+0.001, ...]": ["sensitivities", "idoft_three_way", "Clef", "bcts", "minus_floor"],
    "Jev vs floor [+0.007, ...]": ["sensitivities", "idoft_three_way", "Jev", "bcts", "minus_floor"],
    "Clef-flash -0.002": ["sensitivities", "without_idoft_overlap", "Clef-flash", "bcts", "minus_length"],
    "Usefulness +0.6": ["budget_seeds", "Length + surface features", "Kev-4B (binary head)", "raw", "top5_per_100"],
    "Context, Jev NIO -1.4e-4": ["context", "reproflake", "Jev", "bcts", "auprc_NIO", "context"],
}


# ---------------------------------------------------------------- Monte Carlo SE and the summaries

def mcse(values, p):
    """Monte Carlo SE of the p-quantile of `values` (NaNs dropped): half the distance between the order statistics
    one binomial SD of the rank either side of it."""
    v = np.sort(np.asarray(values, float))
    v = v[~np.isnan(v)]
    n = len(v)
    if n < 2:
        return float("nan")
    c, d = (n - 1) * p, np.sqrt(n * p * (1 - p))
    lo, hi = int(max(0, np.floor(c - d))), int(min(n - 1, np.ceil(c + d)))
    return float((v[hi] - v[lo]) / 2)


def with_se(s, values):
    s["se_lo"], s["se_hi"] = mcse(values, 0.025), mcse(values, 0.975)
    return s


def _bounds(s):
    return {"lo": s["lo"], "hi": s["hi"], "dropped": s["dropped"]}


def compact(row):
    """One replicate's intervals and verdicts."""
    out = {"old": _bounds(row["old"]), "new": _bounds(row["new"]),
           "old_verdict": row["old_verdict"], "new_verdict": row["new_verdict"]}
    if "per_unit" in row:
        out["per_unit"] = [_bounds(s) for s in row["per_unit"]]
        out["k_above"], out["k_below"] = row["k_above"], row["k_below"]
    return out


def replicate_slices(n_resamples):
    size = min(n_resamples, REPLICATE)
    if n_resamples % size:
        raise ValueError(f"{n_resamples} resamples are not whole replicates of {size}")
    return [slice(i, i + size) for i in range(0, n_resamples, size)]


def block_rows(cells, res, n_resamples):
    """Every verdict cell of one `resample_all` block: the two-level summary over all resamples, with Monte Carlo
    SEs, and the two-level summary of each replicate."""
    point, per_point, new, old, per = res
    keep = [j for j, c in enumerate(cells) if c.verdict]
    cv = [cells[j] for j in keep]
    part = lambda s: (point[keep], per_point[keep], new[s][:, keep], old[s][:, keep], per[s][:, keep])
    rows = two_level.summarize(cv, *part(slice(None)))
    reps = [two_level.summarize(cv, *part(s)) for s in replicate_slices(n_resamples)]
    for i, (j, row) in enumerate(zip(keep, rows)):
        with_se(row["old"], old[:, j])
        with_se(row["new"], new[:, j])
        for u, s in enumerate(row["per_unit"]):
            with_se(s, per[:, j, u])
        row["replicates"] = [compact(r[i]) for r in reps]
    return rows


def margin_rows(fb, rf, pair_seed, n_resamples):
    """The FlakeBench-minus-ReproFlake margin rows (`two_level.py::margin_differences`, a single interval each)."""
    rows = []
    for k, fc, rc, point, old_v, new_v in two_level.margin_series(*fb, *rf, pair_seed, n_resamples):
        def summary(s):
            o, n = two_level.interval(point, old_v[s]), two_level.interval(point, new_v[s])
            return {"old": o, "new": n, "old_verdict": two_level.three(o), "new_verdict": two_level.three(n)}
        full = summary(slice(None))
        with_se(full["old"], old_v)
        with_se(full["new"], new_v)
        rows.append({"key": ["margins", "both", *k, "fb_minus_rf_margin"], "point": point, **full,
                     "kind": fc.a.kind, "units": len(fc.a.units), "run_term": rc.a.run_term,
                     "no_run_term": fc.a.kind == "runs" and not fc.a.run_term, "rule": "single",
                     "replicates": [compact(summary(s)) for s in replicate_slices(n_resamples)]})
    return rows


# ---------------------------------------------------------------- run: the two-level parts

class Collector:
    """`resample_all`'s sink: every block's cells and resample values."""

    def __init__(self):
        self.blocks = []

    def __call__(self, cells, res):
        self.blocks.append((cells, res))


def run_part(part, workers, n_resamples):
    sink = Collector()
    two_level.RUNNERS[part](workers, n_resamples, out=None, sink=sink)
    rows = [r for cells, res in sink.blocks for r in block_rows(cells, res, n_resamples)]
    if part == "categories":
        fb, rf = sink.blocks
        rows += margin_rows(fb, rf, two_level._module("writeup_statistics").PAIR_SEED, n_resamples)
    return rows


def run(part, workers=two_level.WORKERS, n_resamples=RESAMPLES):
    out = OUT
    rows = run_part(part, workers, n_resamples)
    result = {"part": part, "resamples": n_resamples, "replicate": min(n_resamples, REPLICATE), "rows": rows}
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{part}.json").write_text(json.dumps(result, indent=1, default=float) + "\n", encoding="utf-8")
    return result


# ---------------------------------------------------------------- verdicts, borderline, stability

def _stub(row):
    return SimpleNamespace(a=SimpleNamespace(kind=row["kind"]))


def verdict(rule, row, old, new, per_unit):
    """`rule` ("old": published; "new": two-level) on the given intervals, as `two_level.py` decides it."""
    if row.get("rule") == "single":
        return two_level.three(old if rule == "old" else new)
    return two_level.old_verdict(_stub(row), per_unit) if rule == "old" else two_level.new_verdict(_stub(row), new, per_unit)


def _flip(x, sign):
    return -x if x else sign * 1e-12


def variants(s):
    """The interval with each bound within MC_Z Monte Carlo SEs of zero also put on the other side of zero."""
    near = lambda x, se: not np.isnan(se) and abs(x) < MC_Z * se
    los = [s["lo"]] + ([_flip(s["lo"], 1)] if near(s["lo"], s["se_lo"]) else [])
    his = [s["hi"]] + ([_flip(s["hi"], -1)] if near(s["hi"], s["se_hi"]) else [])
    return [{**s, "lo": a, "hi": b} for a in los for b in his]


def possible(rule, row):
    """Every verdict reachable by moving bounds within MC_Z Monte Carlo SEs of zero across it."""
    units = row.get("per_unit", [])
    out = set()
    for combo in itertools.product(variants(row["old"]), variants(row["new"]), *(variants(s) for s in units)):
        out.add(verdict(rule, row, combo[0], combo[1], list(combo[2:])))
    return out


def stability(row):
    """Per rule: the published verdict (replicate 0), the 10,000-resample one, the replicates' split and the reasons
    it is not stable (none: stable)."""
    out = {}
    for rule in ("old", "new"):
        reps = [r[f"{rule}_verdict"] for r in row["replicates"]]
        pub, full = reps[0], row[f"{rule}_verdict"]
        reasons = []
        if len(set(reps)) > 1:
            reasons.append("replicates differ")
        if full != pub:
            reasons.append("10,000 resamples differ from the published 1,000")
        poss = possible(rule, row)
        if poss != {full}:
            reasons.append("within 2 Monte Carlo SEs of zero")
        out[rule] = {"published": pub, "at_10000": full, "replicates": dict(Counter(reps)), "possible": sorted(poss),
                     "stable": not reasons, "reasons": reasons}
    return out


def tolerance(key):
    return NEAR_PER_100 if key[0] == "budget_seeds" and "per_100" in key[-1] else NEAR


def borderline(row):
    """A bound of the published (replicate 0) project-only, two-level or per-seed interval within the tolerance."""
    r0, tol = row["replicates"][0], tolerance(row["key"])
    ivs = [r0["old"], r0["new"]] + r0.get("per_unit", [])
    return any(abs(s["lo"]) <= tol or abs(s["hi"]) <= tol for s in ivs)


# ---------------------------------------------------------------- checks against the published files

def _same(mine, pub, label, bad):
    for k in ("lo", "hi"):
        if not two_level.close(mine[k], pub[k], CHECK_TOL):
            bad.append((label, k, mine[k], pub[k]))


def check_two_level(rows):
    """Replicate 0 against the published two-level rows: points, project-only, two-level and per-seed intervals,
    verdicts."""
    pub = {tuple(r["key"]): r for p in PARTS
           for r in json.loads((TWO_LEVEL_OUT / f"{p}.json").read_text(encoding="utf-8"))["rows"] if "new_verdict" in r}
    bad = []
    for row in rows:
        p, r0 = pub.get(tuple(row["key"])), row["replicates"][0]
        if p is None:
            bad.append((row["key"], "not in the two-level rows"))
            continue
        if not two_level.close(row["point"], p["point"]):
            bad.append((row["key"], "point"))
        _same(r0["old"], p["old"], row["key"], bad)
        _same(r0["new"], p["new"], row["key"], bad)
        for i, s in enumerate(r0.get("per_unit", [])):
            _same(s, p["per_unit"][i], (*row["key"], i), bad)
        if (r0["old_verdict"], r0["new_verdict"]) != (p["old_verdict"], p["new_verdict"]):
            bad.append((row["key"], "verdict"))
    missing = set(pub) - {tuple(r["key"]) for r in rows}
    if missing:
        bad.append(("two-level rows not resampled", sorted(missing)[:3]))
    two_level.enforce(bad, "replicate 0 against the two-level rows")


# ---------------------------------------------------------------- report

def label(key):
    return two_level.label(key)


def classify(rows):
    for row in rows:
        row["borderline"] = borderline(row)
        row["stability"] = stability(row)
        row["stable"] = all(s["stable"] for s in row["stability"].values())
        row["label"] = label(row["key"])
    return rows


def load(part, out):
    d = json.loads((out / f"{part}.json").read_text(encoding="utf-8"))
    return d, d["rows"]


def report():
    parts = {p: load(p, OUT) for p in PARTS if (OUT / f"{p}.json").exists()}
    if not parts:
        raise SystemExit("no borderline part has been run")
    full = all(d["replicate"] == REPLICATE for d, _ in parts.values())
    rows = [r for _, rs in parts.values() for r in rs]
    if full and len(parts) == len(PARTS):
        check_two_level(rows)
    pub = {tuple(r["key"]): r for p in PARTS if (TWO_LEVEL_OUT / f"{p}.json").exists()
           for r in json.loads((TWO_LEVEL_OUT / f"{p}.json").read_text(encoding="utf-8"))["rows"]}
    for r in rows:
        r["primary"] = pub.get(tuple(r["key"]), {}).get("primary")
    classify(rows)
    result = summarize_result(rows, {p: d["resamples"] for p, (d, _) in parts.items()}, checked=full)
    result["examples"] = {name: _short(next((r for r in rows if r["key"] == key), None)) for name, key in EXAMPLES.items()}
    (OUT / "borderline.json").write_text(json.dumps(result, indent=1, default=float) + "\n", encoding="utf-8")
    (OUT / "borderline.md").write_text(render(result), encoding="utf-8")
    print(render(result))
    return result


def _short(r):
    if r is None:
        return None
    return {k: r[k] for k in ("key", "label", "point", "old", "new", "per_unit", "borderline", "stable", "stability",
                              "kind", "units", "primary") if k in r}


def summarize_result(rows, resamples, checked):
    fams = {}
    for r in rows:
        f = fams.setdefault(r["key"][0], Counter())
        f["verdicts"] += 1
        f["borderline"] += r["borderline"]
        f["not_stable_old"] += not r["stability"]["old"]["stable"]
        f["not_stable_new"] += not r["stability"]["new"]["stable"]
        f["not_stable"] += not r["stable"]
        f["not_stable_not_borderline"] += not r["stable"] and not r["borderline"]
    unstable = [r for r in rows if not r["stable"]]
    se = [s[k] for r in rows if r["borderline"] for s in [r["old"], r["new"], *r.get("per_unit", [])]
          for k in ("se_lo", "se_hi") if not np.isnan(s[k])]
    return {"resamples": resamples, "replicate": REPLICATE, "checked_against_published": checked,
            "near": NEAR, "near_per_100": NEAR_PER_100, "mc_z": MC_Z,
            "summary": {f: dict(c) for f, c in fams.items()},
            "median_mcse_borderline": float(np.median(se)) if se else None,
            "not_stable": [_short(r) for r in unstable]}


def _iv(s, nd):
    se = lambda x: f"±{x:.{nd}f}" if not np.isnan(x) else ""
    return (f"{s['point']:+.{nd}f} [{s['lo']:+.{nd}f} {se(s['se_lo'])}, {s['hi']:+.{nd}f} {se(s['se_hi'])}]"
            + (f" †{s['dropped']}" if s.get("dropped") else ""))


def _split(st):
    return ", ".join(f"{v} {n}" for v, n in sorted(st["replicates"].items(), key=lambda x: -x[1]))


def _row_line(r):
    nd = 1 if tolerance(r["key"]) == NEAR_PER_100 else 3
    cells = []
    for rule in ("old", "new"):
        st = r["stability"][rule]
        mark = "" if st["stable"] else " ✗"
        cells.append(f"{st['published']} → {st['at_10000']}{mark}; {_split(st)}")
    k = ""
    if r.get("per_unit") and r["units"] > 1:
        k = " / ".join(f"[{s['lo']:+.{nd}f}, {s['hi']:+.{nd}f}]" for s in r["per_unit"])
    why = "; ".join(sorted({x for st in r["stability"].values() for x in st["reasons"]}))
    note = []
    if r.get("primary") is False:
        note.append("secondary column")
    if r.get("borderline") is False:
        note.append("not borderline")
    return (f"| {r['label']} | {_iv(r['old'], nd)} | {_iv(r['new'], nd)} | {k or '—'} | {cells[0]} | {cells[1]} | "
            f"{why}{' (' + '; '.join(note) + ')' if note else ''} |")


RULE_NAME = {"old": "published rule", "new": "two-level rule"}
HEAD = ["| Cell | Project-only, 10,000 (± MC SE) | Two-level, 10,000 (± MC SE) | Per seed, 10,000 | "
        "Published rule: 1,000 → 10,000; replicates | Two-level rule: 1,000 → 10,000; replicates | Why not stable |",
        "|---|---|---|---|---|---|---|"]


def render(res):
    title = "Borderline intervals at 10,000 resamples"
    cmd = "`python scripts/borderline.py run {categories,budget_seeds,context,category_transfer}`"
    L = [f"# {title}", "",
         f"{cmd}, then `python scripts/borderline.py report`. The two-level resampling (`two_level.py`: projects, the "
         "fine-tuned seeds, Jev's two runs where the repeat run covered the arm, every BCTS and Platt fit refitted) at "
         "10,000 resamples, read as ten replicates of 1,000. Replicate 0 is the two-level run's own draws" +
         (", and it reproduces every published interval, k/3 and verdict exactly." if res["checked_against_published"]
          else " (smoke run: not checked against the published files).") +
         " **Published rule**: the project-only interval, and for fine-tuned models all three seeds' own intervals "
         "(3/3). **Two-level rule**: the two-level interval, and for fine-tuned models 3/3 as well (project decision, "
         "2026-11-03). "
         f"**Borderline**: a bound of the published project-only, two-level or per-seed interval within {NEAR} of zero "
         f"({NEAR_PER_100} on the budget differences' per-100 statistics). Monte Carlo (MC) SE of a bound: from the order statistics of "
         f"its 10,000 values. **Not stable** (✗): the ten replicates do not agree, or 10,000 resamples change the "
         f"published verdict, or moving a bound within {MC_Z} MC SEs of zero across it could change the verdict.", ""]
    L += ["## Summary", "", "| Table | Verdicts | Borderline | Not stable, published rule | Not stable, two-level rule | "
          "Not stable, either | Of which not borderline |", "|---|---|---|---|---|---|---|"]
    for f, c in res["summary"].items():
        L.append(f"| {two_level.TABLE_NAME[f]} | {c['verdicts']} | {c['borderline']} | {c['not_stable_old']} | {c['not_stable_new']} | "
                 f"{c['not_stable']} | {c['not_stable_not_borderline']} |")
    if res["median_mcse_borderline"] is not None:
        L += ["", f"Median MC SE of a borderline cell's bounds at 10,000 resamples: {res['median_mcse_borderline']:.4f} "
                  "(per-100 rows included on their own scale)."]
    L += ["", "## Examples", "", *HEAD]
    L += [_row_line(r) for r in res["examples"].values() if r is not None]
    moved = [(r, rule, st) for r in res["not_stable"] for rule, st in r["stability"].items()
             if st["published"] != st["at_10000"]]
    L += ["", "## Verdicts that 10,000 resamples change", ""]
    L += ["None."] if not moved else [f"- {r['label']}: {RULE_NAME[rule]}, {st['published']} → {st['at_10000']} "
                                      f"({_split(st)})" + (" (secondary column)" if r.get("primary") is False else "")
                                      for r, rule, st in moved]
    L += ["", "## Cells whose verdict is not stable", ""]
    L += ["None."] if not res["not_stable"] else HEAD + [_row_line(r) for r in res["not_stable"]]
    L += ["", "Intervals are 95% percentile intervals over 10,000 resamples; ±: the MC SE of that bound. "
              "†n: resamples dropped as undefined. Replicates: how many of the ten 1,000-resample replicates give each "
              "verdict. Points are the published ones.", ""]
    return "\n".join(L)


# ---------------------------------------------------------------- main

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=("run", "report"))
    ap.add_argument("part", nargs="?", choices=PARTS)
    ap.add_argument("--workers", type=int, default=two_level.WORKERS)
    ap.add_argument("--resamples", type=int, default=RESAMPLES, help="fewer for a smoke run (skips the checks)")
    a = ap.parse_args(argv)
    if a.action == "report":
        return report()
    if a.part is None:
        ap.error("run needs a part")
    return run(a.part, a.workers, a.resamples)


if __name__ == "__main__":
    main()
