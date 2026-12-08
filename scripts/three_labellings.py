"""Follow-up L9 (the project decisions of 2026-11-24, a project decision of 2026-11-24): FlakeBench's headline cells
under three labellings, evaluation only (no model is retrained or recalibrated):
  published           FlakeBench's labels (primary);
  flaky_wins          each both-label pair merged into one flaky test (its non-flaky twin dropped: the two share their
                      model input), and the 126 tests IDoFT labels flaky and the 15's tests relabelled flaky
                      (8,163 tests, 359 flaky; `results/label_conflicts/conflict_counts.json` L2);
  conflicts_left_out  L8's arm: the 47 pairs, the 126 and the 15's tests left out (8,033 tests).
A claim counts only if it holds under all three (a project decision).

Cells, under the decision rule (`scripts/decision_rule.py`; the arms share their project draws):
  detection    every F6 detection model minus each length baseline, A8's four statistics (the baselines table);
  3b           each decision model minus CodeBERT CE and minus FlakyLens focal, and FlakyLens focal minus CodeBERT CE,
               fold-averaged AUPRC (`scripts/rq1_specialized_pairs.py`'s cells);
  Brier skill  each T9 model's Platt Brier skill on its published calibrated P(flaky), against each test fold's own
               flaky share among the arm's tests (A17's rule, as `final_brier_rule.py` scores A25's arms): points, seed
               mean, as A25's arms are reported.
Categorization: under flaky_wins no category label changes (the relabelled tests carry none, and the dropped twins are
non-flaky), which the script checks; conflicts_left_out removes flaky tests from categorization too, which L8's arm
does not score, so categorization cells are not part of this run.

Checks: the published detection rows equal L8's all-tests rows, the conflicts_left_out ones L8's without-arm rows, and
the published 3b rows the RQ1 pairs' rows (point, interval, verdict); the published Brier skill equals
`final_brier_rule.py`'s A25 "all" values.

    python scripts/three_labellings.py      # -> results/label_conflicts/l9.{json,md}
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
LABELLINGS = ("published", "flaky_wins", "conflicts_left_out")
L8_JSON, RQ1_JSON = OUT / "conflicts_left_out.json", ROOT / "results" / "pairs" / "rq1.json"
BRIER_JSON = ROOT / "results" / "final" / "brier_rule.json"
TOL = 1e-9
BARRED = ("issue", "T4", "A22",
          "review", "Review", "P6", "lesson", "Lesson", "pass_", "codebert_focal")


def labellings(ids, y, sets, pairs, rf15):
    """{labelling: (labels, 0/1 mask)} on the panel `ids`."""
    pos = {t: i for i, t in enumerate(ids)}
    yy = np.asarray(y, float)
    fw_y, fw_m = yy.copy(), np.ones(len(ids))
    for g in pairs:
        for t in g:
            if yy[pos[t]] == 0:
                fw_m[pos[t]] = 0.0                            # the non-flaky twin is merged into the flaky one
    for t in sets["idoft_flaky"] | rf15:
        fw_y[pos[t]] = 1.0
    out_m = np.array([0.0 if t in sets["both_label"] | sets["idoft_flaky"] | rf15 else 1.0 for t in ids])
    return {"published": (yy, np.ones(len(ids))), "flaky_wins": (fw_y, fw_m), "conflicts_left_out": (yy, out_m)}


def cells(M, ids, y_by, fold):
    F6, A13, A8, R1 = M["usefulness"], FR.A13, M["budget_seeds"], M["rq1_specialized_pairs"]
    models, bases = FR.detection_models(F6, M["hosted_zeroshot_score"], ids, F6.DETECTION["flakebench"], "flakebench")
    out = []
    for lab, (yy, mask) in y_by.items():
        cache = {}
        stat = {s: FR.detection_stat(F6, M["names_in_input"], M["sixway_head"], yy, fold, models, s, mask, cache)
                for s in A8.STATS}
        for name, mod in models.items():
            if name in bases:
                continue
            out += [A13.Cell(("L9", lab, "detection", base, name, s), stat[s], mod, b=models[base])
                    for base in bases for s in A8.STATS]
        ce, fl = R1.CE["flakebench"], R1.FL_NAME
        out += [A13.Cell(("L9", lab, "3b", m, ref, "auprc_fold"), stat["auprc_fold"], models[m], b=models[ref])
                for m in R1.DECISION["flakebench"] for ref in (ce, fl)]
        out.append(A13.Cell(("L9", lab, "3", fl, ce, "auprc_fold"), stat["auprc_fold"], models[fl], b=models[ce]))
    return out


def brier(M, ids, y_by, fold):
    """{model: {labelling: rule Brier skill}} from T9's published calibrated P(flaky), seed mean."""
    W, A25, T9 = M["final_brier_rule"], M["label_noise"], M["decisions"]
    from src.pipeline import LOADERS
    by_id = {r["test_id"]: r for r in LOADERS["flakebench"]()}
    runs, _ = T9.run_sources(by_id)
    pos = {t: i for i, t in enumerate(ids)}
    fold = np.asarray(fold)
    out = {}
    for key, per in {**runs, **T9.hosted_sources(by_id)}.items():
        for lab, (yy, mask) in y_by.items():
            vals = []
            for _, (tids, probs, primary) in per.items():
                ix = np.array([pos[t] for t in tids])
                m = mask[ix] > 0
                vals.append(W.skill_rule(np.asarray(probs[primary], float)[m], yy[ix][m], fold[ix][m]))
            out.setdefault(A25.T9_NAMES[key], {})[lab] = float(np.mean(vals))
    return out


def category_changes(ids, y, y_by, by_id):
    """Flaky tests with a category whose label or presence changes under flaky_wins (must be none)."""
    yy, mask = y_by["flaky_wins"]
    return sum(1 for i, t in enumerate(ids) if y[i] == 1 and (mask[i] == 0 or yy[i] != 1)) + \
        sum(1 for i, t in enumerate(ids) if y[i] == 0 and yy[i] == 1 and by_id[t]["category"] != "non-flaky")


def per_cell(rows):
    """{(family, a, b, stat): {labelling: final verdict and stability}} and the changes across labellings."""
    by = {}
    for r in rows:
        _, lab, fam, *rest = r["key"]
        by.setdefault((fam, *rest), {})[lab] = {"verdict": r["final"]["verdict"], "stable": r["final"]["stable"],
                                                 "point": r["point"], "lo": r["new"]["lo"], "hi": r["new"]["hi"]}
    out = []
    for k, labs in sorted(by.items()):
        v = {lab: labs[lab]["verdict"] for lab in LABELLINGS}
        changed = [lab for lab in LABELLINGS[1:] if v[lab] != v["published"]]
        out.append({"family": k[0], "key": list(k[1:]), "labellings": labs, "differs": bool(changed),
                    "changed_by": changed})
    return out


def checks(rows, l8, rq1, brier_out, brier_saved):
    bad = []
    l8rows = {tuple(r["key"]): r for r in l8["rows"]}
    rq1rows = {tuple(r["key"]): r for r in rq1["rows"] if r["key"][1] == "flakebench"}
    for r in rows:
        _, lab, fam, *rest = r["key"]
        ref = None
        if fam == "detection" and lab == "published":
            ref = l8rows.get(("budget_seeds", rest[0], rest[1], "raw", rest[2]))
        elif fam == "detection" and lab == "conflicts_left_out":
            ref = l8rows.get(("L8", "flakebench", "without", rest[0], rest[1], "raw", rest[2]))
        elif fam in ("3b", "3") and lab == "published":
            ref = rq1rows.get(("RQ1", "flakebench", fam, *rest))
        if ref is None:
            # a saved reference exists for detection under published and conflicts_left_out (L8) and for 3b and 3
            # under published (the RQ1 pairs); flaky_wins, and 3b without the conflicts, are new here
            if lab == "published" or (fam == "detection" and lab == "conflicts_left_out"):
                bad.append(f"no reference for {r['key']}")
            continue
        if abs(r["point"] - ref["point"]) > TOL or any(abs(r["new"][k] - ref["new"][k]) > TOL for k in ("lo", "hi")) \
                or r["final"]["verdict"] != ref["final"]["verdict"]:
            bad.append(f"{r['key']} differs from its saved row")
    for name, labs in brier_out.items():
        saved = brier_saved["a25"].get(f"{name} | all")
        if saved is not None and abs(labs["published"] - saved["rule"]) > TOL:
            bad.append(f"Brier {name}: {labs['published']} vs {saved['rule']}")
    return bad


def render(r):
    n = {k: sum(c["differs"] for c in r["cells"] if c["family"] == k) for k in ("detection", "3b", "3")}
    t = {k: sum(c["family"] == k for c in r["cells"]) for k in ("detection", "3b", "3")}
    L = ["# L9: FlakeBench's headline cells under three labellings", "",
         "Generated by `python scripts/three_labellings.py` (the project decisions of 2026-11-24; a project "
         "decision). Labellings: **published** (FlakeBench's labels), **flaky wins** (each both-label pair merged as "
         "flaky; the 126 tests IDoFT labels flaky relabelled flaky; "
         f"{r['sizes']['flaky_wins']['tests']:,} tests, {r['sizes']['flaky_wins']['flaky']} flaky) and **conflicts "
         f"left out** ({r['sizes']['conflicts_left_out']['tests']:,} tests). Evaluation only: no model is retrained "
         "or recalibrated. Decision rule (two-level, 10,000 resamples, 3/3; † not stable). A claim counts only if its "
         "verdict is the same under all three.", "",
         f"- Detection against the length baselines: {n['detection']} of {t['detection']} cells change verdict.",
         f"- Decision models against the specialized classifiers (AUPRC): {n['3b']} of {t['3b']} change; "
         f"FlakyLens focal against CodeBERT CE: {'changes' if n['3'] else 'unchanged'}.",
         f"- Categorization: no category label changes under flaky wins (checked: {r['category_changes']}); "
         "leaving the conflicts out also removes flaky tests from categorization, which this run does not score.", "",
         "## Cells whose verdict changes", "",
         "| Family | Cell | Published | Flaky wins | Conflicts left out |", "|---|---|---|---|---|"]
    mark = lambda d: f"{d['verdict']}{'' if d['stable'] else ' †'}"
    for c in r["cells"]:
        if c["differs"]:
            labs = c["labellings"]
            L.append(f"| {c['family']} | {' / '.join(c['key'])} | " + " | ".join(mark(labs[x]) for x in LABELLINGS) + " |")
    L += ["", "## Platt Brier skill (each test fold's own share), seed mean", "",
          "| Model | Published | Flaky wins | Conflicts left out |", "|---|---|---|---|"]
    for name, labs in r["brier"].items():
        L.append(f"| {name} | " + " | ".join(f"{labs[x]:+.3f}" for x in LABELLINGS) + " |")
    L += ["", "Every cell with its three intervals is in `three_labellings.json`.", ""]
    return "\n".join(L)


def main(argv=None, out=OUT):
    ap = argparse.ArgumentParser()
    ap.add_argument("--resamples", type=int, default=FR.RESAMPLES)
    ap.add_argument("--workers", type=int, default=FR.WORKERS)
    args = ap.parse_args(argv)
    M = {n: FR._module(n) for n in ("usefulness", "names_in_input", "sixway_head", "budget_seeds", "hosted_zeroshot_score",
                                    "label_noise", "conflict_counts", "rq1_specialized_pairs", "final_brier_rule",
                                    "decisions")}
    from src.data.datasets import load_flakebench, load_reproflake
    from src.data.inputs import model_input
    F6 = M["usefulness"]
    ids, y, groups, fold = F6.detection_panel("flakebench")
    fb, rf = load_flakebench(), load_reproflake()
    texts = {r["test_id"]: str(model_input(r)) for r in fb + rf}
    scored = set(ids)
    sets = M["label_noise"].noise_sets()
    pairs = M["conflict_counts"].both_label_pairs([r for r in fb if r["test_id"] in scored], texts)
    _, rf15 = M["conflict_counts"].rf_nonflaky_fb(rf, fb, texts)
    y_by = labellings(ids, y, sets, pairs, rf15 & scored)
    sizes = {lab: {"tests": int(m.sum()), "flaky": int((yy * m).sum())} for lab, (yy, m) in y_by.items()}
    l2 = json.loads((OUT / "conflict_counts.json").read_text(encoding="utf-8"))["l2"]["flakebench"]
    bad = []
    if sizes["flaky_wins"] != {"tests": l2["flaky_wins"]["tests"], "flaky": l2["flaky_wins"]["flaky"]}:
        bad.append(f"flaky_wins sizes {sizes['flaky_wins']} vs L2")
    if sizes["conflicts_left_out"]["tests"] != l2["drop_conflicts"]["tests"]:
        bad.append(f"conflicts_left_out sizes {sizes['conflicts_left_out']} vs L2")
    by_id = {r["test_id"]: r for r in fb}
    cat = category_changes(ids, y, y_by, by_id)
    if cat:
        bad.append(f"{cat} category labels change under flaky_wins")
    print("L9", flush=True)
    rows = FR.final_rows(cells(M, ids, y_by, fold), groups, len(ids), args.workers, args.resamples)
    b = brier(M, ids, y_by, fold)
    if args.resamples == FR.RESAMPLES:
        bad += checks(rows, json.loads(L8_JSON.read_text(encoding="utf-8")),
                      json.loads(RQ1_JSON.read_text(encoding="utf-8")), b,
                      json.loads(BRIER_JSON.read_text(encoding="utf-8")))
    if bad:
        raise SystemExit(f"L9: checks failed: {bad[:8]}")
    result = {"resamples": args.resamples, "sizes": sizes, "category_changes": cat, "cells": per_cell(rows),
              "brier": b}
    md, js = render(result), json.dumps(result, indent=1, default=float) + "\n"
    barred_found = [w for w in BARRED if w in md + js]
    if barred_found:
        raise SystemExit(f"L9: barred words in the shared output: {barred_found}")
    out.mkdir(parents=True, exist_ok=True)
    (out / "three_labellings.json").write_text(js, encoding="utf-8")
    (out / "three_labellings.md").write_text(md, encoding="utf-8")
    return result


if __name__ == "__main__":
    main()
