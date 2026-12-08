"""Write-up A33: the labeller's label list read from source (comments dropped), E9's matching rule per row, the
scored/outside/none classes, Holm, the category table on hand-built rows, the check against E9's saved mapping, and
the saved report's consistency and wording."""
import importlib.util
import json
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


A33 = _load("flakyfix_labels")
OUT = ROOT / "results" / "flakyfix_labels"


def test_tool_categories_skip_commented_rules():
    src = ("    if x:\n        label += 'reset_variable' + ','\n"
           "    if y:\n        label += 'reorder_data' + ',' # label += 'expand_select' + ','\n"
           "    # label += 'old_rule' + ','\n    if label == '':\n        label = 'misc'\n")
    assert A33.tool_categories(src) == ["misc", "reorder_data", "reset_variable"]


def cats(s):
    return sorted({c.strip() for c in str(s).split(",") if c.strip()})


def test_classify_follows_e9s_rule():
    ff = pd.DataFrame({"class_name": ["A", "B", "C", "D", "E"], "test_name": ["a", "b", "c", "d", "e"],
                       "Auto_labels": ["x", "y,z", "x", "z", "y"]})
    flaky = {("A", "a"): [("p1", "t1"), ("p2", "t2")],        # project picks t1
             ("B", "b"): [("p3", "t3"), ("p3", "t4")],        # no snapshot project, one IDoFT project: both
             ("D", "d"): [("p4", "t5"), ("p5", "t6")],        # snapshot project disagrees with both
             ("E", "e"): [("p6", "t7")]}
    snap = {("A", "a"): {"p1"}, ("D", "d"): {"p9"}, ("E", "e"): {"p6"}}
    rows = A33.classify(ff, flaky, snap, cats)
    assert [(r[3], r[4]) for r in rows] == [("project", ["t1"]), ("name only", ["t3", "t4"]),
                                           ("no IDoFT flaky row", []), ("project disagrees", []), ("project", ["t7"])]
    assert rows[1][2] == ["y", "z"]
    scored = {"t1", "t4"}
    assert [A33.group_of(r, scored) for r in rows] == ["scored", "scored", "no IDoFT flaky row", "no IDoFT flaky row",
                                                       "outside the scored set"]


def test_holm():
    assert A33.holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])
    assert A33.holm([0.5, 0.9]) == pytest.approx([1.0, 1.0])


def test_category_table_counts_each_category_of_a_row():
    from scipy.stats import fisher_exact
    rows = [("A", "a", ["x", "y"], "project", ["t1"]), ("B", "b", ["x"], "project", ["t2"]),
            ("C", "c", ["y"], "no IDoFT flaky row", []), ("D", "d", ["y"], "project", ["t9"])]
    groups = ["scored", "scored", "no IDoFT flaky row", "outside the scored set"]
    t = {r["category"]: r for r in A33.category_table(rows, groups)}
    assert (t["x"]["scored"], t["x"]["rest"], t["y"]["scored"], t["y"]["rest"]) == (2, 0, 1, 2)
    assert t["y"]["scored_share"] == 0.5 and t["y"]["rest_share"] == 1.0 and t["y"]["diff"] == -0.5
    assert t["x"]["p"] == pytest.approx(fisher_exact([[2, 0], [0, 2]])[1])
    assert t["y"]["p"] == pytest.approx(fisher_exact([[1, 1], [2, 0]])[1])
    assert [t["x"]["p_holm"], t["y"]["p_holm"]] == pytest.approx(A33.holm([t["x"]["p"], t["y"]["p"]]))


def test_check_against_e9_flags_each_mismatch():
    rows = [("A", "a", ["x"], "project", ["t1"]), ("B", "b", ["x"], "project", ["t2"]),
            ("C", "c", ["x"], "no IDoFT flaky row", [])]
    groups = ["scored", "outside the scored set", "no IDoFT flaky row"]
    e9 = {"match": {"project": 2, "no IDoFT flaky row": 1}, "matched_not_scored": ["t2"]}
    assert A33.check_e9(rows, groups, e9, {"t1"}) == []
    assert [b[0] for b in A33.check_e9(rows, groups, {**e9, "match": {"project": 3}}, {"t1"})] == ["match counts"]
    assert "scored tests" in [b[0] for b in A33.check_e9(rows, groups, e9, {"t1", "t5"})]
    assert [b[0] for b in A33.check_e9(rows, groups, {**e9, "matched_not_scored": []}, {"t1"})] == ["outside the scored set"]


def test_saved_report_is_consistent():
    r = json.loads((OUT / "flakyfix_labels.json").read_text(encoding="utf-8"))
    md = (OUT / "flakyfix_labels.md").read_text(encoding="utf-8")
    assert r["rows"] == 562 and sum(r["groups"].values()) == 562 and r["scored_tests"] == 438
    assert r["groups"]["no IDoFT flaky row"] == r["match"]["no IDoFT flaky row"] == 102
    assert len(r["paper_categories"]) == 13 and r["found_not_in_paper"] == ["sleep"] and len(r["labels_found"]) == 14
    assert "expand_select" not in r["tool_categories"] and set(r["paper_categories"]) <= set(r["tool_categories"])
    n_scored, n_rest = r["groups"]["scored"], r["rows"] - r["groups"]["scored"]
    for t in r["table"]:
        assert t["scored"] == r["labels_found_scored"].get(t["category"], 0)
        assert t["scored"] + t["rest"] == r["labels_found"][t["category"]]
        assert t["scored_share"] == pytest.approx(t["scored"] / n_scored) and t["rest_share"] == pytest.approx(t["rest"] / n_rest)
        assert t["p"] <= t["p_holm"] <= 1.0 and f"`{t['category']}`" in md
    assert "Label origin" in md and "98.5%" in md and "Proposed wording for E9" in md
    for path in (OUT / "flakyfix_labels.md", OUT / "flakyfix_labels.json"):
        text = path.read_text(encoding="utf-8")
        for word in ("issue", "T4", "A22"):
            assert word not in text, (path.name, word)
