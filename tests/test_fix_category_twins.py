"""Fix categories with fixed-twin false-positive rates: group statistics by hand, and the saved run against the
fix-category analysis's own means."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("fix_category_twins", ROOT / "scripts" / "fix_category_twins.py")
fix_category_twins = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(fix_category_twins)


def test_group_stats_by_hand():
    p = np.array([0.9, 0.8, 0.4, 0.6, 0.3])        # tests 0-2 flaky; twins: 0 -> 3, 1 -> 4; test 2 has none
    w = np.ones(5)
    s = fix_category_twins.group_stats(p, w, [0, 1, 2], {0: 3, 1: 4})
    assert s["mean_p"] == pytest.approx(0.7) and s["tpr"] == pytest.approx(2 / 3)
    assert s["twin_mean_p"] == pytest.approx(0.45) and s["twin_fpr"] == pytest.approx(0.5)
    assert s["pair_gap"] == pytest.approx(0.85 - 0.45)
    w2 = np.array([2.0, 0, 1, 2, 0])                # weights follow the resampled projects
    assert fix_category_twins.group_stats(p, w2, [0, 1, 2], {0: 3, 1: 4})["twin_fpr"] == pytest.approx(1.0)


def test_saved_run_matches_fix_categories():
    out = ROOT / "results/fix_category_twins/fix_category_twins.json"
    if not out.exists():
        pytest.skip("fix_category_twins.py not run")
    twins = json.loads(out.read_text(encoding="utf-8"))
    fix_categories = json.loads((ROOT / "results/fix_categories/fix_categories.json").read_text(encoding="utf-8"))["models"]
    for run, name in fix_category_twins.NAMES.items():
        for g in ("change_assertion", "reset_variable"):
            assert twins["models"][name]["rows"][g]["mean_p"]["point"] == pytest.approx(fix_categories[run]["mean"][g]["platt"], abs=1e-9)
            assert twins["models"][name]["rows"][g]["tpr"]["point"] == pytest.approx(fix_categories[run]["mean"][g]["platt_ge_half"], abs=1e-9)
        assert twins["groups"]["change_assertion"]["n"] == 132
