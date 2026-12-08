"""Write-up W step 1: macro names, the ledger value parser and its fallback, name clashes, the TeX checks, and the
saved numbers.tex against its sources (the ledger's recomputed text, C1, C2 and PR, with values read off their
reports by hand)."""
import csv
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
WORDS = ("issue", "T4", "A22")


def test_words():
    assert [W.words(n) for n in (0, 7, 14, 20, 78, 99)] == ["Zero", "Seven", "Fourteen", "Twenty", "SeventyEight",
                                                            "NinetyNine"]
    with pytest.raises(ValueError):
        W.words(100)


def test_macro_name():
    assert W.macro_name("Ledger", "P", "5L", "1a") == "LedgerPFiveLOneA"
    assert W.ledger_name("D78-14") == "LedgerDSeventyEightFourteen"
    assert W.ledger_name("P-5L-4c") == "LedgerPFiveLFourC"
    assert W.macro_name("COne", "Clef-flash", "") == "COneClefFlash"


@pytest.mark.parametrize("text,want", [
    ("1,141", [("", "1,141")]),
    ("93%", [("", "93")]),
    ("+0.110", [("", "+0.110")]),
    ("−0.003", [("", "-0.003")]),
    ("82 tests", [("", "82")]),
    ("0.446 [0.291, 0.590]", [("", "0.446"), ("Lo", "0.291"), ("Hi", "0.590")]),
    ("-2.8 [-18.6, +15.2] per 100", [("", "-2.8"), ("Lo", "-18.6"), ("Hi", "+15.2")]),
    ("0.74–0.80", [("Lo", "0.74"), ("Hi", "0.80")]),
    ("52–75%", [("Lo", "52"), ("Hi", "75")]),
    ("0.660 → 0.360", [("From", "0.660"), ("To", "0.360")]),
    ("0.316 / 0.310", [("A", "0.316"), ("B", "0.310")]),
    ("47% / 48%", [("A", "47"), ("B", "48")]),
    ("+7.2 [+0.6, +14.0]; +3.5 [+0.7, +6.6]", [("A", "+7.2"), ("ALo", "+0.6"), ("AHi", "+14.0"), ("B", "+3.5"),
                                              ("BLo", "+0.7"), ("BHi", "+6.6")]),
    ("0.80–0.84 vs 0.88–0.91", [("ALo", "0.80"), ("AHi", "0.84"), ("BLo", "0.88"), ("BHi", "0.91")]),
    ("pooled: binary 0.136, six-way head 0.152", None),
    ("RLCD Laya-512 [-0.54, 0.85]", None),
])
def test_parse_value(text, want):
    assert W.parse_value(text) == want


@pytest.mark.parametrize("text,want", [
    ("0.030 (per seed 42: 0.003, 43: 0.021)", [("", "0.030")]),
    ("+0.062 pooled; +0.059 fold-averaged (x.json)", [("A", "+0.062"), ("B", "+0.059")]),
    ("4.1× (binary, pooled); 4.3× (binary, fold-averaged)", [("A", "4.1"), ("B", "4.3")]),
    ("61% of the Brier skill gain (+0.047 all)", [("", "61")]),
    ("fold-avg AUPRC diff -0.003, 0/3; top 5% +7.2", None),
    ("512: 0.081, 8192: 0.070", None),
])
def test_parse_lead(text, want):
    assert W.parse_lead(text) == want


def _row(cid, rec, match="yes"):
    return {"claim_id": cid, "recomputed": rec, "match": match}


def test_ledger_macros_skip_and_clash(monkeypatch):
    monkeypatch.setattr(W, "EXTRA", [])
    rows = [_row("X-1", "0.5"), _row("X-2", "", "unchecked"), _row("X-3", "a verdict"), _row("X-4", "0.1 / 0.2"),
            _row("X-5", "5", "unchecked")]
    out, skipped = W.ledger_macros(rows)
    assert list(out) == ["LedgerXOne", "LedgerXFourA", "LedgerXFourB"] and skipped == ["X-2", "X-3", "X-5"]
    assert out["LedgerXFourB"]["value"] == "0.2" and out["LedgerXOne"]["ledger"] == "X-1"
    with pytest.raises(SystemExit):
        W.ledger_macros([_row("X-4a", "0.1"), _row("X-4", "0.1 / 0.2")])
    with pytest.raises(SystemExit):
        W.merge({"A": {}}, {"A": {}})


def test_check_flags_bad_names_and_values():
    good = {"Name": {"value": "+0.041"}}
    assert W.check(good) == []
    assert W.check({"Name1": {"value": "1"}, "Pct": {"value": "93%"}, "Brace": {"value": "{x}"}}) == [
        "Name1", "Pct", "Brace"]


def _saved():
    text = W.TEX.read_text(encoding="utf-8")
    tex = dict(re.findall(r"^\\newcommand\{\\([A-Za-z]+)\}\{([^{}]*)\}$", text, flags=re.M))
    rec = json.loads((W.OUT / "numbers.json").read_text(encoding="utf-8"))
    return text, tex, rec


def test_saved_tex_matches_its_record():
    text, tex, rec = _saved()
    body = [l for l in text.splitlines() if not l.startswith("%")]
    assert len(body) == len(tex) == len(rec["macros"]) == rec["counts"]["total"]
    assert tex == {k: v["value"] for k, v in rec["macros"].items()}
    assert W.check(rec["macros"]) == []


def test_ledger_macros_against_the_ledger():
    _, tex, rec = _saved()
    with open(W.LEDGER, encoding="utf-8", newline="") as f:
        ledger = {r["claim_id"]: r for r in csv.DictReader(f)}
    by_claim = {}
    for name, e in rec["macros"].items():
        if e["ledger"]:
            by_claim.setdefault(e["ledger"], []).append(name)
            if e["rule"] != "source":
                written = ledger[e["ledger"]]["recomputed"].replace("−", "-")
                assert re.search(rf"(?<![\d.]){re.escape(tex[name])}(?![\d])", written), (name, written)
    assert sorted(set(ledger) - set(by_claim)) == sorted(rec["ledger_without_macro"])
    assert sorted(rec["ledger_without_macro"]) == ["P-R-2", "P-R-2b", "P-R-5", "P-S-1", "P-S-7", "R-4"]
    for name, want in {"LedgerPFiveLOneG": "1,141", "LedgerDSeventyEightFourteen": "0.577",
                       "LedgerDSeventyEightFourteenHi": "0.698", "LedgerPATwentySix": "61",
                       "LedgerPAOneFoldBinary": "0.144", "LedgerPRFifteenLong": "0.070",
                       "LedgerPAEight": "77"}.items():
        assert tex[name] == want, name


def test_new_results_read_off_their_reports():
    """Values copied by hand from combined_baseline.md, cue_validation.md and practicality.md."""
    _, tex, rec = _saved()
    want = {"COneKevBinaryDiff": "+0.041", "COneKevBinaryDiffLo": "+0.011", "COneKevBinaryDiffHi": "+0.089",
            "COneKevSixWayDiff": "+0.047", "COneCodeBERTDiffLo": "-0.002", "COneClefCombined": "0.185",
            "COneKevBinaryBaseline": "0.126", "COneKevBinaryRelabelledDiff": "+0.028",
            "CTwoSleepPrecision": "0.62", "CTwoSleepPrecisionLo": "0.46", "CTwoSleepRecallHi": "0.85",
            "CTwoClockOverShare": "+0.51", "CTwoThreadsPrecisionAll": "0.41", "CTwoTests": "239", "CTwoAllTests": "276",
            "PRKevTopFiveAlarms": "4.2", "PRKevTopFiveRecall": "0.29", "PRKevIDoFTNonFlakyPerHundred": "48.7"}
    for name, v in want.items():
        assert tex[name] == v, name
    pr = json.loads(W.PR_JSON.read_text(encoding="utf-8"))["macros"]
    assert all(tex[k] == v for k, v in pr.items())
    for name, e in rec["macros"].items():
        if e["source"] != "results/final/ledger.csv":
            assert (ROOT / e["source"]).exists(), name


def test_no_barred_words():
    assert W.barred_words("an A22 of names.json") == ["A22"]
    text, _, rec = _saved()
    blob = text + json.dumps(rec, ensure_ascii=False)
    assert [w for w in WORDS if w in blob] == []
