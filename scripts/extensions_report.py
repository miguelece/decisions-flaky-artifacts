"""Final-report X: `results/extensions/REPORT.md`, built from the saved outputs of L11, X1, X2 and X3 and from `numbers.tex`
(the project decisions of 2026-12-04). For each task: the pre-registered prediction, the verdict under its rule, a compact table,
the counts, the spend and two sentences for the final report. Each sentence is written with the macros and shown with
their values; a macro missing from `numbers.tex` stops the script. The verdicts' prose is written for the outcomes in
`EXPECTED`, and the script stops if an outcome differs from it.

    python scripts/extensions_report.py      # after final_numbers.py -> results/extensions/REPORT.md
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import extensions_api
import subgroup_detection as X1
import cue_deletion as X2
import names_only_score as X3S

OUT = extensions_api.X
PREREG_COMMIT = "72ec15f"
MACRO = re.compile(r"\\([A-Za-z]+)\{\}")
BARRED = X1.BARRED

SENTENCES = {
    "L11": [r"Of the \ATwentyFiveSetIdoftFlaky{} FlakeBench tests that IDoFT labels flaky, \ATwentyFiveSetOdOrId{} are "
            r"order-dependent or implementation-dependent in IDoFT, and \ATwentyFiveSetAcceptedFix{} have a fix that "
            r"developers accepted.",
            r"Every one of the \ATwentyFiveSetBothLabelOdPairs{} pairs labeled both ways has an order-dependent flaky side."],
    "X1": [r"Flaky tests whose code shows a listed pattern are caught far more often than flaky tests that show none: in "
           r"the 5\% of tests each model finds most suspicious, Kev-4B's six-way head finds "
           r"\XOneRecallMappedCueKev{} of the first group and \XOneRecallNothingVisibleKev{} of the second, and the gap "
           r"holds under all three labelings for Kev-4B and every hosted model.",
           r"Length alone shows a smaller gap in the same direction (\XOneRecallMappedCueLength{} against "
           r"\XOneRecallNothingVisibleLength{}), so "
           r"part of it may reflect test length, and the differences between flaky categories do not hold once the "
           r"conflicting tests are left out."],
    "X2": [r"Deleting the lines that match the cue of a test's category changed the probability hosted models give that "
           r"category by \XTwoJevPLabelUnreadAllDiff{} (Jev), \XTwoClefFlashPLabelUnreadAllDiff{} (Clef-flash) and "
           r"\XTwoClefPLabelUnreadAllDiff{} (Clef), compared with deleting as many other lines.",
           r"With other lines deleted, the probabilities stay near those for the unchanged text (Jev "
           r"\XTwoJevPLabelUnreadAllControl{} against \XTwoJevPLabelUnreadAllOriginal{}), so the drop comes with the "
           r"matched lines and not with a shorter test; it is largest for async wait (Jev "
           r"\XTwoJevPLabelUnreadAsyncWaitDiff{})."],
    "X3": [r"Asking hosted models with the category names alone, without the one-line definitions, changed flaky-only "
           r"macro-F1 by \XThreeClefFlashRawMacroFDiff{} for Clef-flash, which is equivalent within the smallest meaningful "
           r"difference, and by \XThreeJevRawMacroFDiff{} for Jev.",
           r"For Jev the data can neither show a drop nor rule out a change of \XThreeJevRawMacroFDiffLo{}, so whether the "
           r"definitions matter for it stays open."],
}


# The outcomes the prose below describes.
EXPECTED = {"x1_gaps_that_count": ["mapped cue − nothing visible"], "x2_prediction_holds": True,
            "x3_prediction": {"jev": "undetermined", "clef-flash": "supported"}}


def check_prose(x1, x2, x3):
    got = {"x1_gaps_that_count": [g for g, v in x1["gaps"].items() if v["counts"]],
           "x2_prediction_holds": x2["prediction_holds"], "x3_prediction": x3["prediction"]}
    if got != EXPECTED:
        raise SystemExit(f"REPORT: the outcomes changed, so the prose must be rewritten: {got}")


def macros(path):
    return dict(re.findall(r"\\newcommand\{\\([A-Za-z]+)\}\{([^}]*)\}", Path(path).read_text(encoding="utf-8")))


def fill(sentence, tex):
    """The sentence with every macro replaced by its value (a missing macro stops the script)."""
    missing = [m for m in MACRO.findall(sentence) if m not in tex]
    if missing:
        raise SystemExit(f"REPORT: macros not in numbers.tex: {missing}")
    return MACRO.sub(lambda m: tex[m.group(1)], sentence).replace(r"\%", "%")


def sentences(key, tex):
    L = ["**For the final report** (macros, then with their values):", ""]
    for s in SENTENCES[key]:
        L += [f"- `{s}`", f"  - {fill(s, tex)}"]
    return L + [""]


def x1_table(r):
    f = lambda c: f"{c['point']:.2f}"
    L = ["| Flaky tests | n | " + " | ".join(m.split(" (")[0] for m in X1.MODELS) + " |",
         "|---|---|" + "---|" * len(X1.MODELS)]
    for s in X1.SUBGROUPS:
        L.append(f"| {s} | {r['sizes']['published'][s]} | " +
                 " | ".join(f(r["values"]["published"][m]["recall5"][s]) for m in X1.MODELS) + " |")
    return L


def build(x1, x2, x3, l11, tex, spent):
    check_prose(x1, x2, x3)
    noise = max(abs(c["point"]) for c in x3["repeat"] if c["metric"] == "macro_f1")
    gaps = {g: x["counts"] for g, x in x1["gaps"].items()}
    holds = [g for g, ok in gaps.items() if ok]
    L = ["# Why the results came out this way: L11, X1, X2 and X3", "",
         "Built by `python scripts/extensions_report.py`. Predictions and rules were committed in `results/extensions/PREREG.md` "
         f"(`{PREREG_COMMIT}`) before any score was computed or any hosted model was asked.", "",
         f"API spend: ${spent:.2f} of the $5.00 cap. No request failed, and nothing was retrained.", "",
         "Hosted models: Clef and Clef-flash changed since October under the same version name, so the published Clef "
         "numbers rest on October's answers. Clef-flash now also varies between runs, as Jev does.", "",
         "## L11: two label-conflict counts", "",
         f"- **Verdict:** {l11['od_or_id']} of {l11['tests']} tests are order-dependent or implementation-dependent in "
         f"IDoFT; {l11['accepted_fix']} have an accepted fix; {l11['pairs_od']} of {l11['pairs']} pairs have an "
         "order-dependent flaky side.",
         f"- **Against the recheck (116 and 91 of its 124):** the same counts here. The base is {l11['tests']} tests "
         f"instead of 124; {l11['joined']} join to IDoFT's `pr-data.csv` (`{l11['pr_data_commit'][:7]}`), and the rest "
         "count in neither.", ""]
    L += sentences("L11", tex)
    L += ["## X1: detection by flaky category and by visible cue", "",
          "- **Prediction:** test order dependency and tests with nothing visible are detected worst; async wait and time "
          "best.",
          "- **Verdict:** " + (f"the gap \"{', '.join(holds)}\" counts. " if holds else "no gap counts. ") +
          "Each category's gap over test order dependency does not count: async wait and concurrency pass under two "
          "labelings but not with the conflicting tests left out. Length-only shows a cue gap too, a smaller one.",
          f"- **Counts:** {x1['sizes']['published']['mapped cue']} flaky tests with a mapped cue, "
          f"{x1['sizes']['published']['nothing visible']} with nothing visible, {x3['flaky']} in all. Saved scores only.", "",
          "Recall at the top 5%, published labels:", ""]
    L += x1_table(x1) + [""]
    L += sentences("X1", tex)
    primary = [c for c in x2["cells"] if c["arm"] == "unread" and c["category"] is None and c["metric"] == "p_label"]
    L += ["## X2: the cue lines deleted against random lines", "",
          "- **Prediction:** deleting the cue lines lowers the probability of the labelled category more than deleting "
          "control lines, for every model.",
          f"- **Verdict:** {'the prediction holds' if x2['prediction_holds'] else 'the prediction does not hold'} "
          f"for {', '.join(X2.MODELS[c['model']] for c in primary if c['verdict'] == 'lowered')}. Async wait drives most of "
          "it; on unordered collections the probability moves little.",
          f"- **Counts:** {x2['sampled']} tests qualified, {x2['kept']} could be edited, {x2['unread']} of them not read "
          "while the cue list was built (the primary arm). The original texts were asked again in the same session.", "",
          "| Model | Original | Cue lines deleted | Other lines deleted | Difference | Holm p |", "|---|---|---|---|---|---|"]
    for c in primary:
        m = c["means"]
        L.append(f"| {X2.MODELS[c['model']]} | {m['original']:.2f} | {m['cue']:.2f} | {m['control']:.2f} | "
                 f"{c['point']:+.2f} [{c['lo']:+.2f}, {c['hi']:+.2f}] | {c['p_holm']:.3f} |")
    L += ["", "Probability of the labelled category, primary arm."] + [""]
    L += sentences("X2", tex)
    L += ["## X3: category names without the definitions", "",
          "- **Prediction:** a small drop; most of the signal stays.",
          "- **Verdict (raw macro-F1):** " + "; ".join(f"{X3S.NAMES[m]} {v}" for m, v in x3["prediction"].items()) + ". "
          f"A difference of {x3['thresholds']['macro_f1']} is the smallest that counts. Raw first-guess accuracy: "
          + "; ".join(f"{X3S.NAMES[c['model']]} {c['point']:+.3f} ({c['verdict']})" for c in x3["cells"]
                      if c["method"] == "raw" and c["metric"] != "macro_f1") + ".",
          f"- **Counts:** {x3['flaky']} flaky tests, with the calibration fitted on each fold's validation tests. The same "
          f"question asked twice moved macro-F1 by at most {noise:.3f}.", "",
          "| Model | Names only | With definitions | Difference | Verdict |", "|---|---|---|---|---|"]
    for c in x3["cells"]:
        if c["method"] == "raw" and c["metric"] == "macro_f1":
            L.append(f"| {X3S.NAMES[c['model']]} | {c['names']:.3f} | {c['definitions']:.3f} | {c['point']:+.3f} "
                     f"[{c['lo']:+.3f}, {c['hi']:+.3f}] | {c['verdict']} |")
    L += ["", "Flaky-only macro-F1, raw answers. Clef-flash's with-definitions answers were asked again in the same session."] + [""]
    L += sentences("X3", tex)
    return "\n".join(L).rstrip() + "\n"


def main(out=OUT):
    load = lambda rel: json.loads((ROOT / rel).read_text(encoding="utf-8"))
    tex = macros(ROOT / "results" / "final" / "numbers.tex")
    md = build(load("results/extensions/subgroup_detection.json"), load("results/extensions/cue_deletion.json"), load("results/extensions/names_only.json"),
               load("results/label_noise/idoft_record.json"), tex, extensions_api.spent())
    barred_found = [w for w in BARRED if w in md]
    if barred_found:
        raise SystemExit(f"REPORT: barred words: {barred_found}")
    (out / "REPORT.md").write_text(md, encoding="utf-8")
    return md


if __name__ == "__main__":
    print(main())
