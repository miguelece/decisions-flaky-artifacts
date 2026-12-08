"""Report-table macros: every number a listed report column prints has its macro, as the report prints it."""
import importlib.util
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


W = _load("final_numbers", ROOT / "scripts" / "final_numbers.py")
R = _load("final_numbers_preliminary", ROOT / "scripts" / "final_numbers_preliminary.py")
REC = json.loads((W.OUT / "numbers.json").read_text(encoding="utf-8"))
REP = {k: e for k, e in REC["macros"].items() if e["source"] in R.REPORTS}
READ = lambda p: (ROOT / p).read_text(encoding="utf-8")


def _listed_cells():
    """(source, table, row, column, cell text after the report's notes) for every listed column."""
    for path, (_stem, tables, notes, _rule) in R.REPORTS.items():
        found = R.tables_in(READ(path))
        for t, (_tstem, nlab, _first, cols, *_split) in tables.items():
            skip = R.SKIP_ROWS.get((path, t))
            for i, row in enumerate(found[t][1]):
                if skip and re.search(skip, " ".join(row[:nlab])):
                    continue
                for j, spec in enumerate(cols):
                    if spec is not None:
                        cell = row[nlab + j]
                        for pattern in notes:
                            cell = re.sub(pattern, "", cell)
                        yield path, t, i, nlab + j, cell


def test_every_printed_number_has_its_macro_in_order():
    by_cell = {}
    for e in REP.values():
        t, i, j = re.match(r"table(\d+)/row(\d+)/col(\d+)", e["key"]).groups()
        by_cell.setdefault((e["source"], int(t), int(i), int(j)), []).append(e["value"])
    seen = 0
    for path, t, i, j, cell in _listed_cells():
        text = R.clean(cell).replace(" of 3", "")
        want = re.findall(R.NUM, text) or (["none"] if text == "none" else [])
        got = by_cell.get((path, t, i, j), [])
        assert got == want, (path, t, i, j, cell, got)
        seen += bool(want)
    assert seen == len(by_cell) and len(REP) == REC["counts"]["reports"] > 8000


def test_a_fresh_run_gives_the_saved_group():
    fresh = W.reports_macros(R)
    assert fresh == REP and list(fresh) == list(REP)


def test_weeks_four_five_outputs_say_so():
    weeks45 = {"results/prevalence/prevalence.md", "results/idoft_transfer/transfer.md"}
    for e in REP.values():
        assert ("rule_note" in e) == (e["source"] in weeks45)
        if "rule_note" in e:
            assert e["rule_note"] == R.PRELIMINARY and "not under the decision rule" in e["rule_note"]


def test_spot_values_read_off_the_reports():
    spot = {"RepAThreeFBMacroBCTSClefMinusClefFlashPHolm": ("results/top_pairs/top_pairs.md", "0.012"),
            "RepANineIdoftKevFoldMinusLength": ("results/fold_detection/fold_detection.md", None),
            "RepCOnePrimaryKevBinaryHolmP": ("results/combined_baseline/combined_baseline.md", "0.030"),
            "RepCOneRelabelledKevBinaryTostLo": ("results/combined_baseline/combined_baseline.md", "+0.007"),
            "RepATwentyEightRegexInAnotherTestNothingVisibleShare": ("results/root_cause/root_cause.md", "57"),
            "RepRQThreeBPrimaryKevEmPriorParen": ("results/idoft_transfer/transfer.md", "0.859"),
            "RepASeventeenPrevalenceJevPlattBCTSEMRobustAtSecond": ("results/metric_definitions/metric_definitions.md", "50"),
            "RepPRCostKevFlakeBenchDetectionTestOnlyScoring": ("results/practicality/practicality.md", "92"),
            "RepASixBreakEvenCodeBERTThreeFour": ("results/decision_shares/decision_shares.md", "none")}
    for name, (src, value) in spot.items():
        assert REP[name]["source"] == src
        if value is not None:
            assert REP[name]["value"] == value
        assert REP[name]["value"] in READ(src)
    assert "RepRQThreeBPrimaryReferenceSurfaceRawAuprc" in REP                   # mapped, never spelled
    a28 = [n for n in REP if n.startswith("RepATwentyEight") and re.search(r"K(Agree|Seeds|Above|Below)$", n)]
    assert a28 and all(n.endswith(("KAgree", "KSeeds")) for n in a28)          # "k/3 seeds agreeing"
    assert all(REP[n]["value"] == "3" for n in a28 if n.endswith("KSeeds"))
    assert not any("oundary" in n or "Review" in n for n in REP)


def test_pooled_share_brier_rows_are_left_out():
    """A14's and A23's Brier skill rows are on the pooled share; their rescored values are other macros."""
    assert not [n for n in REP if n.startswith(("RepAFourteenJevRepeat", "RepATwentyThreeEFour")) and "Bri" in n]
    assert any(n.startswith("RepAFourteenJevRepeat") for n in REP) and any(n.startswith("RepATwentyThreeEFour")
                                                                           for n in REP)

    def run_with(path, edit):
        text = edit(READ(path))
        return R.report_macros(lambda p: text if p == path else READ(p), W.macro_name, lambda v, s, k, n: v)
    with pytest.raises(SystemExit, match="no row to skip"):
        run_with("results/rerun_noise/rerun_noise.md", lambda s: s.replace("| Brier skill, Platt |", "| Brier, Platt |"))


def test_items_and_cells():
    put = {}
    spec = R.col("X", items=["Raw", "TS"])
    R.cell_macros(lambda n, v, k: put.__setitem__(n, v), "N", "key", "-1.5 ± 0.2 / 3.0 [2.0, 4.0]", spec, ())
    assert put == {"NRaw": "-1.5", "NRawSD": "0.2", "NTS": "3.0", "NTSLo": "2.0", "NTSHi": "4.0"}
    put.clear()
    R.cell_macros(lambda n, v, k: put.__setitem__(n, v), "N", "key", "**+0.049 [+0.016, +0.107] 3/0** ⚑",
                  R.col("X"), ())
    assert put == {"N": "+0.049", "NLo": "+0.016", "NHi": "+0.107", "NAbove": "3", "NBelow": "0"}
    put.clear()
    R.cell_macros(lambda n, v, k: put.__setitem__(n, v), "N", "key", "0/3", R.col("X", ratio=("Robust", "Seeds")), ())
    assert put == {"NRobust": "0", "NSeeds": "3"}
    put.clear()
    R.cell_macros(lambda n, v, k: put.__setitem__(n, v), "N", "key", "single interval", R.col("X"), ())
    assert put == {}


def test_stops():
    noop = lambda n, v, k: None
    for bad in ("about 0.5 or so", "0.5 and 7 more", "0.5 [0.1, 0.9] x2"):
        with pytest.raises(SystemExit, match="outside the grammar"):
            R.cell_macros(noop, "N", "k", bad, R.col("X"), ())
    with pytest.raises(SystemExit, match="items in"):
        R.cell_macros(noop, "N", "k", "0.1 / 0.2 / 0.3", R.col("X", items=["A", "B"]), ())
    with pytest.raises(SystemExit, match="items in"):
        R.cell_macros(noop, "N", "k", "0.1 / 0.2", R.col("X"), ())
    entry = lambda v, s, k, n: v

    def run_with(path, edit):
        text = edit(READ(path))
        return R.report_macros(lambda p: text if p == path else READ(p), W.macro_name, entry)
    a9 = "results/fold_detection/fold_detection.md"
    with pytest.raises(SystemExit, match="header changed"):
        run_with(a9, lambda s: s.replace("| Model | AUPRC pooled |", "| Model | AUPRC (pooled) | x |", 1))
    with pytest.raises(SystemExit, match="has no table"):
        run_with(a9, lambda s: s.split("### IDoFT, non-flaky")[0])
    with pytest.raises(SystemExit, match="cells"):
        run_with(a9, lambda s: s.replace("| CodeBERT CE | 0.113", "| CodeBERT CE | 0.113 | 9", 1))
    with pytest.raises(SystemExit, match="used twice"):
        run_with(a9, lambda s: s.replace("| RLCD Laya-512 |", "| CodeBERT CE |", 1))
    a17 = "results/metric_definitions/metric_definitions.md"
    with pytest.raises(SystemExit, match="no row starting block"):
        run_with(a17, lambda s: s.replace("/ test_only |", "/ testonly |"))
