"""Review budgets with ties, top-k accuracy and floors on hand-built data."""
import importlib.util
import itertools
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("usefulness", ROOT / "scripts" / "usefulness.py")
usefulness = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(usefulness)


def _expected_found(score, y, n):
    """Mean flaky count in the first n of every order that sorts by score descending (ties permuted)."""
    groups = [np.nonzero(score == v)[0] for v in sorted(set(score), reverse=True)]
    totals = []
    for perms in itertools.product(*[itertools.permutations(g) for g in groups]):
        order = np.concatenate([np.array(p, int) for p in perms])
        totals.append(y[order[:n]].sum())
    return np.mean(totals)


def test_budget_counts_ties_fractionally():
    score = np.array([0.9, 0.5, 0.5, 0.5, 0.2, 0.2])
    y = np.array([1, 1, 0, 0, 1, 0], float)
    b = usefulness.Budget(score)
    for frac, n in ((1 / 6, 1), (2 / 6, 2), (3 / 6, 3), (5 / 6, 5)):
        found, reviewed = b.found(y, np.ones(6), frac)
        assert reviewed == pytest.approx(n)
        assert found == pytest.approx(_expected_found(score, y, n))


def test_budget_weights_equal_duplication_and_no_ties_is_exact():
    rng = np.random.default_rng(0)
    score, y = rng.random(50), (rng.random(50) < 0.3).astype(float)
    b = usefulness.Budget(score)
    top = np.argsort(-score)[:10]
    assert b.found(y, np.ones(50), 0.2)[0] == pytest.approx(y[top].sum())
    w = rng.integers(0, 3, 50).astype(float)
    dup = np.repeat(np.arange(50), w.astype(int))
    bd = usefulness.Budget(score[dup])
    assert b.found(y, w, 0.1)[0] == pytest.approx(bd.found(y[dup], np.ones(len(dup)), 0.1)[0])


def test_detection_stats_relations():
    rng = np.random.default_rng(1)
    score, y = rng.random(200), (rng.random(200) < 0.2).astype(float)
    st = usefulness.detection_stats(usefulness.Budget(score), usefulness.per_category.Ranking(score), y, np.ones(200))
    top = np.argsort(-score)[:10]
    assert st["top5|precision"] == pytest.approx(y[top].mean())
    assert st["top5|per_100_reviewed"] == pytest.approx(100 * y[top].mean())
    assert st["top5|recall"] == pytest.approx(y[top].sum() / y.sum())
    assert st["top1|reviewed"] == pytest.approx(2.0)
    assert 0 < st["auprc"] < 1
    rv = usefulness.detection_stats(usefulness.Budget(score), usefulness.per_category.Ranking(score), y, np.ones(200),
                                    usefulness.Budget(-score))
    low = np.argsort(score)[:10]
    assert rv["bottom5|nonflaky_per_100_reviewed"] == pytest.approx(100 * (1 - y[low]).mean())
    assert rv["bottom5|nonflaky_recall"] == pytest.approx((1 - y[low]).sum() / (1 - y).sum())
    assert not any(k.startswith("bottom") for k in st)
    fold = np.repeat([1, 2], 100)
    pf = usefulness.detection_stats(usefulness.Budget(score), usefulness.per_category.Ranking(score), y, np.ones(200),
                                    fold=fold)
    found = sum(y[np.nonzero(fold == k)[0][np.argsort(-score[fold == k])[:5]]].sum() for k in (1, 2))
    assert pf["top5_pf|per_100_reviewed"] == pytest.approx(100 * found / 10)
    assert pf["top5|per_100_reviewed"] == pytest.approx(st["top5|per_100_reviewed"])


def test_topk_stats_over_flaky_columns_with_expected_ties():
    P = np.array([[0.9, 0.05, 0.05, 0.0],      # non-flaky test: ignored
                  [0.0, 0.2, 0.5, 0.3],        # label 3: second -> top-2 only
                  [0.1, 0.3, 0.3, 0.3],        # label 2 tied with all three: 1/3 top-1, 2/3 top-2
                  [0.5, 0.1, 0.2, 0.2]])       # label 1: third -> miss
    y = np.array([0, 3, 2, 1])
    flaky = np.array([0, 1, 1, 1], float)
    st = usefulness.topk_stats(P, y, [1, 2, 3], flaky, np.ones(4))
    assert st == {"top1": pytest.approx((0 + 1 / 3 + 0) / 3), "top2": pytest.approx((1 + 2 / 3 + 0) / 3)}
    tied2 = np.array([[0.0, 0.6, 0.2, 0.2]])      # label 3 tied for second with 2: half a top-2 hit
    assert usefulness.topk_stats(tied2, np.array([3]), [1, 2, 3], np.ones(1), np.ones(1))["top2"] == pytest.approx(0.5)
    assert usefulness.topk_stats(P, y, [1, 2, 3], flaky, np.array([1, 0, 0, 0.0])) == {"top1": None, "top2": None}


def test_topk_floors_and_seed_bootstrap():
    panel = usefulness.per_category.Panel("toy", ["a", "b", "c"], [0, 1, 2], [f"t{i}" for i in range(6)],
                                          [0, 0, 1, 2, 1, 1],
                        [1, 1, 1, 2, 2, 2], ["p1", "p1", "p2", "p3", "p3", "p4"],
                        {1: np.array([5.0, 3.0, 2.0]), 2: np.array([1.0, 4.0, 4.0])})
    fl = usefulness.topk_floors(panel)
    assert fl["majority_top1"] == pytest.approx(np.mean([1, 1, 0, 0, 1, 1]))      # fold 1 -> a, fold 2 -> b
    assert fl["majority_top2"] == pytest.approx(np.mean([1, 1, 1, 1, 1, 1]))      # fold 1: a, b; fold 2: b, c
    assert fl["drawn_top1"] == pytest.approx(np.mean([0.5, 0.5, 0.3, 4 / 9, 4 / 9, 4 / 9]))
    fns = {42: lambda w: {"x": float(np.sum(w))}, 43: lambda w: {"x": float(np.sum(w)) + 2}}
    out = usefulness.seed_bootstrap(fns, 6, list(usefulness.project_resamples(panel.groups, 20, 1)))
    assert out["x"]["point"] == pytest.approx(7.0) and out["x"]["sd"] == pytest.approx(np.sqrt(2))
