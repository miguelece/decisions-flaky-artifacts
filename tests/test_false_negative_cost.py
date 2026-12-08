"""Follow-up L5: the extended cost model on hand-built tests (saving, the sorted counts, the best threshold,
the break-even with d), the checks against A6 and the monotone check, and the saved report."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


L5 = _load("false_negative_cost")
SAVED = json.loads((L5.OUT / "false_negative_cost.json").read_text(encoding="utf-8"))
Y = np.array([1, 1, 0, 0, 0, 1])
P = np.array([0.9, 0.6, 0.7, 0.2, 0.1, 0.05])
W = np.ones(6)


def test_rule_and_saving_by_hand():
    assert L5.rule(10, 0) == 10 / 11 and L5.rule(10, 5) == 10 / 16
    flag = P > 0.5                                   # TP 2, FP 1, FN 1 of 6
    assert abs(L5.saving(flag, Y, W, 10, 0) - 1000 * (2 - 10) / 6) < 1e-9
    assert abs(L5.saving(flag, Y, W, 10, 5) - 1000 * (2 - 10 - 5) / 6) < 1e-9
    both = L5.saving(flag, Y, np.vstack([W, 2 * W]), 1, 1)       # a matrix of weights: one saving per row
    assert np.allclose(both, [1000 * (2 - 1 - 1) / 6] * 2)


def test_counts_at_match_direct_flags():
    w = np.array([1.0, 2.0, 0.5, 1.0, 3.0, 1.5])
    th = np.array([0.0, 0.05, 0.1, 0.5, 0.65, 0.9, 0.95])
    tp, fp, fn = L5.counts_at(P, Y, w, th)
    for i, t in enumerate(th):
        f = P > t
        assert abs(tp[i] - 1000 * np.sum(w * (f & (Y == 1))) / w.sum()) < 1e-9
        assert abs(fp[i] - 1000 * np.sum(w * (f & (Y == 0))) / w.sum()) < 1e-9
        assert abs(fn[i] - 1000 * np.sum(w * (~f & (Y == 1))) / w.sum()) < 1e-9


def test_best_threshold():
    t, s = L5.best_threshold([P], Y, W, 1, 0, np.array([0.0, 0.5, 0.65, 0.8]))
    assert t == 0.5 and abs(s - 1000 / 6) < 1e-9     # 0.5 (2 - 1) and 0.8 (1 - 0) tie; the first is kept
    t, s = L5.best_threshold([P], Y, W, 100, 0, np.array([0.0, 0.5, 0.8]))
    assert t == 0.8 and abs(s - 1000 / 6) < 1e-9     # only the 0.9 flaky test flagged
    t, s = L5.best_threshold([P], Y, W, 100, 5, np.array([0.0, 0.5, 0.8]))
    assert t == 0.8 and abs(s - 1000 * (1 - 5 * 2) / 6) < 1e-9   # two flaky tests missed at d = 5
    t, s = L5.best_threshold([np.array([0.9, 0.9, 0.95, 0.95, 0.95, 0.9])], Y, W, 100, 0, np.array([0.0, 0.5]))
    assert t is None and s == 0.0                    # every threshold flags a real failure: flag nothing


def test_break_even_with_d():
    grid = np.array([1.0, 2.0, 4.0, 8.0])
    # one flaky at 0.9, one real failure at 0.6: rule C/(C+1+d); d = 0 flags both at C=1 (0.5): 1 - 1 = 0 -> loss
    y, w = np.array([1, 0]), np.ones(2)
    assert L5.break_even([np.array([0.9, 0.6])], y, w, 0, grid) is None
    assert L5.break_even([np.array([0.9, 0.2])], y, w, 0, grid) == 8.0   # 0.9 > C/(C+1) up to C = 8
    assert L5.break_even([np.array([0.9, 0.2])], y, w, 5, grid) is None   # C/(C+6) = 1/7 at C = 1 flags the 0.2
    assert L5.break_even([np.array([0.9, 0.1])], y, w, 5, grid) == 8.0   # 8/14 still flags only the 0.9
    assert L5.break_even([np.array([0.9, 0.2, 0.1])], np.array([1, 0, 1]), np.ones(3), 5, grid) is None
    # a missed flaky test (0.05) costs d = 1 and cancels the one found: 1 - 0 - 1 = 0 at C = 1, so no run
    assert L5.break_even([np.array([0.9, 0.2, 0.05])], np.array([1, 0, 1]), np.ones(3), 1, grid) is None
    assert L5.break_even([np.array([0.9, 0.2, 0.05])], np.array([1, 0, 1]), np.ones(3), 0, grid) == 8.0


def test_checks():
    a6 = json.loads(L5.A6_JSON.read_text(encoding="utf-8"))
    assert L5.check_against_a6(SAVED, a6) == [] and L5.check_monotone(SAVED) == []
    bad = json.loads(json.dumps(SAVED))
    cell = bad["cells"]["0.25"]["Jev (six-way P(flaky))"]
    cell["d0"]["r10"]["saving"]["lo"] += 0.01
    cell["d5"]["r50"]["best_saving"] = cell["d1"]["r50"]["best_saving"] + 1
    assert any("r=10 saving" in b for b in L5.check_against_a6(bad, a6))
    assert any("best saving rises" in b for b in L5.check_monotone(bad))


def test_saved_report():
    assert SAVED["d"] == [0, 1, 5] and SAVED["ratios"] == [10, 50] and len(SAVED["shares"]) == 5
    for per in SAVED["cells"].values():
        assert set(per) == set(L5.MODELS)
    md = (L5.OUT / "false_negative_cost.md").read_text(encoding="utf-8")
    assert md == L5.render(SAVED)
    assert not [w for w in L5.BARRED if w in md + json.dumps(SAVED)]
