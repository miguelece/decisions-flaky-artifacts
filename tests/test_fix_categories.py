"""`scripts/fix_categories.py`'s label parsing and mapping to IDoFT."""
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("fix_categories", ROOT / "scripts" / "fix_categories.py")
fix_categories = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fix_categories)


def test_auto_labels_split_into_sorted_categories_without_blanks():
    assert fix_categories.categories("change_condition,change_assertion") == ["change_assertion", "change_condition"]
    assert fix_categories.categories(" sleep , ") == ["sleep"]
    assert fix_categories.categories(float("nan")) == []


@pytest.mark.skipif(not fix_categories.LABELS.exists(), reason="FlakyFix archive not unpacked into data/raw/flakyfix/")
def test_every_mapped_row_is_an_idoft_flaky_row_with_the_same_class_method_and_an_agreeing_project():
    from src.data.datasets import load_idoft
    from src.data.folds import project_key
    idoft = {r["test_id"]: r for r in load_idoft()}
    snap = fix_categories.snapshot_projects()
    ff, rows, how = fix_categories.mapping()
    assert sum(how.values()) == len(ff)
    assert len({r["test_id"] for r in rows}) == len(rows)
    for r in rows:
        t = idoft[r["test_id"]]
        assert t["label_binary"] == 1 and (t["class_name"], t["method_name"]) == (r["class_name"], r["method_name"])
        if r["match"] == "project":
            assert project_key(t["project"]) in snap[(r["class_name"], r["method_name"])]
