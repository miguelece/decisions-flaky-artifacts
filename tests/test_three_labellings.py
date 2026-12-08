"""Follow-up L9 and L10 (project decisions of 2026-11-24): the three labellings on a hand-built panel, the per-cell record
and its checks, the RQ2 arm's panel copy and verdict changes, the ‡ marks in the RQ2 table, and the saved outputs."""
import importlib.util
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


L9 = _load("three_labellings")
L9R = _load("rq2_conflicts")
W = _load("final_rq2")


def test_three_labellings_by_hand():
    ids = ["p1", "p2", "i1", "i2", "r1", "x", "z"]
    y = [1, 0, 0, 0, 0, 0, 1]                          # p1/p2 a pair; i1 IDoFT-flaky and in no pair; r1 the 15's
    sets = {"both_label": {"p1", "p2"}, "idoft_flaky": {"p2", "i1"}, "reproflake": {"r1"}}
    got = L9.labellings(ids, y, sets, [["p1", "p2"]], {"r1"})
    yy, m = got["published"]
    assert list(yy) == y and list(m) == [1] * 7
    yy, m = got["flaky_wins"]
    assert list(m) == [1, 0, 1, 1, 1, 1, 1]            # the pair's non-flaky twin is merged away
    assert list(yy * m) == [1, 0, 1, 0, 1, 0, 1]       # i1 and r1 relabelled flaky
    yy, m = got["conflicts_left_out"]
    assert list(yy) == y and list(m) == [0, 0, 0, 1, 0, 1, 1]


def test_per_cell_and_checks():
    def row(lab, fam, rest, verdict, point=0.1):
        return {"key": ["L9", lab, fam, *rest], "point": point, "new": {"lo": 0.0, "hi": 0.2},
                "final": {"verdict": verdict, "stable": True}}
    rows = [row("published", "detection", ["Length-only", "M", "auprc_fold"], "ahead"),
            row("flaky_wins", "detection", ["Length-only", "M", "auprc_fold"], "level"),
            row("conflicts_left_out", "detection", ["Length-only", "M", "auprc_fold"], "ahead"),
            row("published", "3b", ["M", "CodeBERT CE", "auprc_fold"], "level"),
            row("flaky_wins", "3b", ["M", "CodeBERT CE", "auprc_fold"], "level"),
            row("conflicts_left_out", "3b", ["M", "CodeBERT CE", "auprc_fold"], "level")]
    cells = L9.per_cell(rows)
    det = next(c for c in cells if c["family"] == "detection")
    assert det["differs"] and det["changed_by"] == ["flaky_wins"]
    assert not next(c for c in cells if c["family"] == "3b")["differs"]
    ref = lambda key, verdict: {"key": key, "point": 0.1, "new": {"lo": 0.0, "hi": 0.2},
                                "final": {"verdict": verdict}}
    l8 = {"rows": [ref(["budget_seeds", "Length-only", "M", "raw", "auprc_fold"], "ahead"),
                   ref(["L8", "flakebench", "without", "Length-only", "M", "raw", "auprc_fold"], "ahead")]}
    rq1 = {"rows": [ref(["RQ1", "flakebench", "3b", "M", "CodeBERT CE", "auprc_fold"], "level")]}
    assert L9.checks(rows, l8, rq1, {}, {"a25": {}}) == []
    l8["rows"][1]["final"]["verdict"] = "level"
    assert L9.checks(rows, l8, rq1, {}, {"a25": {}}) != []
    assert L9.checks(rows, l8, rq1, {"K": {"published": 0.1}}, {"a25": {"K | all": {"rule": 0.2}}})[-1].startswith(
        "Brier K")


def test_rq2_arm_panel_and_changes():
    panel = SimpleNamespace(ids=["a", "b", "c"], flaky=np.array([True, True, False]), y=np.array([1, 2, 0]))
    p = L9R.arm_panel(panel, {"b"})
    assert list(p.flaky) == [True, False, False] and list(panel.flaky) == [True, True, False]
    rows = [{"key": ["L9", arm, "S1", "FlakeBench", "M", "raw", "margin"], "point": 0.1, "new": {"lo": lo, "hi": 0.2},
             "final": {"verdict": v, "stable": True}} for arm, lo, v in (("published", 0.01, "ahead"),
                                                                        ("conflicts_left_out", -0.01, "level"))]
    ch = L9R.changes(rows)
    assert len(ch) == 1 and ch[0]["differs"] and ch[0]["key"] == ["S1", "FlakeBench", "M", "raw", "margin"]


def test_rq2_table_marks():
    table = [{"model": "M", "method": "raw", "flakebench": {"minus_floor": {"point": 0.1, "lo": 0.0, "hi": 0.2,
                                                                          "verdict": "ahead"},
                                                          "minus_length": {"point": 0.1, "lo": 0.0, "hi": 0.2,
                                                                           "verdict": "ahead"}}},
             {"model": "N", "method": "bcts", "flakebench": None}]
    l9r = {"cells": [{"key": ["S1", "FlakeBench", "M", "raw", "margin"], "differs": True},
                     {"key": ["W3", "FlakeBench", "M", "raw", "minus_length"], "differs": False}]}
    assert W.mark_labellings(table, l9r) == [["M", "raw", "minus_floor"]]
    assert W.md_cell(table[0]["flakebench"]["minus_floor"], True).endswith("‡")
    assert W.tex_cell(table[0]["flakebench"]["minus_floor"], True).endswith(r"$^\ddagger$")
    assert not W.md_cell(table[0]["flakebench"]["minus_length"], True).endswith("‡")


@pytest.mark.skipif(not (L9.OUT / "three_labellings.json").exists(), reason="not run yet")
def test_saved_l9():
    r = json.loads((L9.OUT / "three_labellings.json").read_text(encoding="utf-8"))
    assert r["category_changes"] == 0 and r["sizes"]["flaky_wins"] == {"tests": 8163, "flaky": 359}
    assert r["sizes"]["conflicts_left_out"]["tests"] == 8033
    for c in r["cells"]:
        v = {lab: c["labellings"][lab]["verdict"] for lab in L9.LABELLINGS}
        assert c["differs"] == (len(set(v.values())) > 1)
    md = (L9.OUT / "three_labellings.md").read_text(encoding="utf-8")
    assert md == L9.render(r) and not [w for w in L9.BARRED if w in md + json.dumps(r)]


@pytest.mark.skipif(not (L9R.OUT / "rq2_conflicts.json").exists(), reason="not run yet")
def test_saved_l9_rq2():
    r = json.loads((L9R.OUT / "rq2_conflicts.json").read_text(encoding="utf-8"))
    assert r["left_out_flaky"] == 47 and r["flaky"] == 276
    md = (L9R.OUT / "rq2_conflicts.md").read_text(encoding="utf-8")
    assert md == L9R.render(r) and not [w for w in L9R.BARRED if w in md + json.dumps(r)]
