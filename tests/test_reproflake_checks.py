"""ReproFlake's duplicate rule, repository keys and the surface-feature probe fitter (no data files)."""
import importlib.util
from pathlib import Path

import numpy as np

from src.data.folds import deduplicate

ROOT = Path(__file__).resolve().parents[1]


def _load():
    spec = importlib.util.spec_from_file_location("reproflake_checks", ROOT / "scripts" / "reproflake_checks.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


rf_checks = _load()


def _rec(tid, cat, project="o/p"):
    return {"test_id": tid, "category": cat, "project": project}


def test_dedup_uses_the_category():
    recs = [_rec("r1", "ID"), _rec("r0", "ID"), _rec("r2", "OD"), _rec("r3", "NIO")]
    texts = {"r0": "a", "r1": "a", "r2": "b", "r3": "b"}
    kept, dropped, conflicting = rf_checks.dedup(recs, texts)
    assert dropped == {"r1": "r0"}
    assert conflicting == [["r2", "r3"]]
    assert [r["test_id"] for r in kept] == ["r0", "r2", "r3"]


def test_deduplicate_default_label_unchanged():
    recs = [{"test_id": "a", "label_binary": 1}, {"test_id": "b", "label_binary": 1}]
    assert deduplicate(recs, {"a": "x", "b": "x"})[1] == {"b": "a"}


def test_rf_repo_key_matches_overlap_keys():
    assert rf_checks.rf_repo_key({"project": "Apache/Hadoop"}) == "hadoop"
    assert rf_checks.repo_key({"dataset": "flakebench", "project": "apache_hadoop"}) == "hadoop"
    assert rf_checks.repo_key({"dataset": "idoft", "project": "hadoop"}) == "hadoop"


def test_loo_project_gives_absent_class_zero_and_rows_sum_to_one():
    rng = np.random.default_rng(0)
    y = np.array([0] * 6 + [1] * 6 + [2] * 3)
    groups = np.array(["a", "b", "c"] * 4 + ["d"] * 3)        # class 2 lives in project d only
    X = rng.normal(size=(len(y), 2)) + y[:, None]
    P = rf_checks.loo_project(X, y, groups, 4)
    assert np.allclose(P.sum(1), 1)
    assert np.all(P[groups == "d", 2] == 0)                    # never seen in training when d is held out
    assert np.all(P[:, 3] == 0)


def test_within_project_permutation_keeps_each_projects_labels():
    y = np.array([0, 0, 1, 2, 2, 2, 3])
    groups = np.array(["a", "a", "a", "b", "b", "c", "c"])
    for seed in range(20):
        yp = rf_checks.within_project_permutation(y, groups, np.random.default_rng(seed))
        for g in "abc":
            assert sorted(yp[groups == g]) == sorted(y[groups == g])
    moved = [rf_checks.within_project_permutation(y, groups, np.random.default_rng(s)) for s in range(20)]
    assert any((m[:3] != y[:3]).any() for m in moved)            # it does shuffle inside a mixed project


def test_ovr_auprc_perfect_and_undefined():
    y = np.array([0, 0, 1, 1])
    P = np.array([[1, 0], [1, 0], [0, 1], [0, 1]], float)
    assert rf_checks.ovr_auprc(P, y, 3) == [1.0, 1.0, None]
