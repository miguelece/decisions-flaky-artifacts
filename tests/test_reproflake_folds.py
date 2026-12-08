"""ReproFlake's category-balanced project-disjoint folds (synthetic records; the rebuild check reads the
extracted tests and the frozen file, and skips without them)."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

from src.data.folds import FOLDS_DIR, _category_cost, assign_category_folds, choose_category_validation, load_folds

ROOT = Path(__file__).resolve().parents[1]


def _load():
    spec = importlib.util.spec_from_file_location("reproflake_folds", ROOT / "scripts" / "reproflake_folds.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


rf_folds = _load()


def test_assign_category_folds_spreads_each_category():
    # 8 clusters of a rare category B (2 each) among 16 clusters of A: every fold should get B.
    sizes = {f"a{i}": (10, 10, 0) for i in range(16)}
    sizes.update({f"b{i}": (2, 0, 2) for i in range(8)})
    fold = assign_category_folds(sizes, seed=1, n_folds=4)
    b = np.bincount([fold[f"b{i}"] for i in range(8)], minlength=5)[1:]
    a = np.bincount([fold[f"a{i}"] for i in range(16)], minlength=5)[1:]
    assert list(b) == [2, 2, 2, 2] and list(a) == [4, 4, 4, 4]
    assert assign_category_folds(sizes, seed=1, n_folds=4) == fold


def test_category_cost_sees_category_skew_at_equal_sizes():
    targets = np.array([10.0, 5.0, 5.0])
    assert _category_cost(np.array([[10, 5, 5], [10, 5, 5]], float), targets) == 0
    assert _category_cost(np.array([[10, 10, 0], [10, 0, 10]], float), targets) > 0
    # a category with no tests (target 0) is ignored: only fold 2's missing category 1 counts, (0/10 - 1)^2
    assert _category_cost(np.array([[10, 10, 0], [10, 0, 10]], float), np.array([10.0, 10.0, 0.0])) == 1.0


def test_choose_category_validation_keeps_dominant_clusters_in_training():
    # `big` holds 50 of category 2's 60 tests. At a 50% share, big plus three `a` clusters matches the pool's
    # category mix best (distance 0.26 against 0.30 for `a` clusters alone), so only the guard keeps it out.
    sizes = {"big": (50, 0, 50), **{f"a{i}": (10, 9, 1) for i in range(10)}}
    chosen, tv, frac = choose_category_validation(sizes, list(sizes), seed=3, val_share=0.5)
    assert "big" not in chosen
    assert set(chosen) <= {f"a{i}" for i in range(10)}
    chosen, _, _ = choose_category_validation(sizes, list(sizes), seed=3, val_share=0.5, max_category_share=1.0)
    assert "big" in chosen                                     # without the guard the search takes it


def _recs():
    recs, i = [], 0
    for p in range(12):
        for cat in ("ID", "ID", "ID", "OD" if p % 3 == 0 else "ID", "TD" if p % 4 == 0 else "ID"):
            recs.append({"test_id": f"r{i:03d}", "project": f"o/p{p}", "category": cat, "raw_code": f"void t{i}() {{}}"})
            i += 1
    recs.append({**recs[0], "test_id": "r999"})                  # duplicate of r000 (same project, same category)
    recs.append({**recs[1], "test_id": "r998", "category": "TD"})  # r001's code in its project, another category
    return recs


def test_build_is_project_disjoint_and_complete():
    recs = _recs()
    texts = {r["test_id"]: r["raw_code"] for r in recs}
    texts["r999"] = texts["r000"]
    texts["r998"] = texts["r001"]
    content = rf_folds.build(recs, texts)
    assert content["dropped_duplicates"] == {"r999": "r000"}
    assert content["conflicting_groups"] == [["r001", "r998"]]
    fold_of = content["fold_of"]
    assert set(fold_of) == {r["test_id"] for r in recs} - {"r999"}
    proj = {r["test_id"]: r["project"] for r in recs}
    for p in {r["project"] for r in recs}:
        assert len({fold_of[t] for t in fold_of if proj[t] == p}) == 1
    for s in content["splits"]:
        k = str(s["fold"])
        val = set(content["validation"][k])
        assert all(fold_of[t] != s["fold"] for t in val)
        assert not ({proj[t] for t in val} & set(s["test_projects"]))
        assert s["test"] + s["val"] + s["train"] == len(fold_of)
        assert s["val"] > 0
        assert abs(s["val_fraction_of_training"] - s["val"] / (s["val"] + s["train"])) < 1e-9


def test_rebuilding_from_the_extracted_tests_reproduces_the_frozen_file():
    """`build` on today's code and the extracted tests gives the frozen file exactly (in memory)."""
    if not rf_folds.TESTS.exists() or not (FOLDS_DIR / "reproflake.json").exists():
        pytest.skip("extracted ReproFlake tests or the frozen fold file not present")
    assert rf_folds._content() == load_folds("reproflake")
