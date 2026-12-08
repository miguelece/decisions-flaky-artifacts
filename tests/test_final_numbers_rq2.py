"""Write-up W (after step 3; project decision 2026-11-11, "Add them first"): RQ2's macros in numbers.tex. Each macro is checked
against the cell `rq2.md` prints for it (a separate rendering path, in scripts/final_rq2.py), against values copied by hand
from rq2.md and the working notes, and the stops (unknown names, floors that differ, mixed transfer counts) are exercised."""
import importlib.util
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
MD = ROOT / "results" / "final" / "w" / "rq2" / "rq2.md"


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


W = _load("final_numbers")
METHOD_MD = {"raw": "raw", "bcts": "BCTS"}
FROM_MD = {"flakebench": "FlakeBench → ReproFlake", "reproflake": "ReproFlake → FlakeBench"}


def _saved():
    text = W.TEX.read_text(encoding="utf-8")
    tex = dict(re.findall(r"^\\newcommand\{\\([A-Za-z]+)\}\{([^{}]*)\}$", text, flags=re.M))
    rec = json.loads((W.OUT / "numbers.json").read_text(encoding="utf-8"))
    return tex, rec


def _rq2():
    return json.loads(W.RQ2_JSON.read_text(encoding="utf-8"))


def _md_rows():
    return [[c.strip() for c in l.strip().strip("|").split("|")] for l in MD.read_text(encoding="utf-8").splitlines()
            if l.startswith("| ") and not l.startswith("| Model") and not l.startswith("| From")]


def _shown(tex, base):
    """The cell text the macros spell: "point [lo, hi]" and " k/3" when there is a K macro; md's minus sign."""
    s = f"{tex[base]} [{tex[base + 'Lo']}, {tex[base + 'Hi']}]"
    if base + "K" in tex:
        s += f" {tex[base + 'K']}/3"
    return s.replace("-", "−")


def _starts(cell, want):
    return cell == want or cell.startswith(want + " ")


def test_table_macros_spell_the_published_cells():
    tex, _ = _saved()
    rows = _md_rows()
    seen = 0
    for row in _rq2()["table"]:
        m, meth = W.RQ2_MODEL[row["model"]], W.RQ2_METHOD[row["method"]]
        line = [r for r in rows if r[:2] == [row["model"], METHOD_MD[row["method"]]] and len(r) == 11]
        assert len(line) == 1, (row["model"], row["method"])
        cells = line[0][2:]
        for j, (ds, dname) in enumerate(W.RQ2_DATASET.items()):
            for i, (stat, sname) in enumerate(W.RQ2_TABLE_STAT.items()):
                cell = cells[3 * j + i]
                base = W.macro_name("RQTwo", m, meth, dname, sname)
                if base not in tex:
                    assert cell == "—", (base, cell)
                    continue
                assert _starts(cell, _shown(tex, base)), (base, cell)
                seen += 1
    # 17 rows of 9 cells, less length-only against itself (3); FlakyLens focal has FlakeBench cells since the FL release
    assert seen == 17 * 9 - 3


def test_transfer_and_sensitivity_macros_spell_the_published_cells():
    tex, _ = _saved()
    rows = _md_rows()
    for t in _rq2()["transfer"]:
        base = W.macro_name("RQTwoTransfer", W.RQ2_FROM[t["from"]], W.RQ2_MODEL[t["model"]], W.RQ2_METHOD[t["method"]])
        line = [r for r in rows if r[:3] == [FROM_MD[t["from"]], t["model"], METHOD_MD[t["method"]]]]
        assert len(line) == 1, base
        assert line[0][3] == tex[base].replace("-", "−")
        for col, stat in ((4, "OverFloor"), (5, "OverInDataset")):
            if base + stat in tex:
                assert _starts(line[0][col], _shown(tex, base + stat)), base + stat
            else:                                   # FlakyLens focal is transfer-only: no in-dataset run
                assert line[0][col] == "—" and t["in_dataset"] is None, base + stat
    for s in _rq2()["sensitivity"]:
        base = W.macro_name("RQTwoWithoutOverlap", W.RQ2_MODEL[s["model"]], W.RQ2_METHOD[s["method"]])
        line = [r for r in rows if r[:2] == [s["model"], METHOD_MD[s["method"]]] and len(r) == 4]
        assert len(line) == 1, base
        assert _starts(line[0][2], _shown(tex, base + "OverFloor")), base
        if "minus_length" in s:
            assert _starts(line[0][3], _shown(tex, base + "OverLength")), base
        else:
            assert line[0][3] == "—" and base + "OverLength" not in tex


def test_every_rq2_number_has_one_macro():
    """Counted independently from rq2.json: three macros per cell plus k/3 where the seeds give one, the scalars of
    each transfer row, three floors, two transfer test counts, 13 limits and two resample counts."""
    r, (_, rec) = _rq2(), _saved()
    cells = [c for row in r["table"] for ds in ("flakebench", "idodtd", "four_way")
             for c in (row[ds] or {}).values() if c is not None]
    cells += [t[k] for t in r["transfer"] for k in ("transfer_minus_floor", "transfer_minus_in_dataset") if t.get(k)]
    cells += [s[k] for s in r["sensitivity"] for k in ("minus_floor", "minus_length") if s.get(k)]
    n = sum(3 + (c.get("k") is not None) for c in cells)
    n += sum((t["transfer"] is not None) + (t["in_dataset"] is not None) + (t["floor"] is not None)
             for t in r["transfer"])
    n += 3 + 2 + 13 + 2
    rq2 = {k: e for k, e in rec["macros"].items() if e["source"] == W.RQ2_SRC}
    assert len(rq2) == n == rec["counts"]["rq2"] == 847        # 815 before the FL release
    assert all(k.startswith("RQTwo") for k in rq2)
    assert not any(k.startswith("RQTwo") for k, e in rec["macros"].items() if e["source"] != W.RQ2_SRC)


def test_interval_ends_hold_the_point():
    tex, _ = _saved()
    for name in tex:
        if name.startswith("RQTwo") and name + "Lo" in tex:
            lo, x, hi = (float(tex[name + s]) for s in ("Lo", "", "Hi"))
            assert lo <= x <= hi, name


def test_values_copied_from_the_reports():
    """From rq2.md and the working notes (the reports' 0.640 / 0.577, 0.547 / 0.579, Jev 0.578, length 0.285,
    Kev minus length +0.355, margins 0.459 and 0.185, T 0.657 and 0.342, the five limits)."""
    tex, _ = _saved()
    want = {"RQTwoKevRawFlakeBench": "0.640", "RQTwoKevRawFlakeBenchLo": "0.546", "RQTwoKevRawFlakeBenchHi": "0.719",
            "RQTwoKevBCTSFlakeBench": "0.577", "RQTwoKevRawIDODTD": "0.547", "RQTwoKevBCTSIDODTD": "0.579",
            "RQTwoJevBCTSIDODTD": "0.578", "RQTwoJevRawIDODTD": "0.526", "RQTwoLengthRawFlakeBench": "0.285",
            "RQTwoKevRawFlakeBenchOverLength": "+0.355", "RQTwoKevRawFlakeBenchOverLengthK": "3",
            "RQTwoKevRawFlakeBenchOverFloor": "+0.459", "RQTwoKevRawFourWayOverFloor": "+0.185",
            "RQTwoLengthRawIDODTDOverFloorLo": "-0.007", "RQTwoKevRawIDODTDOverLength": "+0.196",
            "RQTwoFloorFlakeBench": "0.181", "RQTwoFloorIDODTD": "0.315", "RQTwoFloorFourWay": "0.209",
            "RQTwoTransferFromFlakeBenchKevRaw": "0.657", "RQTwoTransferFromFlakeBenchKevRawOverFloor": "+0.342",
            "RQTwoTransferFromFlakeBenchKevRawInDataset": "0.547",
            "RQTwoTransferFromFlakeBenchTests": "836", "RQTwoTransferFromReproFlakeTests": "243",
            "RQTwoWithoutOverlapKevRawOverFloor": "+0.159", "RQTwoWithoutOverlapKevRawOverLengthK": "1",
            "RQTwoLimitTests": "941", "RQTwoLimitRepositories": "135", "RQTwoLimitRepositoriesOneCategory": "127",
            "RQTwoLimitNIOTopProject": "100", "RQTwoLimitNIOTests": "105", "RQTwoLimitNIOTopProjectShare": "95",
            "RQTwoLimitODTopProject": "85", "RQTwoLimitODTests": "123", "RQTwoLimitODTopProjectShare": "69",
            "RQTwoLimitTDTests": "36", "RQTwoLimitTDJira": "36", "RQTwoLimitOverlapTests": "618",
            "RQTwoLimitWithoutOverlapTests": "323", "RQTwoResamplesComputed": "1,000",
            "RQTwoResamplesAFifteen": "10,000"}
    for name, v in want.items():
        assert tex[name] == v, name
    assert "RQTwoClefRawFlakeBenchOverFloorK" not in tex        # hosted models answer once: no k/3
    assert "RQTwoFlakyLensRawFlakeBench" in tex                 # FlakyLens focal on FlakeBench (FL release)
    assert "RQTwoLengthRawFlakeBenchOverLength" not in tex


def _cell(point, lo, hi, k=None):
    return {"point": point, "lo": lo, "hi": hi, "k": k}


def test_cell_formats_and_k():
    out = {}
    W.rq2_cell(out, "X", "t/0", _cell(0.1234, 0.05, 0.2, k=2), True)
    W.rq2_cell(out, "Y", "t/1", _cell(0.5, 0.4, 0.6), False)
    W.rq2_cell(out, "Z", "t/2", None, True)
    assert {k: e["value"] for k, e in out.items()} == {"X": "+0.123", "XLo": "+0.050", "XHi": "+0.200", "XK": "2",
                                                       "Y": "0.500", "YLo": "0.400", "YHi": "0.600"}
    assert out["XLo"]["key"] == "t/0/lo" and out["XK"]["key"] == "t/0/k"


def test_floors_must_agree():
    row = lambda f1, margin: {"flakebench": {"macro_f1": {"point": f1}, "minus_floor": {"point": margin}},
                              "idodtd": None, "four_way": None}
    assert W.rq2_floors([row(0.5, 0.3), row(0.4, 0.2)]) == pytest.approx({"flakebench": 0.2})
    with pytest.raises(SystemExit):
        W.rq2_floors([row(0.5, 0.3), row(0.4, 0.1)])


def test_unknown_names_and_mixed_counts_stop():
    r = _rq2()
    bad = json.loads(json.dumps(r))
    bad["table"][0]["model"] = "Unknown model"
    with pytest.raises(SystemExit):
        W.rq2_macros(bad)
    bad = json.loads(json.dumps(r))
    bad["transfer"][0]["n"] += 1
    with pytest.raises(SystemExit):
        W.rq2_macros(bad)
    assert W.rq2_macros(r).keys() == {k for k in _saved()[0] if k.startswith("RQTwo")}
