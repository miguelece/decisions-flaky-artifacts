"""Weighted macro-F1 bank, the drawn floor, paired margins and the share of margin lost, on toy data."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest
from sklearn.metrics import f1_score

from src.eval.bootstrap import paired_bootstrap, project_resamples

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("writeup_statistics", ROOT / "scripts" / "writeup_statistics.py")
writeup_statistics = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(writeup_statistics)


def _toy(seed=0, n=80):
    rng = np.random.default_rng(seed)
    y = rng.integers(0, 4, n)
    keep = rng.random(n) < 0.8
    preds = rng.integers(1, 4, (3, n))
    groups = np.array([f"p{i % 9}" for i in range(n)])
    return y, keep, preds, groups


def _sk(pred, y, keep, cats, idx=None):
    idx = np.arange(len(y)) if idx is None else idx
    idx = idx[keep[idx]]
    return f1_score(y[idx], pred[idx], labels=cats, average="macro", zero_division=0)


def test_bank_matches_sklearn_with_duplicated_tests():
    y, keep, preds, groups = _toy()
    cats = [1, 2, 3]
    bank = writeup_statistics.F1Bank(preds, y, keep, cats)
    np.testing.assert_allclose(bank.macro(np.ones(len(y))), [_sk(p, y, keep, cats) for p in preds])
    for idx in list(project_resamples(groups, n_resamples=5, seed=1)):
        w = np.bincount(idx, minlength=len(y)).astype(float)
        np.testing.assert_allclose(bank.macro(w), [_sk(p, y, keep, cats, idx) for p in preds])


def test_bank_counts_an_absent_category_as_zero():
    y = np.array([1, 1, 2, 2])
    pred = np.array([[1, 1, 2, 2]])
    bank = writeup_statistics.F1Bank(pred, y, np.ones(4, bool), [1, 2, 3])
    assert bank.macro(np.ones(4))[0] == pytest.approx(2 / 3)


def test_bank_caches_by_weight_object_only():
    y, keep, preds, _ = _toy()
    bank = writeup_statistics.F1Bank(preds, y, keep, [1, 2, 3])
    w = np.ones(len(y))
    assert bank.macro(w) is bank.macro(w)
    w2 = w.copy()
    w2[:10] = 0
    assert not np.allclose(bank.macro(w2), bank.macro(w))


def test_drawn_floor_matches_f4_prior_draws():
    rng = np.random.default_rng(2)
    n = 60
    y = rng.integers(0, 4, n)
    y[:3] = [1, 2, 3]
    panel = writeup_statistics.per_category.Panel("toy", ["non-flaky", "a", "b", "c"], [1, 2, 3],
                                                  [f"t{i}" for i in range(n)], y,
                       np.tile([1, 2], n // 2), np.array([f"p{i % 7}" for i in range(n)]),
                       {1: np.array([5.0, 3.0, 2.0]), 2: np.array([1.0, 4.0, 4.0])})
    draws = writeup_statistics.drawn_predictions(panel, n_draws=50)
    assert (draws[:, ~panel.flaky] == -1).all()
    floor = writeup_statistics.F1Bank(draws, panel.y, panel.flaky, panel.cats).macro(np.ones(n)).mean()
    drawn = writeup_statistics.per_category.prior_draws(panel, n_draws=50)["drawn_macro_f1"]["mean"]
    assert floor == pytest.approx(drawn)


def test_arm_margin_matches_paired_bootstrap():
    y, keep, preds, groups = _toy(seed=3)
    cats = [0, 1, 2, 3]
    ref = np.full((1, len(y)), 0)
    arm = writeup_statistics.Arm({"a": preds[0]}, writeup_statistics.F1Bank(ref, y, keep, cats), y, keep, cats)
    writeup_statistics.run_arms([arm], groups, len(y))
    got = arm.summary(len(y))
    want = paired_bootstrap(lambda i: _sk(preds[0], y, keep, cats, i), lambda i: _sk(ref[0], y, keep, cats, i), groups)
    assert got["margin"]["point"] == pytest.approx(want["point"])
    assert got["margin"]["lo"] == pytest.approx(want["lo"])
    assert got["margin"]["hi"] == pytest.approx(want["hi"])
    assert got["k_ahead"] == int(want["lo"] > 0)


def test_arm_seed_mean_and_k():
    y, keep, preds, groups = _toy(seed=4)
    cats = [1, 2, 3]
    ref = writeup_statistics.F1Bank(np.full((1, len(y)), 1), y, keep, cats)
    arm = writeup_statistics.Arm({42: preds[0], 43: preds[1], 44: preds[2]}, ref,
                y, keep, cats)
    writeup_statistics.run_arms([arm], groups, len(y))
    got = arm.summary(len(y))
    assert got["value"]["point"] == pytest.approx(np.mean([_sk(p, y, keep, cats) for p in preds]))
    assert got["k_ahead"] == sum(v["lo"] > 0 for v in got["per_seed_margin"].values())
    assert got["sd"] == pytest.approx(np.std([_sk(p, y, keep, cats) for p in preds], ddof=1))


def test_share_lost_pairs_and_drops_nonpositive_flakebench_margins():
    fb = [0.4, 0.2, -0.1, 0.0]
    rf = [0.08, 0.1, 0.3, 0.05]
    pair = np.array([1, 0, 2, 3])                     # rf[pair] = [0.1, 0.08, 0.3, 0.05]
    out = writeup_statistics.margin_share_lost(fb, rf, 0.4, 0.1, pair)
    assert out["share_lost"]["point"] == pytest.approx(0.75)
    assert out["share_lost"]["dropped"] == 2
    kept = [1 - 0.1 / 0.4, 1 - 0.08 / 0.2]            # 0.75, 0.6: not symmetric about 0.5, so rf/fb is caught
    assert out["share_lost"]["lo"] == pytest.approx(np.quantile(kept, 0.025))
    assert out["share_lost"]["hi"] == pytest.approx(np.quantile(kept, 0.975))
    assert out["difference"]["point"] == pytest.approx(0.3)
    assert out["difference"]["hi"] == pytest.approx(np.quantile([0.3, 0.12, -0.4, -0.05], 0.975))


def test_ranks_descending_and_skip_missing():
    assert writeup_statistics.ranks({"a": 0.3, "b": None, "c": 0.5}) == {"c": 1, "a": 2}
