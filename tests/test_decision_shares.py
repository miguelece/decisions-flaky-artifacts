"""Decision value at failure shares: prior shift, reweighting, cost and break-even by hand, precision against the
prior, and the saved run against the decision analysis at FlakeBench's own share."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("decision_shares", ROOT / "scripts" / "decision_shares.py")
decision_shares = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(decision_shares)


def test_shift_and_weights():
    assert decision_shares.shift(np.array([0.5]), 0.5, 0.2)[0] == pytest.approx(0.2)
    p = np.array([0.1, 0.9])
    assert np.allclose(decision_shares.shift(p, 0.3, 0.3), p)
    y = np.array([1, 0, 0, 0])
    w = decision_shares.weights(y, 0.25, 0.5)
    assert np.sum(w * y) / w.sum() == pytest.approx(0.5) and w.mean() == pytest.approx(1.0)


def test_cost_by_hand():
    p = np.array([0.99, 0.95, 0.2, 0.01])
    y = np.array([1, 0, 1, 0])
    w = np.ones(4)
    # C = 10: threshold 10/11; flags tests 0 and 1. Test 1 is non-flaky (cost 10); test 2 is flaky, unflagged (cost 1).
    model, review = decision_shares.cost(p, y, w, 10)
    assert model == pytest.approx(1000 * 11 / 4) and review == pytest.approx(500)
    assert decision_shares.saving(p, y, w, 10) == pytest.approx(500 - 2750)
    # C = 50: threshold 50/51 flags only test 0 (flaky): cost 1 for test 2 -> 250 per 1,000, saving 250.
    assert decision_shares.saving(p, y, w, 50) == pytest.approx(250)


def test_break_even_stops_at_the_first_loss():
    grid = [1, 2, 5, 10, 30, 50]
    assert decision_shares.first_loss(grid, [5, 3, 1, -2, 0.4, 0.1]) == 5.0       # the late positive stretch does not count
    assert decision_shares.first_loss(grid, [-1, 3, 3, 3, 3, 3]) is None             # no saving at C = 1
    assert decision_shares.first_loss(grid, [1] * 6) == 50.0
    # Through `saving`: test 1 (non-flaky, 0.95) is flagged until C/(C+1) >= 0.95, so C = 1 and 5 lose money.
    p, y = np.array([0.99, 0.95, 0.2, 0.01]), np.array([1, 0, 1, 0])
    assert decision_shares.break_even([p], y, np.ones(4), grid=np.array([1.0, 5, 50])) is None
    q, z = np.array([0.99, 0.6, 0.6, 0.01]), np.array([1, 1, 1, 0])
    # Flaky share 3/4: at C = 1 it flags all three flaky tests (saving 3 units -> 750); from C = 2 (threshold 2/3) it
    # flags only test 0 (saving 1 unit -> 250); at C = 100 nothing is flagged.
    assert decision_shares.break_even([q], z, np.ones(4), grid=np.array([1.0, 2, 100])) == 2.0


def test_precision_at_prior():
    assert decision_shares.precision_at(0.5, 0.1, 0.5) == pytest.approx(0.25 / 0.3)
    assert decision_shares.precision_at(0.0, 0.0, 0.5) is None


def test_saved_run_matches_the_decision_analysis_at_flakebench_share():
    out = ROOT / "results/decision_shares/decision_shares.json"
    if not out.exists():
        pytest.skip("decision shares not run")
    shares = json.loads(out.read_text(encoding="utf-8"))
    decisions = json.loads((ROOT / "results/decisions/decisions.json").read_text(encoding="utf-8"))
    src = shares["source_share"]
    assert src == pytest.approx(276 / 8210)
    # At the source share itself the shift and weights are the identity, so the saving here is the decision
    # analysis's review-all minus cost.
    row = decision_shares.weights(np.array([1, 0]), src, src)
    assert np.allclose(row, 1.0)
    for key, name in (("kev4b", "Kev-4B (binary head)"), ("clef", "Clef (six-way P(flaky))")):
        m = decisions["models"][key]
        per = [s[m["primary"]]["cost_10x"] for s in m["per_seed"].values()]
        want = np.mean([c["review_all_per_1000"] - c["cost_per_1000"] for c in per])
        got = shares["cost"]["0.034"][name]["10x"]["saving"]["point"]
        # The decision analysis is at the exact source share; the first share here is 3.4%, so the two agree to the
        # shift's size.
        assert got == pytest.approx(want, abs=1.0)
