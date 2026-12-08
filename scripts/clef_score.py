"""One Clef detection score (project decision, 2026-11-01: six-way everywhere, as in the first preliminary analysis).

Clef's FlakeBench detection score is P(flaky) = 1 - P(not flaky) from its six-way answer, the score Clef-flash and Jev
already used. The usefulness tables, the worked examples, the decision analysis (`results/decisions`) and the
prevalence experiment (`results/prevalence`) were switched from Clef's binary answer and rerun; the report package reads
the usefulness tables. On IDoFT the hosted models were only asked the binary question, so all three use P(true) there.
This script checks that every output uses the one score and writes the definition line with Clef's values:
    python scripts/clef_score.py      # -> results/clef_score/clef_score.{json,md}
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "clef_score"
SIXWAY = "Clef (six-way P(flaky))"
DEFINITION = ("Clef's FlakeBench detection score is P(flaky) = 1 − P(not flaky) from its six-way answer, the same "
              "score as Clef-flash and Jev and as the first preliminary analysis. On IDoFT every hosted model was asked only "
              "whether the test is flaky, so Clef, Clef-flash and Jev all use P(flaky) from that binary answer there.")


def J(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def checks():
    """[(what, ok, detail)] over every output that scores Clef on FlakeBench detection."""
    out = []
    usefulness = J("results/usefulness/usefulness.json")["detection"]["flakebench"]["models"]
    clef = [n for n in usefulness if n.startswith("Clef") and not n.startswith("Clef-flash")]
    out.append(("Usefulness: FlakeBench detection row", clef == [SIXWAY], f"rows: {clef}"))
    examples = J("results/examples/examples.json")["FlakeBench detection"]["examples"]
    srcs = {x["test_id"]: x["scores"].get("Clef") for g in examples.values() for x in g}
    out.append(("Worked examples: FlakeBench detection examples carry a Clef score", all(v is not None for v in srcs.values()),
                f"{len(srcs)} examples"))
    decisions = J("results/decisions/decisions.json")["models"]["clef"]
    out.append(("Decision analysis: Clef primary calibration", decisions["primary"] == "platt",
                f"primary: {decisions['primary']}"))
    prevalence = J("results/prevalence/prevalence.json")["models"]["clef"]
    out.append(("Prevalence experiment: Clef question", prevalence["question"] == "category",
                f"question: {prevalence['question']}"))
    for rel in ("results/report_package/tables.md", "results/report_package/tex/usefulness-detection.tex"):
        text = (ROOT / rel).read_text(encoding="utf-8")
        out.append((f"Report package {Path(rel).name}: no binary Clef row",
                    "Clef (binary)" not in text and "six-way P(flaky)" in text, ""))
    return out


def values():
    usefulness = J("results/usefulness/usefulness.json")["detection"]["flakebench"]["models"][SIXWAY]
    names = J("results/names_in_input/names.json")["detection"]["flakebench"]["all"]["models"]
    package = J("results/report_package/values.json")["fold_auprc"]["flakebench"][SIXWAY]
    decisions = J("results/decisions/decisions.json")["models"]["clef"]["per_seed"]["zero-shot"]
    pick = lambda k: {x: usefulness[k][x] for x in ("point", "lo", "hi")}
    return {"pooled_auprc": pick("auprc"), "fold_auprc": {x: package[x] for x in ("point", "lo", "hi")},
            "top1_per_100": pick("top1|per_100_reviewed"), "top5_per_100": pick("top5|per_100_reviewed"),
            "top10_per_100": pick("top10|per_100_reviewed"),
            "binary_fold_auprc_names_in_input": names["Clef (binary)"]["value"]["point"],
            "sixway_fold_auprc_names_in_input": names[SIXWAY]["value"]["point"],
            "decisions_aurc": {m: decisions[m]["aurc"] for m in ("raw", "platt")}}


def render(r):
    c = lambda v, nd=3: f"{v['point']:.{nd}f} [{v['lo']:.{nd}f}, {v['hi']:.{nd}f}]"
    v = r["values"]
    L = ["# One Clef detection score", "", "`python scripts/clef_score.py`.", "",
         "## Definition line (for the second preliminary analysis)",
         "", DEFINITION, "", "## Checks", "", "| Output | Uses the six-way score | Detail |", "|---|---|---|"]
    L += [f"| {w} | {'yes' if ok else '**no**'} | {d} |" for w, ok, d in r["checks"]]
    L += ["", "## Clef on FlakeBench detection (six-way score)", "",
          f"- AUPRC, fold-averaged: {c(v['fold_auprc'])} (the report package's detection table; the binary answer "
          f"gave {v['binary_fold_auprc_names_in_input']:.3f}, `results/names_in_input`).",
          f"- AUPRC, pooled: {c(v['pooled_auprc'])} (the first preliminary analysis's 0.127 is this value, rounded).",
          f"- Flaky per 100 reviewed: top 1% {c(v['top1_per_100'], 1)}, top 5% {c(v['top5_per_100'], 1)}, "
          f"top 10% {c(v['top10_per_100'], 1)} (usefulness tables).",
          f"- Risk-coverage AURC (decision analysis): raw {v['decisions_aurc']['raw']:.4f}, Platt {v['decisions_aurc']['platt']:.4f}.", ""]
    return "\n".join(L)


def main(out=OUT):
    r = {"definition": DEFINITION, "checks": checks(), "values": values()}
    r["all_ok"] = all(ok for _, ok, _ in r["checks"])
    out.mkdir(parents=True, exist_ok=True)
    (out / "clef_score.json").write_text(json.dumps(r, indent=1) + "\n", encoding="utf-8")
    (out / "clef_score.md").write_text(render(r), encoding="utf-8")
    return r


if __name__ == "__main__":
    res = main()
    print("all ok:", res["all_ok"])
    for w, ok, d in res["checks"]:
        print(" ", "ok " if ok else "NO ", w, d)
