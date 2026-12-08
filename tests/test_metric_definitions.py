"""Metric definitions: Brier skill against each test fold's own shares, the identity that links it to the training-share
reference and keeps a paired difference's sign, the validation-fixed MCC cut and the budget MCC, the prevalence
criterion, every file:line the definitions note cites, and the saved report's consistency and wording."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest
from sklearn.metrics import matthews_corrcoef

from src.eval.metrics import brier_multiclass, brier_skill_score

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("metric_definitions", ROOT / "scripts" / "metric_definitions.py")
metric_definitions = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(metric_definitions)


def _toy(n=400, k=4, seed=0):
    rng = np.random.default_rng(seed)
    fold = rng.integers(1, 5, n)
    y = np.where(fold == 1, rng.choice(k, n, p=[.7, .1, .1, .1]), rng.choice(k, n, p=[.4, .3, .2, .1]))
    P = rng.dirichlet(np.ones(k), n)
    return y, fold, P


def test_own_share_rows_are_each_folds_shares_among_the_rows():
    y = np.array([0, 0, 1, 1, 1, 2])
    fold = np.array([1, 1, 1, 2, 2, 2])
    ref = metric_definitions.own_share_rows(y, fold, np.array([0, 1, 2, 3, 3, 5]), 3)   # a resample with a repeat
    assert np.allclose(ref[:3], [2 / 3, 1 / 3, 0])
    assert np.allclose(ref[3:], [0, 2 / 3, 1 / 3])


def test_rule_skill_follows_the_identity_with_the_training_reference():
    y, fold, P = _toy()
    train = {f: np.array([.25, .25, .25, .25]) + 0.05 * (f - 2.5) * np.array([1, -1, 0, 0]) for f in range(1, 5)}
    rows = np.stack([train[f] for f in fold])
    idx = np.arange(len(y))
    old = metric_definitions.mc_skill(y, fold, 4, rows)(P, idx)
    new = metric_definitions.mc_skill(y, fold, 4)(P, idx)
    R = brier_multiclass(rows, y) / brier_multiclass(metric_definitions.own_share_rows(y, fold, idx, 4), y)
    assert R > 1 and np.isclose(new, 1 - (1 - old) * R)


def test_rule_skill_on_one_fold_is_the_sets_own_rate():
    rng = np.random.default_rng(1)
    y, p = rng.integers(0, 2, 300), rng.random(300)
    assert np.isclose(metric_definitions.binary_skill_rule(y, np.ones(300, int))(p, np.arange(300)), brier_skill_score(p, y))


def test_a_shared_reference_keeps_a_paired_difference_s_sign():
    y, fold, P = _toy(seed=2)
    Q = np.random.default_rng(3).dirichlet(np.ones(4), len(y))
    rows = np.stack([np.full(4, .25)] * len(y))
    rng = np.random.default_rng(4)
    for _ in range(50):
        idx = rng.integers(0, len(y), len(y))
        d_old = metric_definitions.mc_skill(y, fold, 4, rows)(P, idx) - metric_definitions.mc_skill(y, fold, 4, rows)(Q, idx)
        d_new = metric_definitions.mc_skill(y, fold, 4)(P, idx) - metric_definitions.mc_skill(y, fold, 4)(Q, idx)
        assert np.sign(d_old) == np.sign(d_new)


def test_best_cut_takes_the_highest_cut_among_ties_and_needs_both_classes():
    s = np.array([.9, .8, .7, .6, .5, .4])
    y = np.array([1, 1, 0, 1, 0, 0])
    cut, m = metric_definitions.best_cut(s, y)
    flags = s >= cut
    assert np.isclose(m, matthews_corrcoef(y, flags))
    assert all(matthews_corrcoef(y, s >= c) <= m + 1e-12 for c in s)
    assert cut == .8                                         # .8 and .6 tie at 0.707: the higher cut wins
    assert metric_definitions.best_cut(s, np.ones(6, int)) == (None, None)


def test_mcc_counts_matches_sklearn():
    rng = np.random.default_rng(5)
    for _ in range(20):
        y, f = rng.integers(0, 2, 200).astype(bool), rng.integers(0, 2, 200).astype(bool)
        assert np.isclose(metric_definitions.mcc_counts(*metric_definitions.confusion(f, y)), matthews_corrcoef(y, f))


def test_threshold_mcc_reads_only_the_validation_scores():
    rng = np.random.default_rng(6)
    fold = np.repeat([1, 2], 50)
    y, s = rng.integers(0, 2, 100), rng.random(100)
    vs = {k: rng.random(40) for k in (1, 2)}
    vy = {k: rng.integers(0, 2, 40) for k in (1, 2)}
    a = metric_definitions.threshold_mcc(s, y, fold, vs, vy)
    b = metric_definitions.threshold_mcc(s, 1 - y, fold, vs, vy)
    assert a["cuts"] == b["cuts"] and a["cuts"][1] == metric_definitions.best_cut(vs[1], vy[1])[0]


class _Usefulness:
    """`usefulness.py`'s Budget, loaded once."""
    Budget = metric_definitions._module("usefulness").Budget


def test_budget_confusion_without_ties_is_the_top_k():
    rng = np.random.default_rng(7)
    s, y = rng.random(200), rng.integers(0, 2, 200)
    top = np.zeros(200, bool)
    top[np.argsort(-s)[:10]] = True
    assert np.allclose(metric_definitions.budget_confusion(_Usefulness, s, y), metric_definitions.confusion(top, y))
    # Fold 1 outscores fold 2 and only fold 2 has flaky tests: the pooled top 10 finds none, each fold's top 5 finds 5.
    fold = np.repeat([1, 2], 100)
    s2 = np.where(fold == 1, 1 + s, s)
    y2 = ((fold == 2) & (s >= np.sort(s[fold == 2])[-5])).astype(int)
    per = np.zeros(200, bool)
    for k in (1, 2):
        m = np.flatnonzero(fold == k)
        per[m[np.argsort(-s2[m])[:5]]] = True
    assert np.allclose(metric_definitions.budget_confusion(_Usefulness, s2, y2, fold), metric_definitions.confusion(per, y2))
    assert metric_definitions.budget_confusion(_Usefulness, s2, y2)[0] == 0 and metric_definitions.budget_confusion(_Usefulness, s2, y2, fold)[0] == 5


def test_robustness_needs_every_seed_above_zero_at_every_share():
    cell = lambda lo: {"methods": {"cal": {"brier_skill_rule": {"mean": lo + .01, "lo": lo, "hi": lo + .02}}}}
    per = {"42": {"0.03": cell(.01), "0.5": cell(.02)}, "43": {"0.03": cell(.01), "0.5": cell(-.01)}}
    r = metric_definitions.robustness(per, [0.03, 0.5], "cal")
    assert r["at_share"] == {"0.03": True, "0.5": False} and not r["robust"] and r["shares_robust"] == ["0.03"]


def test_every_cited_line_still_holds_its_text():
    for what, path, line, text, _ in metric_definitions.DEFINITIONS:
        lines = (ROOT / path).read_text(encoding="utf-8").splitlines()
        assert text in lines[line - 1], (what, path, line)


def test_saved_report_is_consistent():
    if not (metric_definitions.OUT / "metric_definitions.json").exists():
        pytest.skip("metric definitions report not run")
    r = json.loads((metric_definitions.OUT / "metric_definitions.json").read_text(encoding="utf-8"))
    assert set(r["parts"]) == set(metric_definitions.PARTS)
    b = json.loads((metric_definitions.OUT / "brier.json").read_text(encoding="utf-8"))
    assert b["checked_against_published"] and r["brier"]["sign_flips"] == 0
    p = json.loads((metric_definitions.OUT / "prevalence.json").read_text(encoding="utf-8"))
    assert p["checked_against_published"]
