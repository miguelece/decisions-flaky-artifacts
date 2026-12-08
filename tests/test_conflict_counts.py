"""Follow-up L1-L4 (the project decisions of 2026-11-24): the set algebra and the three L2 options on hand-built
labels, F1's both-label and 15 rules on hand-built records, the L4 reader, the checks, and the saved report."""
import importlib.util
import json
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


L = _load("conflict_counts")
SAVED = json.loads((L.OUT / "conflict_counts.json").read_text(encoding="utf-8"))


def test_overlaps_and_pairwise():
    sets = {"a": {1, 2, 3}, "b": {3, 4}, "c": {3, 5, 1}}
    assert L.overlaps(sets) == {"a only": 1, "a & c only": 1, "all": 1, "b only": 1, "c only": 1}
    assert L.pairwise(sets) == {"a & b": 1, "a & c": 2, "b & c": 1}
    assert sum(L.overlaps(sets).values()) == len(set().union(*sets.values()))


def test_three_options_on_hand_built_labels():
    labels = {"p1": 1, "p2": 0, "q1": 0, "q2": 1, "x": 0, "y": 0, "z": 1}
    pairs = [["p1", "p2"], ["q1", "q2"]]
    got = L.options(labels, pairs, {"x", "p2"})                     # p2 is both in a pair and relabelled
    assert got["all"] == {"tests": 7, "flaky": 3}
    assert got["drop_pairs"] == {"tests": 3, "flaky": 1, "removed": 4, "flaky_change": -2}
    assert got["drop_conflicts"] == {"tests": 2, "flaky": 1, "removed": 5, "flaky_change": -2}
    # pairs -> p1 (flaky), q1 (flaky); x relabelled; p2 is gone with its pair
    assert got["flaky_wins"] == {"tests": 5, "flaky": 4, "removed": 2, "flaky_change": 1}


def test_f1_rules_on_hand_built_records():
    rec = lambda t, lab: {"test_id": t, "label_binary": lab}
    fb = [rec("f1", 0), rec("f2", 1), rec("f3", 0), rec("f4", 0), rec("e", 0), rec("e2", 1)]
    texts = {"f1": "A", "f2": "A", "f3": "B", "f4": "C", "e": "", "e2": "", "r1": "B", "r2": "A", "r3": "Z",
             "r4": ""}
    assert L.both_label_pairs(fb, texts) == [["f1", "f2"]]           # empty texts never pair
    rf = [rec("r1", 1), rec("r2", 1), rec("r3", 1), rec("r4", 1)]
    rf_ids, fb_ids = L.rf_nonflaky_fb(rf, fb, texts)
    assert rf_ids == ["r1"] and fb_ids == {"f3"}                     # r2's copies are mixed, r3 has none


def test_l4_reader():
    src = 'ROOT = Path(__file__).resolve().parents[1]\nCUES = [   # broadened after a hand read of 74 tests\n]\ndef cues(x):\n'
    got = L.l4(src, "| a | b |\n| --- | --- |\ntext\n")
    assert got["comment_on_origin"] and not got["cites_a_published_source"] and got["table"] == ["| a | b |",
                                                                                                    "| --- | --- |"]
    assert L.l4("# Luo et al. 2014\nCUES = [\n]\ndef cues(x):\n", "")["cites_a_published_source"]


def test_checks_catch_a_wrong_size():
    if not L.F1_COUNTS.exists():
        pytest.skip("reads an unpublished input (the per-problem counts)")
    l1, l2, l3 = SAVED["l1"], SAVED["l2"], SAVED["l3"]
    f1 = json.loads(L.F1_COUNTS.read_text(encoding="utf-8"))
    a16 = json.loads(L.A16_JSON.read_text(encoding="utf-8"))
    f4 = json.loads(L.F4_JSON.read_text(encoding="utf-8"))
    assert L.checks(l1, l2, l3, f1, a16, f4) == []
    bad = json.loads(json.dumps(l1))
    bad["sizes"]["idoft_flaky"] = 125
    assert L.checks(bad, l2, l3, f1, a16, f4) == ["idoft_flaky: 125 != 126"]
    bad3 = json.loads(json.dumps(l3))
    bad3["FlakeBench"]["train"]["1"]["time"] += 1
    got = L.checks(l1, l2, bad3, f1, a16, f4)
    assert "A16 fold 1" in got[0] and "F4 FlakeBench time fold 1" in got


def test_saved_report():
    l1, fb, idf = SAVED["l1"], SAVED["l2"]["flakebench"], SAVED["l2"]["idoft"]
    assert l1["union"] == 189 and sum(l1["regions"].values()) == 189
    assert fb["all"]["tests"] - fb["drop_pairs"]["tests"] == 94
    assert idf["overlap"] == 0 and idf["after"]["tests"] == idf["scored"]["tests"] - idf["pair_tests_scored"] - 4
    assert not SAVED["l4"]["cites_a_published_source"]
    md = (L.OUT / "conflict_counts.md").read_text(encoding="utf-8")
    assert md == L.render(SAVED)
    assert not [w for w in L.BARRED if w in md + json.dumps(SAVED, ensure_ascii=False)]
