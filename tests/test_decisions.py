"""The decision analysis: selective labelling, risk-coverage points and expected cost, checked by hand."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("decisions", ROOT / "scripts" / "decisions.py")
decisions = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(decisions)


def test_selective_labels_at_one_half():
    conf, correct = decisions.selective(np.array([0.9, 0.2, 0.6, 0.05]), np.array([1, 1, 0, 0]))
    assert conf.tolist() == pytest.approx([0.9, 0.8, 0.6, 0.95])
    assert correct.tolist() == [1, 0, 0, 1]


def test_curve_by_hand():
    # confidence order: 0.95 (right), 0.9 (right), 0.8 (wrong), 0.6 (wrong) -> risks 0, 0, 1/3, 1/2
    c = decisions.curve(np.array([0.9, 0.2, 0.6, 0.05]), np.array([1, 1, 0, 0]), points=5)
    assert c["coverage"] == [0.0, 0.25, 0.5, 0.75, 1.0]
    assert c["risk"] == pytest.approx([0.0, 0.0, 0.0, 1 / 3, 0.5])


def test_expected_cost_by_hand():
    # threshold 10/11 = 0.909: tests 0 and 1 are labelled flaky; test 1 is not flaky (a missed real failure, 10);
    # test 2 is flaky but labelled non-flaky (one unnecessary review, 1); test 3 costs nothing.
    p, y = np.array([0.95, 0.92, 0.5, 0.1]), np.array([1, 0, 1, 0])
    c = decisions.expected_cost(p, y, 10)
    assert c["cost_per_1000"] == pytest.approx(1000 * 11 / 4)
    assert c["review_all_per_1000"] == pytest.approx(500)
    assert (c["n_labelled_flaky"], c["missed_real_failures"]) == (2, 1)
    assert decisions.expected_cost(p, y, 50)["n_labelled_flaky"] == 0                   # nothing above 50/51 = 0.980
    assert decisions.expected_cost(p, y, 50)["cost_per_1000"] == pytest.approx(500)     # = review everything


def test_decision_metrics_prefers_a_better_ranking():
    rng = np.random.default_rng(0)
    y = (rng.random(2000) < 0.1).astype(int)
    groups = np.repeat(np.arange(100), 20)
    good = np.clip(0.05 + 0.85 * y + rng.normal(0, 0.05, 2000), 0, 1)
    noise = rng.random(2000) * 0.4
    m = decisions.decision_metrics(good, y, groups, noise)
    assert m["aurc"] < 0.01 and m["aurc_minus_length"]["hi"] < 0
    assert m["coverage_at_0.01"] > 0.95 and m["risk_full_coverage"] < 0.01
