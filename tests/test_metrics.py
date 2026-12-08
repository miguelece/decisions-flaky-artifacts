"""Metrics and bootstrap on hand-computed cases and synthetic predictors."""
import json
import math

import numpy as np
import pytest
from sklearn.metrics import roc_auc_score

from src.eval.bootstrap import cluster_bootstrap, paired_bootstrap, project_resamples
from src.eval.metrics import (aurc, bin_ids, binary_metrics, brier_decomposition, brier_multiclass,
                              brier_skill_score, category_prior_baselines, classwise_ece, coverage_at_risk, ece,
                              flaky_only_macro_f1, macro_f1, multiclass_metrics, nll, per_category_auprc,
                              reliability_table, report, risk_coverage)


# ---- hand-computed cases

def test_mcc_and_f1_by_hand():
    # TP 2, FN 1, FP 1, TN 4: MCC = (8 - 1) / sqrt(3 * 3 * 5 * 5) = 7/15; flaky F1 = 4/6.
    y = np.array([1, 1, 1, 0, 0, 0, 0, 0])
    p = np.array([0.9, 0.8, 0.2, 0.7, 0.1, 0.1, 0.1, 0.1])
    m = binary_metrics(p, y)
    assert m["mcc"] == pytest.approx(7 / 15)
    assert m["f1_flaky"] == pytest.approx(2 / 3)
    assert m["macro_f1"] == pytest.approx((2 / 3 + 0.8) / 2)    # non-flaky F1 = 2*4/(2*4+1+1) = 0.8


def test_equal_width_ece_by_hand():
    # Bin of 0.2 (2 tests, 1 positive): |0.5 - 0.2| = 0.3; bin of 0.9 (2 tests, 2 positive): 0.1.
    assert ece([0.2, 0.2, 0.9, 0.9], [1, 0, 1, 1]) == pytest.approx(0.5 * 0.3 + 0.5 * 0.1)


def test_equal_mass_bins_split_by_rank():
    ids = bin_ids(np.array([0.9, 0.1, 0.5, 0.3]), n_bins=2, scheme="mass")
    assert list(ids) == [1, 0, 1, 0]
    # Two bins of two: {0.1, 0.3} with labels {0, 1}: |0.5 - 0.2|; {0.5, 0.9} with {1, 1}: |1 - 0.7|.
    assert ece([0.9, 0.1, 0.5, 0.3], [1, 0, 1, 1], n_bins=2, scheme="mass") == pytest.approx(0.5 * 0.3 + 0.5 * 0.3)


def test_classwise_ece_is_mean_of_class_eces():
    p = np.array([0.2, 0.2, 0.9, 0.9])
    y = np.array([1, 0, 1, 1])
    expected = (ece(1 - p, y == 0) + ece(p, y == 1)) / 2
    assert classwise_ece(np.stack([1 - p, p], 1), y) == pytest.approx(expected)


def test_signed_gaps_by_hand():
    m = binary_metrics(np.array([0.9, 0.9, 0.1, 0.1]), np.array([1, 0, 0, 0]))
    assert m["signed_gap_flaky_class"] == pytest.approx(0.5 - 0.25)
    assert m["signed_gap_top_label"] == pytest.approx(0.9 - 0.75)     # confidence 0.9 each, 3 of 4 right


def test_brier_skill_score():
    y = np.array([1, 0, 0, 0])
    assert brier_skill_score(np.full(4, 0.25), y) == pytest.approx(0.0)      # the base-rate forecast
    assert brier_skill_score(y.astype(float), y) == pytest.approx(1.0)
    assert brier_skill_score(np.full(4, 0.5), y) == pytest.approx(1 - 0.25 / 0.1875)
    assert brier_skill_score(np.ones(3), np.ones(3)) is None                 # reference Brier is 0


def test_brier_decomposition_is_exact_with_one_forecast_per_bin():
    p = np.array([0.1] * 10 + [0.6] * 10)
    y = np.array([0] * 9 + [1] + [1] * 7 + [0] * 3)
    d = brier_decomposition(p, y)
    o = y.mean()
    assert d["uncertainty"] == pytest.approx(o * (1 - o))
    assert d["reliability"] == pytest.approx(0.5 * (0.1 - 0.1) ** 2 + 0.5 * (0.6 - 0.7) ** 2)
    assert d["resolution"] == pytest.approx(0.5 * (0.1 - o) ** 2 + 0.5 * (0.7 - o) ** 2)
    assert d["within_bin"] == pytest.approx(0.0, abs=1e-12)
    assert d["reliability"] - d["resolution"] + d["uncertainty"] == pytest.approx(np.mean((p - y) ** 2))


def test_multiclass_brier_is_twice_binary_for_two_classes():
    p = np.array([0.8, 0.3, 0.6])
    y = np.array([1, 0, 0])
    assert brier_multiclass(np.stack([1 - p, p], 1), y) == pytest.approx(2 * np.mean((p - y) ** 2))


def test_nll_clipping_keeps_hard_outputs_finite():
    assert math.isfinite(nll([0.0, 1.0], [1, 0]))
    assert nll([0.0], [1], eps=0.005) == pytest.approx(-math.log(0.005))


def test_risk_coverage_aurc_and_coverage_by_hand():
    conf = np.array([0.99, 0.95, 0.9, 0.8, 0.6])
    correct = np.array([1, 1, 0, 1, 0])
    assert list(risk_coverage(conf, correct)) == pytest.approx([0, 0, 1 / 3, 1 / 4, 2 / 5])
    assert aurc(conf, correct) == pytest.approx((0 + 0 + 1 / 3 + 1 / 4 + 2 / 5) / 5)
    assert coverage_at_risk(conf, correct, 0.01) == pytest.approx(2 / 5)
    assert coverage_at_risk(conf, correct, 0.25) == pytest.approx(4 / 5)
    assert coverage_at_risk(np.array([0.9]), np.array([0]), 0.05) == 0.0


def test_macro_f1_pooled_and_per_fold_differ():
    y = np.array([0, 1, 0, 1, 0, 0])
    pred = np.array([0, 1, 0, 0, 0, 0])
    folds = np.array([1, 1, 1, 2, 2, 2])
    m = macro_f1(y, pred, [0, 1], folds)
    assert m["per_fold"][1] == pytest.approx(1.0)
    assert m["per_fold"][2] == pytest.approx((0.8 + 0.0) / 2)            # fold 2: non-flaky F1 2*2/5, flaky 0
    assert m["per_fold_mean"] == pytest.approx(0.7)
    assert m["pooled"] == pytest.approx((8 / 9 + 2 / 3) / 2)


def test_reliability_table_flags_small_bins():
    rows = reliability_table(np.array([0.05] * 12 + [0.95] * 3), np.array([0] * 12 + [1] * 3))
    assert [(r["n"], r["small"]) for r in rows] == [(12, False), (3, True)]


def test_report_per_category_and_flaky_only():
    p = np.array([0.9, 0.4, 0.8, 0.1, 0.2, 0.3])
    y = np.array([1, 1, 1, 0, 0, 0])
    cat = np.array(["time", "time", "async wait", "non-flaky", "non-flaky", "non-flaky"])
    r = report(p, y, cat)
    assert r["flaky_only"]["auprc"] is None and r["flaky_only"]["mean_p_on_flaky"] == pytest.approx(0.7)
    assert set(r["per_category"]) == {"time", "async wait"}
    assert r["per_category"]["time"]["n"] == 5 and r["per_category"]["async wait"]["n_flaky"] == 1
    assert r["per_category"]["async wait"]["auprc"] == pytest.approx(1.0)


def test_multiclass_metrics_basic():
    labels = ["a", "b", "c"]
    probs = np.array([[0.7, 0.2, 0.1], [0.1, 0.8, 0.1], [0.3, 0.3, 0.4], [0.6, 0.3, 0.1]])
    m = multiclass_metrics(probs, ["a", "b", "c", "b"], labels, folds=[1, 1, 2, 2])
    assert m["accuracy"] == pytest.approx(0.75)
    assert m["per_category_f1"] == pytest.approx({"a": 2 / 3, "b": 2 / 3, "c": 1.0})
    assert m["macro_f1"]["pooled"] == pytest.approx((2 / 3 + 2 / 3 + 1) / 3)
    assert "per_category_auprc" not in m                     # no non-flaky label: the new metrics are skipped


# Category metrics: columns non-flaky, a, b. Test 2 is flaky (b) but its largest probability is non-flaky.
CAT_LABELS = ["non-flaky", "a", "b"]
CAT_PROBS = np.array([[0.05, 0.9, 0.05], [0.2, 0.2, 0.6], [0.6, 0.25, 0.15], [0.7, 0.1, 0.2]])
CAT_Y = ["a", "a", "b", "non-flaky"]


def test_per_category_auprc_by_hand():
    # a: P(a) ranks t0 (+), t2 (-), t1 (+), t3 (-): AP = (1 + 2/3) / 2 = 5/6. Scored against all other tests;
    # against non-flaky tests only (the earlier per-category blocks) t2 would drop out and AP would be 1.
    # b: P(b) ranks t1 (-), t3 (-), t2 (+): AP = 1/3.
    m = per_category_auprc(CAT_PROBS, CAT_Y, CAT_LABELS)
    assert m["per_category"]["a"] == pytest.approx({"auprc": 5 / 6, "base_rate": 0.5, "n_positive": 2})
    assert m["per_category"]["b"] == pytest.approx({"auprc": 1 / 3, "base_rate": 0.25, "n_positive": 1})
    assert m["mean"] == pytest.approx((5 / 6 + 1 / 3) / 2)


def test_flaky_only_macro_f1_by_hand():
    # Flaky tests t0-t2, argmax over a and b only: a, b, a against a, a, b.
    # a: TP 1, FP 1, FN 1 -> F1 1/2; b: TP 0 -> F1 0; macro 1/4. (An argmax over all six would call t2 non-flaky.)
    m = flaky_only_macro_f1(CAT_PROBS, CAT_Y, CAT_LABELS, folds=[1, 1, 2, 2])
    assert m["pooled"] == pytest.approx(0.25)
    # Fold 1: t0, t1 predicted a, b against a, a: a F1 2/3, b 0 -> 1/3. Fold 2: t2 predicted a against b -> 0.
    assert m["per_fold"] == pytest.approx({1: 1 / 3, 2: 0.0})
    mm = multiclass_metrics(CAT_PROBS, CAT_Y, CAT_LABELS)
    assert mm["flaky_only_macro_f1"]["pooled"] == pytest.approx(0.25)
    assert mm["per_category_auprc"]["mean"] == pytest.approx((5 / 6 + 1 / 3) / 2)


def test_category_prior_baselines_by_hand():
    # Training flaky shares a 3/4, b 1/4. Majority "a" on test a, a, b: a F1 = 2*2/(2*2+1) = 4/5, b F1 0 -> 2/5.
    b = category_prior_baselines(CAT_Y[:3], ["a", "a", "a", "b", "non-flaky"], CAT_LABELS)
    assert b["majority_category"] == "a" and b["majority"] == pytest.approx(0.4)
    assert b["train_shares"] == pytest.approx({"a": 0.75, "b": 0.25})
    assert 0 < b["prior_shares"] < 1
    assert b == category_prior_baselines(CAT_Y, ["a", "a", "a", "b", "non-flaky"], CAT_LABELS)  # seeded; ignores non-flaky
    # Per-fold training sets: fold 1 (t0, t1: a, a) trains on mostly b, fold 2 (t2: b) on mostly a.
    # Majority predicts b, b, a against a, a, b: every prediction wrong -> 0. Pooled over folds.
    f = category_prior_baselines(CAT_Y[:3], {1: ["b", "b", "a"], 2: ["a", "a", "b"]}, CAT_LABELS, folds=[1, 1, 2])
    assert f["majority"] == 0.0
    assert f["per_fold"][1]["majority_category"] == "b" and f["per_fold"][2]["majority_category"] == "a"


# ---- synthetic predictors

def test_perfectly_calibrated_predictor_has_ece_near_zero():
    rng = np.random.default_rng(0)
    p = rng.random(200_000)
    y = (rng.random(p.size) < p).astype(int)
    m = binary_metrics(p, y)
    for key in ("ece_flaky_class", "ece_flaky_class_mass", "ece_top_label", "ece_classwise"):
        assert m[key] < 0.01, key
    assert abs(m["signed_gap_flaky_class"]) < 0.005 and m["brier_reliability"] < 1e-4
    assert m["brier_skill"] > 0.3


def test_overconfident_predictor_has_positive_top_label_gap():
    rng = np.random.default_rng(1)
    q = rng.random(100_000)
    y = (rng.random(q.size) < q).astype(int)
    z = np.log(q / (1 - q)) * 3                               # logits scaled up 3x
    m = binary_metrics(1 / (1 + np.exp(-z)), y)
    assert m["signed_gap_top_label"] > 0.05 and m["ece_flaky_class"] > 0.05


def test_constant_negative_predictor_has_ece_equal_to_base_rate():
    y = np.array([1] * 5 + [0] * 195)
    m = binary_metrics(np.zeros(200), y)
    assert m["ece_flaky_class"] == pytest.approx(0.025) and m["signed_gap_flaky_class"] == pytest.approx(-0.025)
    assert m["mcc"] == 0.0 and m["f1_flaky"] == 0.0 and m["brier_skill"] < 0


# ---- bootstrap

def test_project_resamples_keep_projects_whole():
    groups = np.array(["a", "a", "b", "c", "c", "c"])
    for idx in project_resamples(groups, 50, seed=3):
        counts = {g: int((groups[idx] == g).sum()) for g in "abc"}
        assert counts["a"] % 2 == 0 and counts["c"] % 3 == 0 and sum(counts.values()) == len(idx)


def test_cluster_bootstrap_is_deterministic_and_covers_the_truth():
    rng = np.random.default_rng(4)
    groups = np.repeat(np.arange(60), 20)
    x = rng.normal(0.3, 1.0, groups.size) + np.repeat(rng.normal(0, 0.3, 60), 20)   # project effects
    a = cluster_bootstrap(lambda i: x[i].mean(), groups, 500, seed=5)
    b = cluster_bootstrap(lambda i: x[i].mean(), groups, 500, seed=5)
    assert a == b and a["lo"] < 0.3 < a["hi"] and a["dropped"] == 0
    naive = 1.96 * x.std() / np.sqrt(x.size)
    assert (a["hi"] - a["lo"]) / 2 > 1.2 * naive               # clustering widens the interval


def test_undefined_resamples_are_dropped_and_counted():
    groups = np.array(["a", "b", "c", "d"])
    y = np.array([1, 0, 0, 0])
    p = np.array([0.9, 0.1, 0.2, 0.3])
    res = cluster_bootstrap(lambda i: binary_metrics(p[i], y[i])["auprc"], groups, 200, seed=6)
    assert res["point"] == pytest.approx(1.0) and 0 < res["dropped"] < 200


def test_paired_bootstrap_identical_models_and_a_clear_difference():
    rng = np.random.default_rng(7)
    groups = np.repeat(np.arange(40), 25)
    y = (rng.random(groups.size) < 0.3).astype(int)
    good = np.clip(y * 0.6 + rng.random(y.size) * 0.4, 0, 1)
    noise = rng.random(y.size)
    auc = lambda p: (lambda i: roc_auc_score(y[i], p[i]))
    same = paired_bootstrap(auc(good), auc(good), groups, 200)
    assert same["point"] == 0 and same["lo"] == 0 and same["hi"] == 0 and not same["excludes_zero"]
    diff = paired_bootstrap(auc(good), auc(noise), groups, 200)
    assert diff["excludes_zero"] and diff["lo"] > 0


# ---- The mutation-score analysis: what the metric tests did not pin (mutation survivors)

def test_constants_the_doc_fixes():
    import src.eval.metrics as M
    assert (M.N_BINS, M.MIN_BIN, M.ERROR_LEVELS) == (15, 10, (0.01, 0.05, 0.10))     # the planned statistics settings


def test_width_bins_put_one_in_the_last_bin_and_unknown_schemes_are_refused():
    assert bin_ids([0.0, 0.5, 0.95, 1.0]).tolist() == [0, 7, 14, 14]
    with pytest.raises(ValueError, match="^unknown binning scheme 'x'$"):
        bin_ids([0.5], scheme="x")


def test_ece_of_no_prediction_is_none_and_of_one_is_its_gap():
    assert ece([], []) is None and ece([0.7], [1]) == pytest.approx(0.3)


def test_reliability_rows_and_the_small_bin_boundary():
    rows = reliability_table(np.array([0.05] * 10 + [0.95] * 9), np.array([0] * 9 + [1] + [1] * 9))
    assert rows == [{"bin": 0, "n": 10, "mean_score": pytest.approx(0.05), "observed": pytest.approx(0.1), "small": False},
                    {"bin": 14, "n": 9, "mean_score": pytest.approx(0.95), "observed": 1.0, "small": True}]


def test_brier_decomposition_by_hand_with_three_bins():
    # bins p = 0.1 (y 0, 1), 0.5 (y 0, 1), 0.9 (y 1, 1), each 1/3 of the tests; o = 2/3.
    # reliability (0.4^2 + 0 + 0.1^2) / 3 = 0.17 / 3; resolution ((1/6)^2 + (1/6)^2 + (1/3)^2) / 3 = 1/18;
    # uncertainty 2/3 * 1/3 = 2/9; Brier 1.34 / 6 = 0.17/3 - 1/18 + 2/9 (three bins, so swapping bins changes it)
    d = brier_decomposition(np.array([0.1, 0.1, 0.5, 0.5, 0.9, 0.9]), np.array([0, 1, 0, 1, 1, 1]))
    assert d == pytest.approx({"reliability": 0.17 / 3, "resolution": 1 / 18, "uncertainty": 2 / 9, "within_bin": 0.0},
                              abs=1e-12)


def test_a_label_neither_seen_nor_predicted_scores_zero():
    m = macro_f1(np.array([0, 0]), np.array([0, 0]), [0, 1], folds=np.array([1, 2]))
    assert m["pooled"] == 0.5 and m["per_fold"] == {1: 0.5, 2: 0.5}
    assert binary_metrics(np.array([0.1, 0.2]), np.array([0, 0]))["macro_f1"] == 0.5
    probs = np.array([[0.9, 0.1, 0.0], [0.2, 0.8, 0.0]])
    assert multiclass_metrics(probs, ["a", "b"], ["a", "b", "c"])["per_category_f1"]["c"] == 0.0


def test_nll_by_hand_on_both_classes_and_the_default_clip():
    assert nll(np.array([0.8, 0.3]), np.array([1, 0])) == pytest.approx(-(math.log(0.8) + math.log(0.7)) / 2)
    assert nll(np.array([1.0]), np.array([0])) == pytest.approx(-math.log(1e-6))


def test_binary_metrics_threshold_clip_and_nonflaky_mean():
    m = binary_metrics(np.array([0.5, 1.2, 0.2, 0.4]), np.array([1, 1, 0, 0]))
    assert m["n_pred_flaky"] == 2                                       # 0.5 is flaky (P >= threshold)
    assert m["mean_p_on_flaky"] == pytest.approx(0.75)                  # 1.2 clipped to 1
    assert m["mean_p_on_nonflaky"] == pytest.approx(0.3)
    assert binary_metrics(np.array([0.9]), np.array([1]))["mean_p_on_nonflaky"] is None


def test_binary_metrics_keys_and_width_and_mass_values():
    p = np.r_[np.full(6, 0.1), np.full(6, 0.3), np.full(8, 0.8)]
    y = np.array([0, 0, 0, 0, 1, 1, 0, 1, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 0, 0])
    m = binary_metrics(p, y)
    assert set(m) == {
        "n", "n_flaky", "n_pred_flaky", "flaky_rate", "mcc", "f1_flaky", "macro_f1", "auprc", "accuracy", "brier",
        "brier_skill", "nll", "mean_p_on_flaky", "mean_p_on_nonflaky", "signed_gap_top_label", "signed_gap_flaky_class",
        "aurc", "coverage_at_1pct_error", "coverage_at_5pct_error", "coverage_at_10pct_error", "ece_top_label",
        "ece_flaky_class", "ece_classwise", "ece_top_label_mass", "ece_flaky_class_mass", "ece_classwise_mass",
        "brier_reliability", "brier_resolution", "brier_uncertainty", "brier_within_bin", "small_bins_flaky_class"}
    assert m["ece_flaky_class"] == pytest.approx(ece(p, y)) and m["ece_flaky_class_mass"] == pytest.approx(ece(p, y, scheme="mass"))
    assert m["ece_flaky_class"] != pytest.approx(m["ece_flaky_class_mass"])
    pred = (p >= 0.5).astype(int)
    assert (m["flaky_rate"], m["accuracy"]) == pytest.approx((0.5, float((pred == y).mean())))
    assert m["aurc"] == pytest.approx(aurc(np.where(pred == 1, p, 1 - p), pred == y))
    assert m["small_bins_flaky_class"] == 3                             # bins of 6, 6 and 8 predictions
    assert set(report(p, y)) == {"overall", "flaky_only"}


def test_multiclass_metrics_keys_values_and_flaky_only_without_nonflaky_tests():
    labels = ["non-flaky", "a", "b"]
    probs = np.array([[0.7, 0.2, 0.1], [0.1, 0.6, 0.3], [0.2, 0.3, 0.5], [0.5, 0.4, 0.1]])
    y = ["non-flaky", "a", "b", "a"]
    m = multiclass_metrics(probs, y, labels)
    assert set(m) == {"macro_f1", "per_category_f1", "brier_multiclass", "accuracy", "signed_gap_top_label",
                      "ece_top_label", "ece_classwise", "ece_top_label_mass", "ece_classwise_mass",
                      "per_category_auprc", "flaky_only_macro_f1"}
    conf, correct = probs.max(1), np.array([1.0, 1.0, 1.0, 0.0])
    assert m["signed_gap_top_label"] == pytest.approx(conf.mean() - correct.mean())
    assert (m["ece_top_label"], m["ece_top_label_mass"]) == pytest.approx((0.175, 0.425))   # width, mass
    yi = np.array([0, 1, 2, 1])
    assert (m["ece_classwise"], m["ece_classwise_mass"]) == pytest.approx(
        (classwise_ece(probs, yi), classwise_ece(probs, yi, scheme="mass")))
    assert "flaky_only_macro_f1" in multiclass_metrics(probs[1:3], ["a", "b"], labels)


def test_per_category_auprc_is_none_for_a_category_with_no_test_or_every_test():
    labels = ["non-flaky", "a", "b"]
    probs = np.array([[0.6, 0.3, 0.1], [0.2, 0.7, 0.1]])
    out = per_category_auprc(probs, ["non-flaky", "a"], labels)
    assert out["per_category"]["b"] == {"auprc": None, "base_rate": 0.0, "n_positive": 0}
    assert per_category_auprc(probs, ["a", "a"], labels)["per_category"]["a"]["auprc"] is None


def test_category_prior_baselines_defaults_labels_and_plain_fold_keys():
    y = ["a", "b", "a", "non-flaky"]
    train = {np.int64(1): ["a", "a", "b", "c"], np.int64(2): ["a", "b", "b", "c"]}
    labels, folds = ["non-flaky", "a", "b", "c"], np.array([1, 2, 1, 2])
    out = category_prior_baselines(y, train, labels, folds=folds)
    assert out == category_prior_baselines(y, train, labels, folds=folds, n_draws=1000, seed=20261015)
    assert out["majority"] == pytest.approx(2 / 3)       # a and b right, c never true nor predicted: F1 0
    assert all(type(k) is int for k in out["per_fold"])
    json.dumps(out)
    assert math.isfinite(category_prior_baselines(y, train, labels, folds=folds, n_draws=2)["prior_shares_sd"])


# ---- The mutation-score analysis: what the bootstrap tests did not pin (mutation survivors)

def test_defaults_are_the_docs_1000_resamples_and_the_project_seed():
    groups = np.repeat(np.arange(5), 3)
    assert cluster_bootstrap(lambda i: float(len(i)), groups)["n_resamples"] == 1000
    assert [i.tolist() for i in project_resamples(groups, 3)] == \
           [i.tolist() for i in project_resamples(groups, 3, seed=20261013)]


def test_every_resample_draws_as_many_whole_projects_as_there_are():
    groups = np.repeat(np.array(["a", "b", "c"]), 2)
    seen = set()
    for idx in project_resamples(groups, 200, seed=8):
        assert len(idx) == 6                                    # 3 projects of 2 tests, drawn with replacement
        seen |= set(groups[idx])
    assert seen == {"a", "b", "c"}


def test_summary_is_the_central_interval_with_the_drop_count():
    from src.eval.bootstrap import _summary
    out = _summary(0.5, np.concatenate([np.arange(101) / 100, [np.nan, np.nan]]), 0.05)
    assert out == pytest.approx({"point": 0.5, "lo": 0.025, "hi": 0.975, "n_resamples": 103, "dropped": 2})


def test_paired_bootstrap_default_is_a_95_percent_interval():
    groups = np.repeat(np.arange(30), 4)
    x = np.random.default_rng(9).normal(size=groups.size)
    a, b = (lambda i: x[i].mean()), (lambda i: 0.0)
    assert paired_bootstrap(a, b, groups, 200) == paired_bootstrap(a, b, groups, 200, alpha=0.05)
