"""Weighted AUPRC, per-category statistics and the seed-mean bootstrap on hand-built panels."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest
from sklearn.metrics import average_precision_score, f1_score

from src.eval.metrics import flaky_only_macro_f1, macro_f1, per_category_auprc

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("per_category", ROOT / "scripts" / "per_category.py")
per_category = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(per_category)

LABELS = ["non-flaky", "a", "b", "c"]


def _panel(seed=0, n=60, all_flaky=False):
    rng = np.random.default_rng(seed)
    lo = 1 if all_flaky else 0
    y = rng.integers(lo, 4, n)
    y[:3] = [1, 2, 3]                                   # every category present
    fold = np.tile([1, 2], n // 2)
    groups = np.array([f"p{i % 7}" for i in range(n)])
    counts = {1: np.array([5.0, 3.0, 2.0]), 2: np.array([1.0, 4.0, 4.0])}
    labels = LABELS[1:] if all_flaky else LABELS
    yy = y - 1 if all_flaky else y
    cats = [0, 1, 2] if all_flaky else [1, 2, 3]
    return per_category.Panel("toy", labels, cats, [f"t{i}" for i in range(n)], yy, fold, groups, counts)


def _probs(panel, seed=1):
    rng = np.random.default_rng(seed)
    P = rng.dirichlet(np.ones(len(panel.labels)), len(panel.ids))
    return np.round(P, 1) + 1e-9 * np.arange(len(panel.labels))   # many ties within a column


def test_ranking_matches_sklearn_with_ties_and_weights():
    rng = np.random.default_rng(3)
    s = np.round(rng.random(200), 1)
    pos = (rng.random(200) < 0.3).astype(float)
    r = per_category.Ranking(s)
    assert r.ap(pos, np.ones(200)) == pytest.approx(average_precision_score(pos, s))
    w = rng.integers(0, 4, 200).astype(float)
    dup = np.repeat(np.arange(200), w.astype(int))
    assert r.ap(pos, w) == pytest.approx(average_precision_score(pos[dup], s[dup]))
    assert r.ap(np.zeros(200), np.ones(200)) is None
    assert r.ap(pos, w * pos) is None                              # no negative with weight


def test_stats_match_the_metrics_library():
    panel = _panel()
    P = _probs(panel)
    st = per_category.Scorer(panel, P).stats(np.ones(len(panel.ids)))
    y_lab = np.array([panel.labels[v] for v in panel.y], dtype=object)
    lib = per_category_auprc(P, y_lab, LABELS)
    for c in ("a", "b", "c"):
        assert st[f"{c}|auprc"] == pytest.approx(lib["per_category"][c]["auprc"])
        folds = [average_precision_score((y_lab == c)[panel.fold == k], P[panel.fold == k, LABELS.index(c)])
                 for k in (1, 2)]
        assert st[f"{c}|auprc_fold_mean"] == pytest.approx(np.mean(folds))
        fl = y_lab != "non-flaky"
        assert st[f"{c}|auprc_flaky_only"] == pytest.approx(
            average_precision_score((y_lab == c)[fl], P[fl, LABELS.index(c)]))
    assert st["mean_auprc"] == pytest.approx(lib["mean"])
    assert st["macro_f1"] == pytest.approx(flaky_only_macro_f1(P, y_lab, LABELS)["pooled"])
    fl = panel.flaky
    pred = np.array([1, 2, 3])[P[fl][:, 1:].argmax(1)]
    for c, name in zip((1, 2, 3), ("a", "b", "c")):
        tp = np.sum((pred == c) & (panel.y[fl] == c))
        assert st[f"{name}|precision"] == pytest.approx(tp / np.sum(pred == c))
        assert st[f"{name}|recall"] == pytest.approx(tp / np.sum(panel.y[fl] == c))


def test_all_flaky_panel_macro_f1_and_no_flaky_only_auprc():
    panel = _panel(all_flaky=True)
    P = _probs(panel)
    st = per_category.Scorer(panel, P).stats(np.ones(len(panel.ids)))
    assert st["macro_f1"] == pytest.approx(macro_f1(panel.y, P.argmax(1), [0, 1, 2])["pooled"])
    assert not any(k.endswith("auprc_flaky_only") for k in st)


def test_macro_f1_counts_an_absent_category_as_zero_like_sklearn():
    panel = _panel(all_flaky=True)
    P = _probs(panel)
    w = (panel.y != 2).astype(float) * 2.0                         # category "c" not drawn
    st = per_category.Scorer(panel, P).stats(w)
    keep = np.repeat(np.arange(len(w)), w.astype(int))
    expected = f1_score(panel.y[keep], P.argmax(1)[keep], labels=[0, 1, 2], average="macro", zero_division=0)
    assert st["macro_f1"] == pytest.approx(expected)
    assert st["c|f1"] is None and st["c|recall"] is None and st["c|precision"] is None   # predicted, but no positive


def test_secondary_macro_f1_matches_week6_three_way():
    """ReproFlake's ID/OD/TD macro-F1: argmax over the other categories on their tests (reproflake_scores.f1_three)."""
    panel = _panel(all_flaky=True)
    panel.secondary_exclude = 2
    P = _probs(panel)
    st = per_category.Scorer(panel, P).stats(np.ones(len(panel.ids)))
    keep = panel.y != 2
    y_lab = np.array(panel.labels, dtype=object)[panel.y]
    expected = flaky_only_macro_f1(P[keep], y_lab[keep], panel.labels, nonflaky="c")["pooled"]
    assert st["macro_f1_secondary"] == pytest.approx(expected)
    assert st["mean_auprc_secondary"] == pytest.approx(np.mean([st["a|auprc"], st["b|auprc"]]))
    floors = per_category.prior_draws(panel, n_draws=50, exclude=2)
    assert set(floors["majority"]) == {"a", "b"}


def test_flags_from_facts():
    f = {"n": 105, "top_project_share": 100 / 105, "top_project_n": 100, "top_project": "q",
         "per_fold": {1: 100, 2: 0, 3: 1, 4: 4}, "train_per_fold": {1: 5, 2: 105, 3: 104, 4: 101},
         "val_per_fold": {1: 0, 2: 3, 3: 2, 4: 0}}
    keep = per_category.flags(per_category.Panel("x", ["a"], [0], ["t"], [0], [1], ["p"], {}, fix_absent=True), f)
    assert keep[0].startswith("95% one project (100 of 105, q)")
    assert keep[1] == "test fold 1 holds 100 of 105 after training on 5"
    assert keep[2].startswith("no validation test in folds 1, 4 (104 of its 105 tests are tested there): BCTS keeps")
    unfixed = per_category.flags(per_category.Panel("x", ["a"], [0], ["t"], [0], [1], ["p"], {}, fix_absent=False), f)
    assert "drives its probability to about 0" in unfixed[2]


def test_fix_absent_keeps_an_absent_class_alive():
    rng = np.random.default_rng(0)
    labels = ["non-flaky", "a", "b"]
    panel = per_category.Panel("toy", labels, [1, 2], [f"t{i}" for i in range(40)], rng.integers(0, 3, 40),
                     np.repeat([1, 2, 3, 4], 10), [f"p{i}" for i in range(40)], {})
    by_id = {f"t{i}": {"category": labels[panel.y[i]]} for i in range(40)}
    val_ids = {k: [f"v{k}_{j}" for j in range(30)] for k in range(1, 5)}
    for k in range(1, 5):
        for j, t in enumerate(val_ids[k]):
            by_id[t] = {"category": labels[j % 2]}               # class "b" never in validation
    folds = {"validation": {str(k): v for k, v in val_ids.items()}}
    zval = {k: {t: rng.normal(size=3) for t in val_ids[k]} for k in range(1, 5)}
    ztest = {k: {f"t{i}": rng.normal(size=3) for i in range((k - 1) * 10, k * 10)} for k in range(1, 5)}
    P = per_category.fix_absent_probs(panel, by_id, folds, zval, ztest)
    assert P.shape == (40, 3) and np.allclose(P.sum(1), 1) and P[:, 2].min() > 1e-3


def test_bootstrap_point_is_the_seed_mean_and_identical_seeds_have_no_spread():
    panel = _panel()
    P1, P2 = _probs(panel, 1), _probs(panel, 2)
    resamples = list(per_category.project_resamples(panel.groups, 50, 7))
    out = per_category.bootstrap(panel, {42: P1, 43: P2}, resamples)
    ones = np.ones(len(panel.ids))
    a, b = per_category.Scorer(panel, P1).stats(ones), per_category.Scorer(panel, P2).stats(ones)
    assert out["a|auprc"]["point"] == pytest.approx((a["a|auprc"] + b["a|auprc"]) / 2)
    assert out["a|auprc"]["per_seed"] == {"42": a["a|auprc"], "43": b["a|auprc"]}
    same = per_category.bootstrap(panel, {42: P1, 43: P1}, resamples)
    assert same["macro_f1"]["sd"] == 0.0 and same["macro_f1"]["lo"] <= same["macro_f1"]["point"] <= same["macro_f1"]["hi"]
    single = per_category.bootstrap(panel, {"zero-shot": P1}, resamples)
    assert single["macro_f1"]["sd"] is None and single["macro_f1"]["point"] == pytest.approx(a["macro_f1"])


def test_prior_draws_majority_and_drawn_shares():
    panel = _panel(all_flaky=True)
    fl = panel.prior = per_category.prior_draws(panel, n_draws=400, seed=1)
    fold, y = panel.fold, panel.y
    majority = np.where(fold == 1, 0, 1)                           # fold 1 -> cat 0 (5 of 10), fold 2 -> cat 1 (tie 4/4: first)
    for c, name in enumerate(panel.labels):
        tp, npred, npos = np.sum((majority == c) & (y == c)), np.sum(majority == c), np.sum(y == c)
        assert fl["majority"][name]["recall"] == pytest.approx(tp / npos)
        assert fl["majority"][name]["precision"] == pytest.approx(tp / npred if npred else 0.0)
    expected_recall_a = np.mean(np.where(y[y == 0] >= 0, np.where(fold[y == 0] == 1, 0.5, 1 / 9), 0))
    assert fl["drawn"]["a"]["recall"]["mean"] == pytest.approx(expected_recall_a, abs=0.05)


def test_category_facts_and_alignment():
    panel = _panel()
    f = per_category.category_facts(panel)
    m = panel.y == 1
    assert f["a"]["n"] == m.sum() and f["a"]["per_fold"] == {1: int((m & (panel.fold == 1)).sum()),
                                                            2: int((m & (panel.fold == 2)).sum())}
    assert f["a"]["train_per_fold"] == {1: 5, 2: 1}
    P = _probs(panel)
    ids = panel.ids[::-1]
    assert np.allclose(per_category.aligned(panel, ids, P[::-1]), P)
    with pytest.raises(ValueError):
        per_category.aligned(panel, ids[1:], P[1:])
    assert f["a"]["base_rate_fold_mean"] == pytest.approx(np.mean([(m & (panel.fold == k)).sum() / (panel.fold == k).sum()
                                                                   for k in (1, 2)]))
