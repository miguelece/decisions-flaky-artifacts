"""Follow-up L6 and L8 under the decision rule (the project decisions of 2026-11-24, approved "Run the checks";
`scripts/decision_rule.py` gives the rule: A13's two-level interval at A15's 10,000 resamples, 3/3, A15's stability).

L6  Balanced training (E5: `kev4b_balanced`, `codebert_ce_balanced`) against natural training (`kev4b`, `codebert_ce`),
    each binary head, on FlakeBench's test folds (the natural share): fold-averaged AUPRC, balanced minus natural,
    paired seed by seed (42-44). The natural points must equal the detection table's.
L8  An arm without the conflicting tests, beside A25's arms: on FlakeBench, every F6 detection model minus each
    length baseline (A8's four statistics: flaky per 100 at 1/5/10% and fold-averaged AUPRC) on all scored tests and
    without the 177 conflicting ones (the 47 both-label pairs, the 126 IDoFT-flaky tests and the 15's 13 tests;
    `results/label_conflicts/conflict_counts.json`); on IDoFT the same without its 44 both-label pairs (88 tests). Same project draws in
    both arms (the left-out tests weigh 0), so the arms are paired. A cell is flagged where the arm's verdict differs
    from all tests'. FlakeBench's all-tests rows must reproduce A15's saved rows (A8's cells), point and interval.
    IDoFT's hosted models have one run here, so their rows carry no run-to-run term (flagged `no_run_term`).

    python scripts/decision_rule_checks.py [--resamples N]   # -> results/label_conflicts/balanced_training.json, conflicts_left_out.json, decision_rule_checks.md
"""
import argparse
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def _load(name):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


FR = _load("decision_rule")

OUT = ROOT / "results" / "label_conflicts"
A15_A8 = ROOT / "results" / "borderline" / "budget_seeds.json"
TABLES = ROOT / "results" / "final" / "tables" / "tables.json"
L14 = ROOT / "results" / "label_conflicts" / "conflict_counts.json"
L6_RUNS = {"Kev-4B (binary head)": ("kev4b", "kev4b_balanced"), "CodeBERT CE": ("codebert_ce", "codebert_ce_balanced")}
TOL = 1e-9
BARRED = ("issue", "T4", "A22",
          "review", "Review", "P6", "lesson", "Lesson", "pass_")


def modules():
    m = {n: FR._module(n) for n in ("usefulness", "names_in_input", "sixway_head", "budget_seeds",
                                    "hosted_zeroshot_score", "label_noise", "f1_issues", "conflict_counts")}
    return m


# ---------------------------------------------------------------- L6

def l6_cells(M, ids, y, fold):
    F6, A13 = M["usefulness"], FR.A13
    specs = []
    for name, (nat, bal) in L6_RUNS.items():
        specs += [("x", f"{name} natural", ("run", nat, "binary", F6.SEEDS)),
                  ("x", f"{name} balanced", ("run", bal, "binary", F6.SEEDS))]
    models, _ = FR.detection_models(F6, M["hosted_zeroshot_score"], ids, specs, "flakebench")
    stat = FR.detection_stat(F6, M["names_in_input"], M["sixway_head"], y, fold, models, "auprc_fold")
    zero = lambda idx, w: 0.0
    cells = []
    for name in L6_RUNS:
        nat, bal = models[f"{name} natural"], models[f"{name} balanced"]
        cells.append(A13.Cell(("L6", name, "balanced_minus_natural", "auprc_fold"), stat, bal, b=nat))
        cells += [A13.Cell(("L6", name, arm, "auprc_fold"), stat, models[f"{name} {arm}"], ref=zero, verdict=False)
                  for arm in ("natural", "balanced")]
    return cells


def check_l6(points, tables):
    """The natural arms' fold-averaged AUPRC must print as the detection table's first FlakeBench row value."""
    rows = tables["rows"]["usefulness-detection"]
    bad = []
    for name in L6_RUNS:
        printed = next(r[1] for r in rows if r[0] == name).split(" ")[0]
        if f"{points[name]:.3f}" != printed:
            bad.append(f"L6 {name}: {points[name]:.3f} vs the table's {printed}")
    return bad


# ---------------------------------------------------------------- L8

def conflicting_flakebench(M):
    """The 177: both-label pairs, the 126 and the 15's FlakeBench tests (L1's sets, rebuilt)."""
    A25, L14m = M["label_noise"], M["conflict_counts"]
    from src.data.datasets import load_flakebench, load_reproflake
    from src.data.inputs import model_input
    sets = A25.noise_sets()
    fb, rf = load_flakebench(), load_reproflake()
    texts = {r["test_id"]: str(model_input(r)) for r in fb + rf}
    _, rf15_fb = L14m.rf_nonflaky_fb(rf, fb, texts)
    return sets["both_label"] | sets["idoft_flaky"] | rf15_fb


def idoft_pair_tests(M):
    from src.data.datasets import load_idoft
    from src.data.inputs import model_input
    idoft = load_idoft()
    texts = {r["test_id"]: str(model_input(r)) for r in idoft}
    return {t for g in M["conflict_counts"].both_label_pairs(idoft, texts) for t in g}


def l8_cells(M, dataset, ids, y, fold, left_out):
    F6, A13, A8 = M["usefulness"], FR.A13, M["budget_seeds"]
    models, bases = FR.detection_models(F6, M["hosted_zeroshot_score"], ids, F6.DETECTION[dataset], dataset)
    mask = np.array([t not in left_out for t in ids], float)
    cells = []
    for arm, m in (("all", None), ("without", mask)):
        cache = {}
        stats = {s: FR.detection_stat(F6, M["names_in_input"], M["sixway_head"], y, fold, models, s, m, cache)
                 for s in A8.STATS}
        for name, mod in models.items():
            if name in bases:
                continue
            for base in bases:
                for s in A8.STATS:
                    key = ("budget_seeds", base, name, "raw", s) if (dataset, arm) == ("flakebench", "all") else \
                        ("L8", dataset, arm, base, name, "raw", s)
                    cells.append(A13.Cell(key, stats[s], mod, b=models[base]))
    return cells, int(len(ids) - mask.sum())


def check_against_a15(rows, a15):
    """FlakeBench's all-tests rows against A15's saved A8 rows: same point, interval and verdict at 10,000. Rows A15
    does not hold (a model added after it ran) are counted, not failed."""
    pub = {tuple(r["key"]): r for r in a15["rows"]}
    bad, missing = [], 0
    for r in rows:
        if r["key"][0] != "budget_seeds":
            continue
        p = pub.get(tuple(r["key"]))
        if p is None:
            missing += 1
            continue
        if abs(r["point"] - p["point"]) > TOL or any(abs(r["new"][k] - p["new"][k]) > TOL for k in ("lo", "hi")) \
                or r["new_verdict"] != p["new_verdict"]:
            bad.append(f"{r['key']}: {r['point']:.4f} {r['new']} vs A15 {p['point']:.4f} {p['new']}")
    return bad, missing


def l8_changes(rows):
    """Per dataset: the cells whose final verdict (or its stability) differs between the arms."""
    by = {}
    for r in rows:
        k = r["key"]
        ds, arm, rest = ("flakebench", "all", k[1:]) if k[0] == "budget_seeds" else (k[1], k[2], k[3:])
        by.setdefault((ds, tuple(rest)), {})[arm] = r["final"]
    out = []
    for (ds, rest), arms in sorted(by.items()):
        a, w = arms["all"], arms["without"]
        if a["verdict"] != w["verdict"]:
            out.append({"dataset": ds, "baseline": rest[0], "model": rest[1], "stat": rest[3],
                        "all": a["verdict"], "without": w["verdict"], "all_stable": a["stable"],
                        "without_stable": w["stable"]})
    return out


# ---------------------------------------------------------------- report

def iv(r):
    n = r["new"]
    return f"{r['point']:+.3f} [{n['lo']:+.3f}, {n['hi']:+.3f}]"


def render(l6, l8):
    L = ["# L6 and L8 under the decision rule", "",
         "Generated by `python scripts/decision_rule_checks.py` (the project decisions of 2026-11-24; approved on "
         f"2026-11-24). Two-level 95% intervals (projects and seeds) at {l6['resamples']:,} resamples; a verdict "
         "(ahead / behind / level) needs the interval to exclude zero and, for fine-tuned models, all three seeds to "
         "agree; † = not stable at 10,000 resamples.", "",
         "## L6. Balanced against natural training (FlakeBench fold-averaged AUPRC, natural share)", "",
         "| Model | Natural | Balanced | Balanced − natural [95%] | k/3 | Verdict |", "|---|---|---|---|---|---|"]
    for name in L6_RUNS:
        d = l6["rows"][name]
        L.append(f"| {name} | {d['natural']:.3f} | {d['balanced']:.3f} | {iv(d['difference'])} | "
                 f"{d['difference']['k_above']}/3 above, {d['difference']['k_below']}/3 below | "
                 f"{d['difference']['final']['verdict']}{'' if d['difference']['final']['stable'] else ' †'} |")
    L += ["", "## L8. Without the conflicting tests", "",
          f"FlakeBench leaves out {l8['left_out']['flakebench']} tests (the 47 both-label pairs, the 126 tests IDoFT "
          f"labels flaky and the tests behind the 15); IDoFT leaves out {l8['left_out']['idoft']} (its 44 both-label "
          "pairs). Each model minus each length baseline; the arms share their project draws.", "",
          f"Verdicts that change between the arms: {len(l8['changes'])} of {l8['cells_per_arm']} per arm.", ""]
    if l8["changes"]:
        L += ["| Dataset | Model | Baseline | Statistic | All tests | Without |", "|---|---|---|---|---|---|"]
        for c in l8["changes"]:
            L.append(f"| {c['dataset']} | {c['model']} | {c['baseline']} | {c['stat']} | "
                     f"{c['all']}{'' if c['all_stable'] else ' †'} | {c['without']}{'' if c['without_stable'] else ' †'} |")
    L += ["", "Every row with its interval is in `conflicts_left_out.json`. IDoFT's hosted models have one run here (no run-to-run "
          "term).", ""]
    return "\n".join(L)


def slim(row):
    keep = ("key", "point", "new", "old", "k_above", "k_below", "kind", "no_run_term", "final")
    return {k: row[k] for k in keep if k in row}


def main(argv=None, out=OUT):
    ap = argparse.ArgumentParser()
    ap.add_argument("--resamples", type=int, default=FR.RESAMPLES)
    ap.add_argument("--workers", type=int, default=FR.WORKERS)
    args = ap.parse_args(argv)
    M = modules()
    F6 = M["usefulness"]
    bad = []

    ids, y, groups, fold = F6.detection_panel("flakebench")
    cells = l6_cells(M, ids, y, fold)
    print("L6", flush=True)
    # FR.final_rows keeps only verdict cells; L6 also needs the two arms' own points, so the block is run here
    A13 = FR.A13
    idx, ws = A13.project_draws(groups)
    sink = FR.A15.Collector()
    A13.resample_all(cells, lambda r: (idx[r], {"main": ws[r]}), len(ids), args.workers, args.resamples, sink)
    point6 = {c.key: float(p) for c, p in zip(cells, sink.blocks[0][1][0])}
    rows6 = FR.A15.block_rows(*sink.blocks[0], args.resamples)
    for row in rows6:
        st = FR.A15.stability(row)["new"]
        row["final"] = {"verdict": row["new_verdict"], "stable": st["stable"], "reasons": st["reasons"]}
    natural = {name: point6[("L6", name, "natural", "auprc_fold")] for name in L6_RUNS}
    bad += check_l6(natural, json.loads(TABLES.read_text(encoding="utf-8")))
    l6 = {"resamples": args.resamples, "rows": {
        name: {"natural": natural[name], "balanced": point6[("L6", name, "balanced", "auprc_fold")],
               "difference": slim(next(r for r in rows6 if r["key"][1] == name))} for name in L6_RUNS}}

    left = {"flakebench": conflicting_flakebench(M), "idoft": idoft_pair_tests(M)}
    rows8, left_out, n_cells = [], {}, {}
    for ds in ("flakebench", "idoft"):
        ids, y, groups, fold = F6.detection_panel(ds)
        cells, left_out[ds] = l8_cells(M, ds, ids, y, fold, left[ds])
        n_cells[ds] = len(cells) // 2
        print(f"L8 {ds}", flush=True)
        rows8 += FR.final_rows(cells, groups, len(ids), args.workers, args.resamples)
    if args.resamples == FR.RESAMPLES:
        b, missing = check_against_a15(rows8, json.loads(A15_A8.read_text(encoding="utf-8")))
        bad += b
    else:
        missing = None
    expect = json.loads(L14.read_text(encoding="utf-8"))["l2"]
    if left_out["flakebench"] != expect["flakebench"]["drop_conflicts"]["removed"]:
        bad.append(f"L8 FlakeBench left out {left_out['flakebench']}, L2 says "
                   f"{expect['flakebench']['drop_conflicts']['removed']}")
    if left_out["idoft"] != expect["idoft"]["pair_tests_scored"]:
        bad.append(f"L8 IDoFT left out {left_out['idoft']}, L2 says {expect['idoft']['pair_tests_scored']}")
    if bad:
        raise SystemExit(f"L6/L8: checks failed: {bad[:10]}")
    l8 = {"resamples": args.resamples, "left_out": left_out, "cells_per_arm": sum(n_cells.values()),
          "a15_rows_not_found": missing, "changes": l8_changes(rows8), "rows": [slim(r) for r in rows8]}
    md = render(l6, l8)
    js6, js8 = (json.dumps(x, indent=1, default=float) + "\n" for x in (l6, l8))
    barred_found = [w for w in BARRED if w in md + js6 + js8]
    if barred_found:
        raise SystemExit(f"L6/L8: barred words in the shared output: {barred_found}")
    out.mkdir(parents=True, exist_ok=True)
    (out / "balanced_training.json").write_text(js6, encoding="utf-8")
    (out / "conflicts_left_out.json").write_text(js8, encoding="utf-8")
    (out / "decision_rule_checks.md").write_text(md, encoding="utf-8")
    return l6, l8


if __name__ == "__main__":
    main()
