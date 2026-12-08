"""The FL release's detection comparisons for RQ1 (the project decisions of 2026-11-24): does each decision
model beat the specialized classifiers, CodeBERT CE and FlakyLens's recipe (FlakyLens focal), at detection?

Fold-averaged AUPRC of the raw P(flaky), paired differences under the decision rule (`scripts/decision_rule.py`: A13's
two-level interval at A15's 10,000 resamples, 3/3 for fine-tuned models, A15's stability):
  item 3   FlakyLens focal minus CodeBERT CE on FlakeBench (one comparison);
  item 3b  each decision model (Kev-4B's two heads, both Laya variants, Clef, Clef-flash, Jev) minus CodeBERT CE and
           minus FlakyLens focal, on FlakeBench and on IDoFT (where CodeBERT CE has seed 42 only and Kev-4B one head).
           Holm within each dataset's table, on A3's two-sided bootstrap p of the same two-level draws.
Every cell also gets A23's equivalence test on the same draws: its 90% interval against +-SESOI (A14, signed off
2026-11-02: detection AUPRC FlakeBench 0.03, IDoFT 0.02).
A verdict is "ahead" / "behind" under the decision rule; "after Holm" adds an adjusted p below 0.05. IDoFT's hosted
models have one run here, so their rows carry no run-to-run term.

Check: FlakyLens focal minus CodeBERT CE on FlakeBench must reproduce the held FL report's point and its project-only
1,000-resample interval (an unpublished file), or the script stops. That file is internal; only the check's
outcome is written here, never a value read from it.

    python scripts/rq1_specialized_pairs.py      # -> results/pairs/rq1.{json,md}
"""
import argparse
import importlib.util
import json
import sys
from pathlib import Path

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
OUT = ROOT / "results" / "pairs"
FL_JSON = ROOT / "results" / "internal" / "FL" / "fl.json"
FL_NAME, CE = "FlakyLens focal", {"flakebench": "CodeBERT CE", "idoft": "CodeBERT CE (seed 42)"}
DECISION = {"flakebench": ("Kev-4B (binary head)", "Kev-4B (six-way head)", "RLCD Laya-512", "CE-only Laya-512",
                           "Clef (six-way P(flaky))", "Clef-flash (six-way P(flaky))", "Jev (six-way P(flaky))"),
            "idoft": ("Kev-4B", "RLCD Laya-512", "CE-only Laya-512", "Clef", "Clef-flash", "Jev")}
SESOI = {"flakebench": 0.03, "idoft": 0.02}
ALPHA = 0.05
TOL = 1e-9
BARRED = ("issue", "T4", "A22",
          "review", "Review", "P6", "lesson", "Lesson", "pass_", "codebert_focal")


def cells_for(dataset, M):
    F6, A13 = M["usefulness"], FR.A13
    ids, y, groups, fold = F6.detection_panel(dataset)
    specs = [s for s in F6.DETECTION[dataset] if s[1] in DECISION[dataset] + (CE[dataset], FL_NAME)]
    models, _ = FR.detection_models(F6, M["hosted_zeroshot_score"], ids, specs, dataset)
    stat = FR.detection_stat(F6, M["names_in_input"], M["sixway_head"], y, fold, models, "auprc_fold")
    cells = [A13.Cell(("RQ1", dataset, "3b", m, ref, "auprc_fold"), stat, models[m], b=models[ref])
             for m in DECISION[dataset] for ref in (CE[dataset], FL_NAME)]
    if dataset == "flakebench":
        cells.append(A13.Cell(("RQ1", dataset, "3", FL_NAME, CE[dataset], "auprc_fold"), stat, models[FL_NAME],
                              b=models[CE[dataset]]))
    return cells, groups, len(ids)


def decide(rows, dataset):
    """Holm over the 3b table; A23's equivalence per cell; the combined reading."""
    table = [r for r in rows if r["key"][2] == "3b"]
    for r, q in zip(table, FR.holm([r["p"] for r in table])):
        r["p_holm"] = q
    for r in rows:
        if r["key"][2] == "3":
            r["p_holm"] = r["p"]                         # a family of one
        n = r["new"]
        r["equivalence"] = FR.equivalence(r["ci90"], [n["lo"], n["hi"]], SESOI[dataset])
        v = r["final"]["verdict"]
        r["holm"] = bool(v != "level" and r["p_holm"] is not None and r["p_holm"] < ALPHA)
        r["reading"] = (f"{v} after Holm" if r["holm"] else f"{v}, not after Holm" if v != "level"
                        else "level; the seed mean's interval excludes zero, not every seed's"
                        if r["equivalence"] == "different" else f"level, {r['equivalence']}")
    return rows


def check_fl(rows, fl):
    """FL minus CodeBERT CE: the point and the project-only interval of the held report, which used the published
    1,000 project resamples: replicate 0 (A15), not the 10,000-resample interval."""
    r = next(x for x in rows if x["key"][2] == "3")
    ref = fl["detection"]["minus CodeBERT CE"]["FlakyLens focal (binary head)"]["auprc_fold"]["diff"]
    first = r["replicates"][0]["old"]
    bad = []
    if abs(r["point"] - ref["point"]) > TOL:
        bad.append(f"FL point {r['point']} vs the held report's")
    if any(abs(first[k] - ref[k]) > TOL for k in ("lo", "hi")):
        bad.append(f"FL project-only interval (first 1,000) differs from the held report's by "
                   f"{max(abs(first[k] - ref[k]) for k in ('lo', 'hi')):.2e}")
    return bad


def slim(row):
    keep = ("key", "point", "new", "old", "ci90", "k_above", "k_below", "kind", "no_run_term", "final", "p", "p_holm",
            "holm", "equivalence", "reading")
    return {k: row[k] for k in keep if k in row}


def short(name):
    return name.replace(" (six-way P(flaky))", "").replace(" (seed 42)", "")


def render(r):
    L = ["# RQ1: decision models against the specialized classifiers at detection", "",
         "Generated by `python scripts/rq1_specialized_pairs.py` (the project decisions of 2026-11-24). "
         "Fold-averaged AUPRC of the raw P(flaky); paired differences with the two-level 95% interval "
         f"(projects and seeds) at {r['resamples']:,} resamples. **Verdict**: ahead / behind when the interval "
         "excludes zero and, for fine-tuned models, all three seeds agree († = not stable). **Holm**: within each "
         "dataset's table. **Equivalence** (A23's test): the 90% interval inside ±SESOI (FlakeBench 0.03, IDoFT "
         "0.02) is equivalent; otherwise different if the 95% interval excludes zero, else inconclusive. "
         "FlakyLens focal is FlakyLens's loss and class weighting under this project's protocol.", ""]
    for ds in ("flakebench", "idoft"):
        rows = [x for x in r["rows"] if x["key"][1] == ds]
        L += [f"## {'FlakeBench' if ds == 'flakebench' else 'IDoFT'}", ""]
        three = [x for x in rows if x["key"][2] == "3"]
        if three:
            x = three[0]
            n = x["new"]
            L += [f"**FlakyLens focal − CodeBERT CE:** {x['point']:+.3f} [{n['lo']:+.3f}, {n['hi']:+.3f}], "
                  f"{x['final']['verdict']}{'' if x['final']['stable'] else ' †'}; equivalence: "
                  f"{x['equivalence']} (90% [{x['ci90'][0]:+.3f}, {x['ci90'][1]:+.3f}]).", ""]
        L += ["| Model | − CodeBERT CE [95%] | verdict | Holm p | equivalence | − FlakyLens focal [95%] | verdict | "
              "Holm p | equivalence |", "|---|---|---|---|---|---|---|---|---|"]
        for m in DECISION[ds]:
            cells = []
            for ref in (CE[ds], FL_NAME):
                x = next(z for z in rows if z["key"][2] == "3b" and z["key"][3] == m and z["key"][4] == ref)
                n = x["new"]
                cells += [f"{x['point']:+.3f} [{n['lo']:+.3f}, {n['hi']:+.3f}]",
                          f"{x['final']['verdict']}{'' if x['final']['stable'] else ' †'}",
                          f"{x['p_holm']:.3f}", x["equivalence"]]
            L.append(f"| {short(m)} | " + " | ".join(cells) + " |")
        L.append("")
    L += ["A23's \"different\" needs only the 95% interval to exclude zero; the decision rule's verdict also needs all "
          "three seeds to agree, so a fine-tuned model's cell can read level and different at once (an interval that "
          "excludes zero on the seed mean but not on every seed).",
          "",
          "IDoFT's hosted models have one run here (no run-to-run term); IDoFT's CodeBERT CE has seed 42 only.", ""]
    return "\n".join(L)


def main(argv=None, out=OUT):
    ap = argparse.ArgumentParser()
    ap.add_argument("--resamples", type=int, default=FR.RESAMPLES)
    ap.add_argument("--workers", type=int, default=FR.WORKERS)
    args = ap.parse_args(argv)
    M = {n: FR._module(n) for n in ("usefulness", "names_in_input", "sixway_head", "hosted_zeroshot_score")}
    rows = []
    for ds in ("flakebench", "idoft"):
        cells, groups, n = cells_for(ds, M)
        print(ds, flush=True)
        rows += decide(FR.final_rows(cells, groups, n, args.workers, args.resamples), ds)
    bad = check_fl(rows, json.loads(FL_JSON.read_text(encoding="utf-8")))
    if bad:
        raise SystemExit(f"RQ1 pairs: checks failed: {bad}")
    result = {"resamples": args.resamples, "sesoi": SESOI, "alpha": ALPHA, "fl_check": "passed",
              "rows": [slim(x) for x in rows]}
    md, js = render(result), json.dumps(result, indent=1, default=float) + "\n"
    barred_found = [w for w in BARRED if w in md + js]
    if barred_found:
        raise SystemExit(f"RQ1 pairs: barred words in the shared output: {barred_found}")
    out.mkdir(parents=True, exist_ok=True)
    (out / "rq1.json").write_text(js, encoding="utf-8")
    (out / "rq1.md").write_text(md, encoding="utf-8")
    return result


if __name__ == "__main__":
    main()
