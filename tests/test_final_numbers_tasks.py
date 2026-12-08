"""Write-up W step 2: the A-task headline macros. The formats, the pattern walker and its rules, list-form keys, row
pins and pattern counts, and the saved numbers.tex against the A tasks' log entries (values copied by hand from
the working notes, or from the task's .md where the log gives only the point)."""
import importlib.util
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


W = _load("final_numbers")
A = W.load_spec()


@pytest.mark.parametrize("x,f,want", [
    (0.12345, "3", "0.123"), (0.12345, "+3", "+0.123"), (-0.0002, "+3", "-0.000"), (0.0498, "+2", "+0.05"),
    (0.18380, "%1", "18.4"), (0.94825, "%0", "95"), (-0.0716, "+%1", "-7.2"), (8210, "d", "8,210"), (77.0, "d", "77"),
    (2.26, "0", "2"), (6.9e-09, "<3", "0.001"), (0.04995005, "3", "0.050"),
])
def test_fmt(x, f, want):
    assert W.fmt(x, f) == want


@pytest.mark.parametrize("x,f", [(0.5, "d"), (0.002, "<3"), (True, "d"), ("0.1", "3"), (None, "3")])
def test_fmt_refuses(x, f):
    with pytest.raises(SystemExit):
        W.fmt(x, f)


DOC = {"m": {"a": {"v": 1, "ok": True}, "b": {"v": 5, "ok": False}, "c": {"w": 9}},
       "rows": [{"id": "x", "n": 2, "p": "s", "q": "s"}, {"id": "y", "n": 3, "p": "s", "q": "t"},
                {"id": "z", "n": 4, "p": "u", "q": "t"}],
       "a/b": {"c": 7}}


def test_walk():
    assert list(W.walk(DOC, ["m", "*", "v"])) == [1, 5]                 # "c" has no "v": skipped below a "*"
    assert list(W.walk(DOC, ["m", ("a", "b"), "v"])) == [1, 5]
    assert list(W.walk(DOC, ["rows", {"id": ("x", "z")}, "n"])) == [2, 4]
    assert list(W.walk(DOC, ["rows", {"p": "s"}, "n"])) == [2, 3]
    assert list(W.walk(DOC, ["rows", 1, "n"])) == [3]
    assert list(W.walk(DOC, ["a/b", "c"])) == [7]
    with pytest.raises(SystemExit):
        list(W.walk(DOC, ["m", ("a", "c"), "v"]))                       # a listed key must exist
    with pytest.raises(SystemExit):
        list(W.walk(DOC, ["nope"]))


def test_aggregate():
    assert W.aggregate("sum", [1, 5]) == 6
    assert W.aggregate("min", [3, -2, 1]) == -2 and W.aggregate("max", [3, -2, 1]) == 3
    assert W.aggregate("maxabs", [0.01, -0.019, 0.005]) == 0.019
    assert W.aggregate("count", [True, False, True, [], ["x"]]) == 3
    assert W.aggregate("count_false", [True, False, False]) == 2
    assert W.aggregate("len", [[1, 2, 3]]) == 3
    with pytest.raises(SystemExit):
        W.aggregate("len", [[1], [2]])
    assert W.aggregate("count_ne:p:q", DOC["rows"]) == 2
    assert W.aggregate("count_ne:p:q", DOC["rows"][:1]) == 0


def test_get_list_key_and_segments():
    assert W.segments("a/b/0") == ["a", "b", "0"]
    assert W.segments(["c_resolution", "flakebench/raw", "at_0"]) == ["c_resolution", "flakebench/raw", "at_0"]
    assert W.get("results/jev_resolution/jev_resolution.json", ["c_resolution", "flakebench/raw", "at_0"]) == 1509
    assert W.get("results/information_cost/information_cost.json", "3/model") == "Kev-4B"     # a file that is a list


def _entry(**kw):
    e = {"task": "A99", "name": "X", "file": "results/top_pairs/top_pairs.json", "fmt": "3", "pin": None,
         "key": "tables/fb_det_auprc/bcts/0/a_value"}
    e.update(kw)
    return e


def test_a_macros_pins_counts_and_clashes():
    out = W.a_macros([_entry(pin={"tables/fb_det_auprc/bcts/0/b": "Jev"})])
    assert out == {"ANinetyNineX": {"value": "0.166", "source": "results/top_pairs/top_pairs.json",
                                    "key": "tables/fb_det_auprc/bcts/0/a_value", "ledger": None, "rule": "source",
                                    "task": "A99"}}
    with pytest.raises(SystemExit, match="row moved"):
        W.a_macros([_entry(pin={"tables/fb_det_auprc/bcts/0/b": "Clef"})])
    agg = _entry(rule="sum", key="summary/*/verdicts", file="results/two_level/two_level.json", fmt="d")
    assert W.a_macros([{**agg, "n": 5}])["ANinetyNineX"]["value"] == "444"     # 424 before the FL release
    with pytest.raises(SystemExit, match="reached 5 values"):
        W.a_macros([{**agg, "n": 4}])
    with pytest.raises(SystemExit, match="used twice"):
        W.a_macros([_entry(), _entry()])
    assert W.a_macros([{**agg, "n": 5, "key": ["summary", "*", "verdicts"]}])["ANinetyNineX"]["key"] == [
        "summary", "*", "verdicts"]


def test_barred_words_include_the_a21_list():
    assert W.barred_words("a review, a Review, P6, a lesson, Lesson 2, pass_one") == [
        "review", "Review", "P6", "lesson", "Lesson", "pass_"]


def test_spec_scope():
    tasks = {e["task"] for e in A.SPEC}
    assert tasks == {f"A{k}" for k in (2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 21, 23, 24, 25,
                                       26, 27, 28, 29, 30, 31, 33)} | {"L5"}      # L5: the project decisions of 2026-11-24
    assert all((ROOT / e["file"]).is_file() for e in A.SPEC)
    assert all(e["file"] == "results/label_conflicts/false_negative_cost.json" for e in A.SPEC if e["task"] == "L5")
    assert all("/internal/" not in e["file"] for e in A.SPEC)
    assert W.macro_name("L", "5", "KevBreakEvenAtFiftyD1") == "LFiveKevBreakEvenAtFiftyDOne"
    assert all("rule" not in e or isinstance(e["n"], int) and e["n"] > 0 for e in A.SPEC)
    assert all(set(n) >= {"task", "figure"} for n in A.NO_SOURCE)


def _saved():
    text = W.TEX.read_text(encoding="utf-8")
    tex = dict(re.findall(r"^\\newcommand\{\\([A-Za-z]+)\}\{([^{}]*)\}$", text, flags=re.M))
    rec = json.loads((W.OUT / "numbers.json").read_text(encoding="utf-8"))
    return tex, rec


def test_saved_a_macros_match_the_spec():
    tex, rec = _saved()
    a = {k: e for k, e in rec["macros"].items() if e.get("task")}
    assert len(a) == rec["counts"]["a"] == len(A.SPEC)
    # W step 5: a pooled-share Brier skill macro takes its rule value; the spec's own entry is kept beside it
    a = {k: ({**{f: e[f] for f in e if f not in ("pooled_share", "brier_reference")},
              **e["pooled_share"]} if "pooled_share" in e else e) for k, e in a.items()}
    assert a == json.loads(json.dumps(W.a_macros(A.SPEC)))
    assert rec["a_without_source"] == A.NO_SOURCE
    assert rec["counts"]["total"] == len(tex)


# Copied by hand from the log entries (the working notes) or, for interval ends the log leaves out, from
# the task's own .md. The counts FL's release moved (A13, A15, A17, A21, A23, A30) are copied from the working notes
# "FL release: the final layer and the counts it moved".
LOGGED = {
    # A2
    "ATwoKevBctsIdodtd": "0.579", "ATwoJevBctsIdodtd": "0.578", "ATwoKevMinusJevBctsLo": "-0.044",
    "ATwoKevMinusJevBctsHi": "+0.091", "ATwoIdodtdDrawnFloor": "0.315", "ATwoRawShareLostLo": "0.46",
    "ATwoRawShareLostHi": "0.76", "ATwoJevBctsShareLostLo": "0.05", "ATwoJevBctsNioFoldOneF": "0.493",
    "ATwoJevBctsNioFoldOnePredicted": "42", "ATwoClefRawIdodtd": "0.576",
    # A3 (the rerun); the log writes the Holm p 0.0499, the saved value is 0.04995
    "AThreeClefBctsAuprc": "0.124", "AThreeKevMinusJevBcts": "+0.048", "AThreeKevMinusJevBctsLo": "+0.015", "AThreeKevMinusJevBctsHolm": "0.050",
    "AThreeKevMinusClefFlashBcts": "+0.079", "AThreeClefFlashBehindTopOneHi": "+0.17", "AThreeGroupBctsAhead": "7",
    "AThreeClefFlashMinusRlcdBctsHi": "+0.185",
    # A4 (N2's Platt AURC)
    "AFourClefFoldAuprc": "0.152", "AFourClefPooledAuprc": "0.127", "AFourClefTopFivePerHundred": "18.8",
    "AFourClefAurcRaw": "0.0666", "AFourClefAurcPlatt": "0.0120",
    # A5
    "AFiveKevMinusRlcdSeedFortyThreeLo": "-0.002", "AFiveKevMinusRlcdSeedFortyFour": "+0.063",
    "AFiveRlcdMinusSurfaceHi": "-0.005",
    # A6 (N2's hosted values)
    "ASixKevBreakEvenAtFifty": "7", "ASixClefBreakEvenAtSeventyFive": "15", "ASixJevBreakEvenAtSeventyFive": "20",
    "ASixKevSavingTenTimes": "+96.9", "ASixJevSavingTenTimesLo": "+32.6", "ASixClefFlashSavingTenTimesLo": "-35.5",
    "ASixTopFiveFprHi": "0.047", "ASixKevPrecisionAtThreePointFour": "20", "ASixLengthPrecisionAtFifty": "73",
    "ASixTopHundredNonFlakyLo": "65",
    # A7, A8, A9
    "ASevenSixWayMinusSurfaceFold": "+0.015", "ASevenSixWayMinusSurfaceTopFiveHi": "+12.9",
    "ASevenSixWayMinusSurfaceTopOne": "-1.2", "ASevenSixWayMinusLengthFoldLo": "+0.041",
    "AEightJevMinusSurfaceTopTen": "+3.9", "AEightClefFirstGuessBctsLo": "42", "AEightJevFirstGuessRawHi": "77",
    "ANineLengthFoldAuprc": "0.085", "ANineKevMinusLengthFoldHi": "+0.124", "ANineVerdictsChanged": "4",
    "ANineKevIdoftNonFlakyAuprc": "0.523",
    # A10, A11, A12
    "ATenIdodtdMajorityFloor": "0.298", "ATenJevMappedRawShareLost": "0.59", "ATenHostedMappedBctsShareLostLo": "0.32",
    "AElevenKevMatchedTpr": "95", "AElevenKevTwinFprLo": "57", "AElevenOthersTwinFprLo": "90",
    "AElevenOthersNonFlakyFprLo": "91", "AElevenChangeConditionGap": "+0.43", "AElevenTwins": "369",
    "ATwelveNoSharedReposMinusInDataset": "-0.021", "ATwelveNoOverlapTransfer": "0.626",
    "ATwelveNoSharedReposBackMinusFloor": "+0.228", "ATwelveSharedReposFlakeBenchTests": "2,910",
    "ATwelveSharedRepos": "30",
    # A13, A14, A15
    "AThirteenVerdicts": "444", "AThirteenChanged": "11", "AThirteenWidthRatioT": "1.29",
    "AThirteenJevContextBrierSkillLo": "-0.000", "AFourteenThresholdFlakeBenchMacroF": "0.12",
    "AFourteenThresholdPerHundred": "5", "AFourteenJevRepeatMacroF": "0.014", "AFifteenBorderline": "150",
    "AFifteenNotStable": "33", "AFifteenNotStableNotBorderline": "4", "AFifteenNotStableSTwo": "11",
    "AFifteenMonteCarloSe": "0.0011", "AFifteenMovesPublishedRule": "7", "AFifteenMovesTwoLevelRule": "9",
    # A16, A17
    "ASixteenLengthMacroF": "0.285", "ASixteenSurfaceTopOneHi": "0.525", "ASixteenSurfaceMacroFOverFloor": "+0.135",
    "ASixteenKevBctsMinusLengthTopOneLo": "-0.028", "ASixteenTrainFlakyPerFoldLo": "164",
    "ASixteenTrainFlakyPerFoldHi": "176", "ASeventeenKevBctsBrierSkill": "-0.057",
    "ASeventeenCeOnlyBctsBrierSkill": "-0.272", "ASeventeenKevBctsBrierSkillProjectLo": "-1.064",
    "ASeventeenSignFlips": "0", "ASeventeenVerdictMoves": "38", "ASeventeenPrevalenceRobust": "0",
    "ASeventeenPrevalenceRows": "30", "ASeventeenKevSixWayMcc": "0.216", "ASeventeenHostedIdoftMccLo": "0.007",
    "ASeventeenHostedIdoftMccHi": "0.087",
    # A18, A20, A21
    "AEighteenKevRawCoverage": "0.514", "AEighteenKevPlattCoverageSd": "0.124", "AEighteenLengthIdoftCoverageFive": "0.024",
    "ATwentyFlakeBenchPairs": "86", "ATwentyFlakeBenchTests": "87", "ATwentyFlakeBenchPairsLooser": "1,795",
    "ATwentyIdoftPairsWithinFold": "3,313", "ATwentyOneRows": "27", "ATwentyOneTestFold": "22",
    # A23, A24, A25
    "ATwentyThreeEquivalent": "12", "ATwentyThreeComparisons": "44", "ATwentyThreeJevContextBrierSkillLo": "+0.015",
    "ATwentyThreeFlakeBenchBound": "0.105", "ATwentyThreeReproFlakeBound": "+0.107",
    "ATwentyFourCodeBERTTruncatedFlaky": "19.6", "ATwentyFourIdoftTruncatedLo": "12",
    "ATwentyFourReproFlakeTruncatedHi": "14", "ATwentyFourKevGpuHours": "0.84",
    "ATwentyFiveSetUnion": "189", "ATwentyFiveFalseAlarms": "77", "ATwentyFiveKevMinusLengthRelabelledHi": "+0.101",
    "ATwentyFiveKevMinusLengthRelabelledSeedsAhead": "1", "ATwentyFiveVerdictChanges": "17",
    # A26
    "ATwentySixBrierSkillMillionth": "-0.036", "ATwentySixBrierSkillFiveThousandths": "+0.023",
    "ATwentySixFlakyOnlyBctsThousandth": "0.602", "ATwentySixFourWayBctsHundredth": "0.520",
    "ATwentySixIdodtdBctsRankMillionth": "3", "ATwentySixIdodtdBctsRankThousandth": "1",
    "ATwentySixCOneJevMillionthHolm": "0.072", "ATwentySixAtZero": "1,509", "ATwentySixAtZeroShare": "18.4",
    "ATwentySixJevTopTwoColumnOrder": "0.880", "ATwentySixClefTopTwoExpected": "0.877",
    # A27, A28, A29
    "ATwentySevenFlakeBenchTopFive": "44.6", "ATwentySevenFlakeBenchDropOne": "0.019",
    "ATwentySevenIdoftDropOne": "0.005", "ATwentySevenCategorizationDropOne": "0.031",
    "ATwentySevenENineDropOne": "0.031", "ATwentySevenIdoftJevHits": "25.9", "ATwentySevenENineResetVariable": "84.1",
    "ATwentyEightSingleCategory": "2,890", "ATwentyEightKappa": "-0.009", "ATwentyEightFlakyFixKappaLo": "-0.434",
    "ATwentyEightClefFlashPlattSplit": "+0.018", "ATwentyEightJevRecallSplit": "-0.123",
    "ATwentyNineRequests": "86,332", "ATwentyNineSumOff": "158", "ATwentyNineJevAuprcRenormalized": "0.1377",
    "ATwentyNineVersionControls": "60",
    # A30, A31, A33
    "AThirtyFoldSeeds": "475", "AThirtyLayaFoldSeeds": "181", "AThirtyOneIdoftExactP": "0.017",
    "AThirtyOneReproFlakeDuplicateP": "0.001", "AThirtyOneNoRowResetVariableHolm": "0.001",
    "AThirtyOneOutsideResetVariableRemovedShare": "69.6", "AThirtyOneFlaggedCells": "168",
    "AThirtyOneSmallBinEce": "30", "AThirtyOneEce": "68", "AThirtyOneCaptionsMissingBefore": "16",
    "AThirtyOneCaptionsMissingNow": "0", "AThirtyThreeGroupNoRow": "102", "AThirtyThreeChangeConditionScored": "17.4",
    "AThirtyThreeChangeConditionP": "0.029",
}


def test_saved_values_against_the_logs():
    """The logs give the pooled-share Brier skill; numbers.tex carries the rule value and keeps the logged one."""
    tex, rec = _saved()
    shown = {n: rec["macros"][n]["pooled_share"]["value"] if "pooled_share" in rec["macros"].get(n, {}) else tex.get(n)
             for n in LOGGED}
    wrong = {n: (shown[n], v) for n, v in LOGGED.items() if shown[n] != v}
    assert wrong == {}


def test_values_with_a_ledger_macro_are_not_repeated():
    """The ledger's points stay the only macro for them (W step 2 rule); A adds interval ends only."""
    tex, rec = _saved()
    assert tex["LedgerPAEight"] == "77" and "ASixTopHundredNonFlaky" not in tex
    assert tex["LedgerDSeventyEightFifteenA"] == "0.576" and "ATwentySixFlakyOnlyBctsFiveThousandths" not in tex
    assert tex["LedgerDSixSixB"] == "0.540" and "ATwentySixFourWayBctsFiveThousandths" not in tex
    a_sources = {e["source"] for e in rec["macros"].values() if e.get("task")}
    assert not any("A22" in s or "A1/" in s for s in a_sources)
