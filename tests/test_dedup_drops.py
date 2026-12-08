"""Drop reasons on hand-built records (texts stand in for model input)."""
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("dedup_drops", ROOT / "scripts" / "dedup_drops.py")
dedup_drops = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dedup_drops)


def _rec(i, raw, flaky, project="p", cls="T", method=None):
    return {"test_id": f"t-{i}", "project": project, "class_name": cls, "method_name": method or f"m{i}",
            "raw_code": raw, "label_binary": flaky}


def _case():
    records = [_rec(0, "// only a comment", 0),
               _rec(1, "void a() { x(); }", 1),
               _rec(2, "void a() { x(); }", 1),                       # raw duplicate of 1
               _rec(3, "void a() {  x(); } // note", 1, method="m1"),  # equal only after model input; same test as 1
               _rec(4, "void b() { y(); }", 0, project="P"),
               _rec(5, "void b() { y(); }", 1),                       # conflicting label: both kept
               _rec(6, "void c() { z(); }", 0)]
    texts = {"t-0": "", "t-1": "A", "t-2": "A", "t-3": "A", "t-4": "B", "t-5": "B", "t-6": "C"}
    return records, texts


def test_attribute_assigns_first_reason():
    rows, dropped = dedup_drops.attribute(*_case())
    assert dropped == {"t-2": "t-1", "t-3": "t-1"}
    got = {r["test_id"]: (r["reason"], r["same_test"]) for r in rows}
    assert got == {"t-0": ("empty after model_input", False),
                   "t-2": ("exact raw duplicate", False),
                   "t-3": ("duplicate only after model_input", True)}


def test_raw_duplicate_of_a_dropped_row_still_counts_as_raw():
    records = [_rec(0, "void a() {x();}", 1), _rec(1, "void a() { x(); }", 1), _rec(2, "void a() { x(); }", 1)]
    rows, _ = dedup_drops.attribute(records, {"t-0": "A", "t-1": "A", "t-2": "A"})
    assert [r["reason"] for r in rows] == ["duplicate only after model_input", "exact raw duplicate"]


def test_same_test_needs_a_known_class():
    records = [_rec(0, "a", 1, cls=None, method="m"), _rec(1, "b", 1, cls=None, method="m")]
    rows, _ = dedup_drops.attribute(records, {"t-0": "A", "t-1": "A"})
    assert rows[0]["same_test"] is False


def test_table_sums_by_reason_and_label():
    rows, _ = dedup_drops.attribute(*_case())
    t = dedup_drops.table(rows)
    assert t["total"] == {"flaky": 2, "non_flaky": 1, "same_test": 1}
    assert t["empty after model_input"] == {"flaky": 0, "non_flaky": 1, "same_test": 0}


def test_check_frozen_rejects_a_mismatch():
    rows, dropped = dedup_drops.attribute(*_case())
    good = {"excluded_empty": ["t-0"], "dropped_duplicates": {"t-2": "t-1", "t-3": "t-1"}}
    dedup_drops.check_frozen("x", rows, dropped, folds=good)
    with pytest.raises(AssertionError):
        dedup_drops.check_frozen("x", rows, dropped, folds={**good, "dropped_duplicates": {"t-2": "t-1"}})


def test_answer_compares_the_datasets():
    mostly_non = {"empty after model_input": {"flaky": 0, "non_flaky": 2, "same_test": 0},
                  "total": {"flaky": 1, "non_flaky": 5, "same_test": 0}}
    mostly_flaky = {"empty after model_input": {"flaky": 0, "non_flaky": 0, "same_test": 0},
                    "total": {"flaky": 4, "non_flaky": 1, "same_test": 0}}
    a = {"records": 10, "kept": 4, "table": mostly_non}
    b = {"records": 10, "kept": 5, "table": mostly_flaky}
    assert dedup_drops.answer({"a": a, "b": b}).startswith("**Different reasons:** a drops 6 rows, 1 flaky and 5 "
                                                          "non-flaky, 2 of them empty after model_input and 4 duplicates; b drops 5")
    assert dedup_drops.answer({"a": a, "c": a}).startswith("**Same reasons:**")


def test_render_has_one_table_per_dataset():
    rows, _ = dedup_drops.attribute(*_case())
    md = dedup_drops.render({"toy": {"records": 7, "kept": 4, "table": dedup_drops.table(rows)}})
    assert "## toy: 7 → 4 (3 dropped)" in md and "| **Total** | 2 | 1 | 3 | 1 |" in md
