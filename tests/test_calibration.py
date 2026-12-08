"""Every post-hoc calibrator on synthetic data with a known calibrated predictor."""
import numpy as np
import pytest
from scipy.special import softmax

from src.calibration.posthoc import (BiasCorrectedTS, EMPriorAdaptation, KnownPrior, PlattScaling, Raw,
                                     TemperatureScaling, check_disjoint, make, saerens_em)
from src.calibration.temperature import em_prior_shift
from src.eval.metrics import classwise_ece, ece


def calibrated(n, prior, rng, spread=1.5):
    """Logits whose softmax is the true P(y | x): y is drawn from it. `prior` sets the class log-odds."""
    k = len(prior)
    z = np.log(prior) + rng.normal(0, spread, (n, k))
    cdf = np.cumsum(softmax(z, axis=1), axis=1)
    y = np.minimum((rng.random((n, 1)) > cdf).sum(axis=1), k - 1)
    return z, y


def ids(n, prefix):
    return [f"{prefix}-{i}" for i in range(n)]


def split(z, y, rng, n_val):
    """Disjoint validation and test parts of one sample, with ids."""
    idx = rng.permutation(len(y))
    v, t = idx[:n_val], idx[n_val:]
    return (z[v], y[v], ids(len(v), "val")), (z[t], y[t], ids(len(t), "test"))


def shift(z, y, target, rng):
    """Subsample each class so the class shares become `target` (pure label shift: P(x | y) unchanged)."""
    counts = np.bincount(y, minlength=len(target))
    total = int(min(counts[c] / target[c] for c in range(len(target))))
    keep = np.concatenate([rng.choice(np.where(y == c)[0], int(total * target[c]), replace=False)
                           for c in range(len(target))])
    return z[keep], y[keep]


def flaky_ece(probs, y):
    return ece(probs[:, 1], (y == 1).astype(int))


# --- fit on validation, apply on test --------------------------------------------------------------------

def test_apply_refuses_ids_seen_in_fit():
    rng = np.random.default_rng(0)
    z, y = calibrated(200, [0.7, 0.3], rng)
    for cal in (Raw(), TemperatureScaling(), PlattScaling(), BiasCorrectedTS(), EMPriorAdaptation(),
                KnownPrior([0.7, 0.3], [0.9, 0.1])):
        cal.fit(z[:100], y[:100], ids(100, "a"))
        with pytest.raises(ValueError, match="share 1 test ids"):
            cal.apply(z[100:], ids(99, "b") + ["a-5"])
        assert cal.apply(z[100:], ids(100, "b")).shape == (100, 2)


def test_apply_before_fit_and_mismatched_lengths_raise():
    z = np.zeros((4, 2))
    with pytest.raises(RuntimeError, match="^platt: apply before fit$"):
        PlattScaling().apply(z, ids(4, "t"))
    with pytest.raises(ValueError, match="^logits, y and ids differ in length$"):
        PlattScaling().fit(z, [0, 1, 0, 1], ids(3, "v"))
    with pytest.raises(ValueError, match="^duplicate test ids in the fit set$"):
        PlattScaling().fit(z, [0, 1, 0, 1], ["v", "v", "w", "x"])
    with pytest.raises(ValueError, match="^logits and ids differ in length$"):
        PlattScaling().fit(z, [0, 1, 0, 1], ids(4, "v")).apply(z, ids(3, "t"))
    with pytest.raises(ValueError, match=r"^calibration fit and apply sets share 4 test ids, e\.g\. \['a', 'b', 'c'\]$"):
        check_disjoint(["a", "b", "c", "d"], ["d", "c", "b", "a"])


# --- scale and bias distortions --------------------------------------------------------------------------

@pytest.mark.parametrize("prior", [[0.7, 0.3], [0.5, 0.3, 0.2]])
def test_temperature_scaling_recovers_scale(prior):
    rng = np.random.default_rng(1)
    z, y = calibrated(30000, prior, rng)
    (zv, yv, iv), (zt, yt, it) = split(z, y, rng, 15000)
    cal = TemperatureScaling().fit(3.0 * zv, yv, iv)
    assert cal.temperature == pytest.approx(3.0, rel=0.05)
    oracle = classwise_ece(softmax(zt, axis=1), yt)                  # sampling noise of ECE at this n
    assert classwise_ece(softmax(3.0 * zt, axis=1), yt) > oracle + 0.05     # distorted
    assert classwise_ece(cal.apply(3.0 * zt, it), yt) < oracle + 0.005     # recovered


def test_temperature_scaling_cannot_absorb_a_bias_but_platt_can():
    # ADR 0002: one T has no bias term, so a shifted intercept stays miscalibrated.
    rng = np.random.default_rng(2)
    z, y = calibrated(30000, [0.8, 0.2], rng)
    c = np.array([0.0, 1.0])                                         # over-predicts flaky
    (zv, yv, iv), (zt, yt, it) = split(z, y, rng, 15000)
    ts = TemperatureScaling().fit(zv + c, yv, iv).apply(zt + c, it)
    platt = PlattScaling().fit(zv + c, yv, iv).apply(zt + c, it)
    oracle = flaky_ece(softmax(zt, axis=1), yt)
    assert flaky_ece(ts, yt) > oracle + 0.02
    assert flaky_ece(platt, yt) < oracle + 0.005


def test_platt_recovers_scale_and_bias():
    rng = np.random.default_rng(3)
    z, y = calibrated(30000, [0.8, 0.2], rng)
    zd = np.stack([z[:, 0], z[:, 0] + 2.0 * (z[:, 1] - z[:, 0]) + 1.0], axis=1)   # d -> 2 d + 1
    (zv, yv, iv), (zt, yt, it) = split(zd, y, rng, 15000)
    cal = PlattScaling().fit(zv, yv, iv)
    assert cal.a == pytest.approx(0.5, rel=0.05) and cal.b == pytest.approx(-0.5, abs=0.06)
    p = cal.apply(zt, it)
    assert flaky_ece(p, yt) < 0.01 and p[:, 1].mean() == pytest.approx(yt.mean(), abs=0.01)


def test_bcts_recovers_scale_and_per_class_bias():
    rng = np.random.default_rng(4)
    z, y = calibrated(100000, [0.5, 0.3, 0.2], rng)
    c = np.array([0.0, 1.0, -1.0])
    (zv, yv, iv), (zt, yt, it) = split(z, y, rng, 50000)
    cal = BiasCorrectedTS().fit(2.0 * zv + c, yv, iv)
    assert cal.temperature == pytest.approx(2.0, rel=0.05)
    assert cal.bias == pytest.approx(-c / 2, abs=0.06)
    p = cal.apply(2.0 * zt + c, it)
    oracle = classwise_ece(softmax(zt, axis=1), yt)
    assert classwise_ece(p, yt) < oracle + 0.005
    assert p.mean(axis=0) == pytest.approx(np.bincount(yt) / len(yt), abs=0.01)
    ts = TemperatureScaling().fit(2.0 * zv + c, yv, iv).apply(2.0 * zt + c, it)
    assert classwise_ece(ts, yt) > classwise_ece(p, yt) + 0.01


def test_bcts_fix_absent_keeps_bias_zero_for_a_class_missing_from_the_fit():
    """ReproFlake (2026-10-26): fold 1's validation has no NIO test."""
    rng = np.random.default_rng(6)
    z, y = calibrated(20000, [0.5, 0.2, 0.2, 0.1], rng)
    fit = y != 2                                              # class 2 absent from the fit set
    zv, yv, iv = 1.5 * z[fit][:5000], y[fit][:5000], ids(5000, "v")
    zt, it = 1.5 * z[:3000], ids(3000, "t")
    loose = BiasCorrectedTS().fit(zv, yv, iv)
    assert loose.bias[2] < -5                                 # the unbounded fit runs away
    assert loose.apply(zt, it)[:, 2].max() < 0.05
    fixed = BiasCorrectedTS(fix_absent=True).fit(zv, yv, iv)
    assert fixed.bias[2] == 0.0 and fixed.params()["bias_fixed_at_0_for_absent_classes"] == [2]
    assert fixed.apply(zt, it)[:, 2].mean() > 0.05
    # with every class present, the flag changes nothing
    zf, yf, idf = 1.5 * z[:5000], y[:5000], ids(5000, "f")
    a = BiasCorrectedTS().fit(zf, yf, idf).apply(zt[:100], it[:100])
    b = BiasCorrectedTS(fix_absent=True).fit(zf, yf, idf).apply(zt[:100], it[:100])
    assert a == pytest.approx(b, abs=1e-9)
    assert make("bcts").fix_absent is False                   # earlier datasets keep the unbounded fit


def test_bcts_is_platt_for_two_classes():
    rng = np.random.default_rng(5)
    z, y = calibrated(5000, [0.8, 0.2], rng)
    zd = 1.7 * z + np.array([0.3, -0.4])
    a = BiasCorrectedTS().fit(zd[:2500], y[:2500], ids(2500, "v")).apply(zd[2500:], ids(2500, "t"))
    b = PlattScaling().fit(zd[:2500], y[:2500], ids(2500, "v")).apply(zd[2500:], ids(2500, "t"))
    assert a == pytest.approx(b, abs=1e-4)


# --- prior shift -------------------------------------------------------------------------------------------

def test_known_prior_restores_calibration_under_pure_label_shift():
    rng = np.random.default_rng(6)
    z, y = calibrated(80000, [0.7, 0.3], rng)
    (zv, yv, iv), (zt, yt, _) = split(z, y, rng, 20000)
    zs, ys = shift(zt, yt, [0.97, 0.03], rng)
    it = ids(len(ys), "test")
    src = np.bincount(yv) / len(yv)
    raw = Raw().fit(zv, yv, iv).apply(zs, it)
    known = KnownPrior(src, [0.97, 0.03]).fit(zv, yv, iv).apply(zs, it)
    assert raw[:, 1].mean() > 0.1                                    # still predicts the source prevalence
    assert known[:, 1].mean() == pytest.approx(0.03, abs=0.005)
    assert flaky_ece(known, ys) < 0.01 < flaky_ece(raw, ys)


@pytest.mark.parametrize("source,target", [([0.7, 0.3], [0.95, 0.05]),
                                           ([0.7, 0.3], [0.15, 0.85]),
                                           ([0.5, 0.3, 0.2], [0.2, 0.2, 0.6])])
def test_em_recovers_true_test_prior_under_pure_label_shift(source, target):
    rng = np.random.default_rng(7)
    z, y = calibrated(80000, source, rng)
    (zv, yv, iv), (zt, yt, _) = split(z, y, rng, 20000)
    zs, ys = shift(zt, yt, target, rng)
    cal = EMPriorAdaptation(Raw()).fit(zv, yv, iv)
    q = cal.apply(zs, ids(len(ys), "test"))
    true = np.bincount(ys, minlength=len(target)) / len(ys)
    d = cal.diagnostics
    assert np.array(d["estimated_prior"]) == pytest.approx(true, abs=0.015)
    assert d["converged"] and d["tol"] == cal.tol and d["max_iter"] == cal.max_iter and d["n_iter"] >= 1
    assert d["source_prior"] == pytest.approx(np.bincount(yv) / len(yv), abs=0.01)
    assert q.mean(axis=0) == pytest.approx(d["estimated_prior"], abs=1e-6)
    assert classwise_ece(q, ys) < 0.015


def test_platt_em_fixes_distortion_and_shift_together():
    # The primary method (ADR 0002): Platt on miscalibrated validation logits, then EM on a rarer test set.
    rng = np.random.default_rng(8)
    z, y = calibrated(120000, [0.9, 0.1], rng)
    zd = np.stack([z[:, 0], z[:, 0] + 2.5 * (z[:, 1] - z[:, 0]) - 0.8], axis=1)
    (zv, yv, iv), (zt, yt, _) = split(zd, y, rng, 30000)
    zs, ys = shift(zt, yt, [0.97, 0.03], rng)
    it = ids(len(ys), "test")
    cal = make("platt_em").fit(zv, yv, iv)
    q = cal.apply(zs, it)
    platt_only = make("platt").fit(zv, yv, iv).apply(zs, it)
    assert cal.diagnostics["estimated_prior"][1] == pytest.approx(ys.mean(), abs=0.006)
    assert flaky_ece(q, ys) < 0.006 < flaky_ece(platt_only, ys)


def test_em_without_shift_stays_at_the_source_prior():
    rng = np.random.default_rng(9)
    z, y = calibrated(40000, [0.7, 0.3], rng)
    (zv, yv, iv), (zt, yt, it) = split(z, y, rng, 20000)
    cal = EMPriorAdaptation(Raw()).fit(zv, yv, iv)
    cal.apply(zt, it)
    assert cal.diagnostics["estimated_prior"] == pytest.approx(cal.source_prior, abs=0.01)


def test_em_reports_non_convergence():
    p = np.array([[0.5, 0.5]] * 3 + [[0.1, 0.9]])
    with pytest.warns(UserWarning, match=r"^Saerens EM did not converge in 2 iterations \(last step"):
        _, _, d = saerens_em(p, [0.5, 0.5], tol=1e-15, max_iter=2)
    assert not d["converged"] and d["n_iter"] == 2


def test_em_matches_pilot_binary_implementation():
    rng = np.random.default_rng(10)
    p = rng.beta(1, 8, 3000)
    old, old_prior = em_prior_shift(p, 0.2, iters=1000, tol=1e-10)
    new, new_prior, _ = saerens_em(np.stack([1 - p, p], axis=1), [0.8, 0.2], tol=1e-10)
    assert new_prior[1] == pytest.approx(old_prior, abs=1e-6) and new[:, 1] == pytest.approx(old, abs=1e-6)


def test_make_names():
    assert [make(m).name for m in ("raw", "ts", "platt", "bcts", "platt_em", "bcts_em")] == \
        ["raw", "ts", "platt", "bcts", "platt_em", "bcts_em"]
    with pytest.raises(ValueError, match="^unknown calibration method 'isotonic'$"):
        make("isotonic")
    with pytest.raises(ValueError, match="^unknown calibration method 'isotonic_em'$"):
        make("isotonic_em")
    assert make("known_prior", source_prior=[0.7, 0.3], target_prior=[0.9, 0.1]).name == "known_prior"


# --- The mutation-score analysis: what the calibration tests did not pin (mutation survivors) ---------------

def test_logits_must_be_two_dimensional_with_two_columns():
    from src.calibration.posthoc import _logits
    with pytest.raises(ValueError, match=r"^logits must be \(n, K >= 2\), got shape \(3, 1\)$"):
        _logits(np.zeros((3, 1)))
    with pytest.raises(ValueError, match=r"got shape \(3,\)$"):
        _logits(np.zeros(3))


def test_a_fit_warns_only_when_the_optimizer_fails(monkeypatch):
    import warnings
    import src.calibration.posthoc as P
    rng = np.random.default_rng(12)
    z, y = calibrated(500, [0.7, 0.3], rng)
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        TemperatureScaling().fit(z, y, ids(500, "v"))

    class Failed:
        success, message, x = False, "stub", np.array([0.0])

    monkeypatch.setattr(P, "minimize", lambda *a, **k: Failed())
    with pytest.warns(UserWarning, match="^calibration fit did not converge: stub$"):
        TemperatureScaling().fit(z, y, ids(500, "v"))


def test_class_count_and_platt_are_checked():
    rng = np.random.default_rng(13)
    z, y = calibrated(300, [0.5, 0.3, 0.2], rng)
    bcts = BiasCorrectedTS().fit(z, y, ids(300, "v"))
    with pytest.raises(ValueError, match="^class count differs between fit and apply$"):
        bcts.apply(z[:, :2], ids(300, "t"))
    with pytest.raises(ValueError, match=r"^Platt scaling is binary; use BiasCorrectedTS for K > 2$"):
        PlattScaling().fit(z, y, ids(300, "v"))


def test_params_name_every_fitted_value():
    rng = np.random.default_rng(14)
    z, y = calibrated(2000, [0.7, 0.3], rng)
    i = ids(2000, "v")
    assert set(TemperatureScaling().fit(z, y, i).params()) == {"temperature"}
    assert set(PlattScaling().fit(z, y, i).params()) == {"a", "b"}
    assert set(BiasCorrectedTS().fit(z, y, i).params()) == {"temperature", "bias"}
    kp = KnownPrior([0.7, 0.3], [0.9, 0.1], base=PlattScaling()).fit(z, y, i).params()
    assert set(kp) == {"base", "a", "b", "source_prior", "target_prior"} and kp["base"] == "platt"
    em = EMPriorAdaptation().fit(z, y, i).params()
    assert set(em) == {"base", "a", "b", "source_prior", "tol", "max_iter"}
    assert (em["base"], em["tol"], em["max_iter"]) == ("platt", 1e-8, 1000)       # the defaults results record


def test_bcts_fix_absent_frees_a_class_seen_once_and_fixes_class_one():
    rng = np.random.default_rng(11)
    z, y = calibrated(3000, [0.6, 0.2, 0.2], rng)
    keep = np.r_[np.where(y != 1)[0], np.where(y == 1)[0][:1]]                   # class 1 seen exactly once
    once = BiasCorrectedTS(fix_absent=True).fit(z[keep], y[keep], ids(len(keep), "v"))
    assert once.fixed_classes == [] and once.bias[1] != 0.0
    none = y != 1
    absent = BiasCorrectedTS(fix_absent=True).fit(z[none], y[none], ids(int(none.sum()), "w"))
    assert absent.fixed_classes == [1] and absent.bias[1] == 0.0


def test_em_stops_at_the_first_step_under_tolerance():
    p = np.array([[0.75, 0.25], [0.25, 0.75]])
    q, prior, d = saerens_em(p, [0.5, 0.5])
    assert q == pytest.approx(p) and prior == pytest.approx([0.5, 0.5])
    assert d["converged"] and d["n_iter"] == 1
