import numpy as np
import pytest

from src.calibration.temperature import em_prior_shift, fit_platt, fit_temperature, p_flaky, platt_p
from src.eval.metrics import binary_metrics, ece


def test_ece_zero_for_perfectly_calibrated_bins():
    p = np.array([0.1] * 10 + [0.9] * 10)
    y = np.array([1] + [0] * 9 + [1] * 9 + [0])
    assert ece(p, y) == pytest.approx(0.0)


def test_constant_negative_predictor_has_ece_equal_to_base_rate():
    # The pilot trap: predicting P(flaky) = 0 everywhere scores ECE = prevalence.
    y = np.array([1] * 5 + [0] * 195)
    m = binary_metrics(np.zeros(200), y)
    assert m["ece_flaky_class"] == pytest.approx(0.025)
    assert m["signed_gap_flaky_class"] == pytest.approx(-0.025)
    assert m["mcc"] == 0.0 and m["f1_flaky"] == 0.0 and m["n_pred_flaky"] == 0


def test_binary_metrics_perfect_classifier():
    y = np.array([0, 0, 1, 1])
    m = binary_metrics(np.array([0.0, 0.0, 1.0, 1.0]), y)
    assert m["mcc"] == pytest.approx(1.0) and m["auprc"] == pytest.approx(1.0) and m["brier"] == 0.0


def _synthetic_logits(n, prevalence, scale, rng):
    """Two-logit rows whose true P(flaky) is sigmoid(d); y drawn from it."""
    d = rng.normal(np.log(prevalence / (1 - prevalence)), 1.5, n)
    y = (rng.random(n) < 1 / (1 + np.exp(-d))).astype(int)
    z = np.stack([np.zeros(n), d * scale], axis=1)   # miscalibrated by a factor `scale`
    return z, y


def test_fit_temperature_recovers_known_scale():
    rng = np.random.default_rng(0)
    z, y = _synthetic_logits(20000, 0.3, scale=3.0, rng=rng)
    assert fit_temperature(z, y) == pytest.approx(3.0, rel=0.1)


def test_platt_recovers_scale_and_bias():
    rng = np.random.default_rng(1)
    z, y = _synthetic_logits(20000, 0.3, scale=2.0, rng=rng)
    a, b = fit_platt(z, y)
    assert a == pytest.approx(0.5, rel=0.1) and abs(b) < 0.1
    assert platt_p(z, a, b).mean() == pytest.approx(y.mean(), abs=0.01)


def test_em_prior_shift_recovers_target_prevalence():
    # Calibrated at source prevalence 0.30; target data drawn at 0.05 by subsampling positives.
    rng = np.random.default_rng(2)
    z, y = _synthetic_logits(40000, 0.3, scale=1.0, rng=rng)
    p = p_flaky(z)
    src = float(p.mean())
    pos, neg = np.where(y == 1)[0], np.where(y == 0)[0]
    keep = np.concatenate([neg, rng.choice(pos, size=int(len(neg) * 0.05 / 0.95), replace=False)])
    adj, pi_hat = em_prior_shift(p[keep], src)
    assert pi_hat == pytest.approx(y[keep].mean(), abs=0.015)
    assert adj.mean() == pytest.approx(pi_hat, abs=1e-6)


def test_em_prior_shift_is_identity_when_prior_unchanged():
    p = np.array([0.1, 0.2, 0.3, 0.4])
    adj, pi_hat = em_prior_shift(p, float(p.mean()))
    assert pi_hat == pytest.approx(p.mean()) and adj == pytest.approx(p)


# ---- The mutation-score analysis: what the pilot functions' tests did not pin (mutation survivors)

def test_p_flaky_divides_by_the_temperature_and_survives_large_logits():
    z = np.array([[0.0, 2.0], [1.0, -1.0]])
    assert p_flaky(z, 2.0) == pytest.approx(1 / (1 + np.exp(-(z[:, 1] - z[:, 0]) / 2.0)))
    with np.errstate(over="ignore", invalid="ignore"):
        assert p_flaky(np.array([[0.0, 800.0], [800.0, 0.0]])) == pytest.approx([1.0, 0.0])


def test_platt_uses_the_logit_difference_and_the_bias_sign():
    rng = np.random.default_rng(3)
    z, y = _synthetic_logits(5000, 0.3, scale=2.0, rng=rng)
    shifted = z + rng.normal(0, 3, (len(z), 1))                 # the same shift on both logits of a row
    assert fit_platt(shifted, y) == pytest.approx(fit_platt(z, y), rel=1e-4)
    a, b = 0.7, -1.2
    d = shifted[:, 1] - shifted[:, 0]
    assert platt_p(shifted, a, b) == pytest.approx(1 / (1 + np.exp(-(a * d + b))))


def test_fit_temperature_recovers_a_temperature_below_one_and_clips_at_twenty():
    rng = np.random.default_rng(4)
    z, y = _synthetic_logits(20000, 0.3, scale=0.4, rng=rng)    # under-confident: the optimum is T = 0.4
    assert fit_temperature(z, y) == pytest.approx(0.4, rel=0.1)
    y = rng.integers(0, 2, 2000)
    z = np.stack([np.zeros(2000), np.where(y == 1, -10.0, 10.0)], axis=1)   # always wrong: the NLL falls as T grows
    assert fit_temperature(z, y) == 20.0
