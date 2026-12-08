"""Final-table macros: every printed cell of the final table set has its macros, spelled as the table prints them."""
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
T = _load("final_numbers_tables", ROOT / "scripts" / "final_numbers_tables.py")
TABLES = json.loads((ROOT / T.SRC).read_text(encoding="utf-8"))
REC = json.loads((W.OUT / "numbers.json").read_text(encoding="utf-8"))
TAB = {k: e for k, e in REC["macros"].items() if e["source"] == T.SRC}


def _cells():
    """(table, row index, cell index, text) for every value cell, and the drops' total labels."""
    for table, rows in TABLES["rows"].items():
        for i, r in enumerate(rows):
            first = 1 if table == "drops" else len(r) - len(T.COLUMNS[table][1])
            for j in range(first, len(r)):
                yield table, i, j, str(r[j])


def _numbers(cell):
    """The numbers a cell prints, in order, leaving out its parenthetical note (e.g. "The preliminary analysis: ahead")."""
    note = re.search(r" \(([^()]*)\)$", cell)
    if note and not re.fullmatch(r"SD [\d.]+|\d/3|\d / \d", note.group(1)):
        cell = cell[: note.start()]
    cell = re.sub(r"\((\d)/3\)", r"\1", cell)                     # k/3 of the rows without shared repositories
    cell = re.sub(r"(?<=\d) / (?=\d)", " ", cell).replace(" of 3", "")
    return re.findall(T.NUM, cell)


def test_every_printed_number_has_its_macro_in_order():
    by_cell = {}
    for name, e in TAB.items():
        if not e["key"].startswith("rows/") or e["key"].endswith("/verdict"):
            continue
        table, i, j = e["key"].split("/")[1:4]                      # drops' counts have no part segment
        by_cell.setdefault((table, int(i), int(j)), []).append(e["value"])
    seen = 0
    for table, i, j, cell in _cells():
        if table == "drops" and j == 1:
            if cell.startswith("total"):
                assert by_cell[(table, i, j)] == re.findall(r"[\d,]+", cell)
                seen += 1
            continue
        want = _numbers(cell)
        got = by_cell.get((table, i, j), [])
        assert got == want, (table, i, j, cell, got)
        seen += bool(want)                                          # an empty cell ("—") has no macro
    assert seen == len(by_cell)


def test_verdicts_follow_the_printed_word():
    for name, e in TAB.items():
        if not name.endswith("Verdict"):
            continue
        table, i, j = e["key"].split("/")[1:4]
        cell = str(TABLES["rows"][table][int(i)][int(j)])
        word = re.search(r"\] (?:\d/\d of 3 )?(ahead|behind)\b", cell)
        assert e["value"] == (word.group(1) if word else "level"), (name, cell)
    assert TAB["TabBaseKevBinaryLengthAuprcVerdict"]["value"] == "ahead"
    assert TAB["TabBaseKevBinaryLengthTopOneVerdict"]["value"] == "level"
    assert TAB["TabContextIdoftJevBrierSkillDiffVerdict"]["value"] == "level"


def test_spot_values_read_off_tables_md():
    md = (ROOT / "results/final/tables/tables.md").read_text(encoding="utf-8")
    spot = {"TabBaseKevSixWaySurfaceAuprcHi": "+0.085", "TabBaseKevSixWaySurfaceTopFiveLo": "+1.7",
            "TabDetectFlakeBenchSurfaceAuprc": "0.146", "TabDetectIdoftKevAuprcSD": "0.009",
            "TabCatReproFlakeKevRawNIODropped": "45", "TabContextIdoftJevBrierSkillDiffLo": "-0.000",
            "TabTransferFromFlakeBenchUnsharedKevRawOverFloorAbove": "0", "TabDropsFlakeBenchListed": "8,574",
            "TabTopKReproFlakeMostCommonTopTwo": "0.733", "TabIdoftNonFlakyKevBottomFive": "71.7"}
    for name, value in spot.items():
        assert TAB[name]["value"] == value
        assert value in md
    assert "| Kev-4B (six-way head) | Length + surface features | +0.015 [-0.047, +0.085] 0/0 of 3 |" in md


def test_saved_numbers_hold_the_tables_group():
    assert W.tables_macros(TABLES, T) == TAB                       # a fresh run gives the saved macros, in order
    assert list(W.tables_macros(TABLES, T)) == list(TAB)
    assert REC["counts"]["tables"] == len(TAB)
    assert all(re.fullmatch(r"Tab[A-Za-z]+", n) for n in TAB)
    assert all(e["rule"] == "source" and e["ledger"] is None for e in TAB.values())


def test_a_full_run_rewrites_the_saved_files(tmp_path):
    rec = W.main(tex_path=tmp_path / "numbers.tex", out=tmp_path)
    assert rec["counts"]["tables"] == len(TAB) and set(TAB) <= set(rec["macros"])
    assert (tmp_path / "numbers.tex").read_bytes() == W.TEX.read_bytes()
    assert (tmp_path / "numbers.json").read_bytes() == (W.OUT / "numbers.json").read_bytes()


def test_rebuild_guard_and_thousands(monkeypatch):
    monkeypatch.setattr(T, "compose", lambda g: g["point"])          # a lossy rebuild must stop
    with pytest.raises(SystemExit, match="rebuild"):
        T.parse("0.5 [0.1, 0.9]")
    monkeypatch.undo()
    t = _tables_with(lambda t: t["rows"]["drops"][0].__setitem__(4, 1234))
    out = T.table_macros(t, W.macro_name, lambda v, k: v)
    assert out["TabDropsFlakeBenchEmptyAll"] == "1,234"


def test_grammar_stops():
    for bad in ("0.5 [0.1 0.9]", "0.5 [0.1, 0.9] 3/0 of 2", "about 0.5", "0.5 (SD 0.1) [0.1, 0.9]"):
        with pytest.raises(SystemExit, match="grammar|rebuild"):
            T.parse(bad)
    assert T.parse("—") is None and T.parse("— (transfer only)") is None
    g = T.parse("+0.140 [-0.007, +0.376] 3/0 of 3 † § (preliminary: ahead)")
    assert (g["point"], g["lo"], g["hi"], g["above"], g["below"], g["verdict"]) == ("+0.140", "-0.007", "+0.376",
                                                                                   "3", "0", None)
    assert T.parse("0.176 [0.023, 0.583] †45")["dropped"] == "45"
    assert T.parse("-0.021 (0 / 0)")["kb"] == "0"


def _tables_with(edit):
    t = json.loads(json.dumps(TABLES))
    edit(t)
    return t


def test_layout_stops():
    entry = lambda v, k: v
    with pytest.raises(SystemExit, match="no macro name for model"):
        T.table_macros(_tables_with(lambda t: t["rows"]["baselines"][0].__setitem__(0, "New model")),
                       W.macro_name, entry)
    with pytest.raises(SystemExit, match="value cells"):
        T.table_macros(_tables_with(lambda t: t["rows"]["baselines"][0].append("1.0")), W.macro_name, entry)
    with pytest.raises(SystemExit, match="two blocks"):
        T.table_macros(_tables_with(lambda t: t["rows"]["usefulness-detection"].pop()), W.macro_name, entry)
    with pytest.raises(SystemExit, match="no columns"):
        T.table_macros(_tables_with(lambda t: t["rows"].__setitem__("new-table", [])), W.macro_name, entry)
    with pytest.raises(SystemExit, match="used twice"):
        T.table_macros(_tables_with(lambda t: t["rows"]["baselines"].append(t["rows"]["baselines"][0])),
                       W.macro_name, entry)
    with pytest.raises(SystemExit, match="verdict cell without"):
        T.table_macros(_tables_with(lambda t: t["rows"]["baselines"][0].__setitem__(2, "+0.049")),
                       W.macro_name, entry)
