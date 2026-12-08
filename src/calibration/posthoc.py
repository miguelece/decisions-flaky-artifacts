"""Post-hoc calibration: temperature scaling, Platt scaling, bias-corrected temperature scaling,
known-prior correction and Saerens EM prior adaptation.

Every calibrator takes logits of shape (n, K) and returns probabilities of shape (n, K). Binary models pass
two logits per test, (non-flaky, flaky). `fit(logits, y, ids)` sees validation data only; `apply(logits,
ids)` takes test predictions and raises if any of its ids was in the fit set (the doc's "fit on validation
folds only", asserted in code rather than by convention).

The primary method is Platt + EM (ADR 0002): Platt on the validation logits, source prior = mean calibrated
validation prediction, then EM adapts the calibrated test probabilities to the unlabelled test prevalence.
For two classes, bias-corrected TS and Platt are the same model (sigmoid(d / T + b) vs sigmoid(a d + b) on
d = z_flaky - z_nonflaky), so `PlattScaling` is the binary case of `BiasCorrectedTS` (Alexandari et al. 2020);
BCTS also covers the six-way head. The pilot's functions in `temperature.py` remain for the pilot scripts.
"""
import warnings

import numpy as np
from scipy.optimize import minimize
from scipy.special import log_softmax, softmax

EM_TOL = 1e-8
EM_MAX_ITER = 1000


def check_disjoint(fit_ids, apply_ids):
    """Raise if the calibration fit set and the evaluated set share a test id."""
    shared = set(map(str, fit_ids)) & set(map(str, apply_ids))
    if shared:
        raise ValueError(f"calibration fit and apply sets share {len(shared)} test ids, e.g. {sorted(shared)[:3]}")


def _logits(logits):
    z = np.asarray(logits, float)
    if z.ndim != 2 or z.shape[1] < 2:
        raise ValueError(f"logits must be (n, K >= 2), got shape {z.shape}")
    return z


def _nll_fit(transform, z, y, x0):
    """Parameters minimizing the mean NLL of softmax(transform(params, z)) on labels y."""
    rows = np.arange(len(y))

    def loss(params):
        return -log_softmax(transform(params, z), axis=1)[rows, y].mean()

    res = minimize(loss, np.asarray(x0, float), method="L-BFGS-B")
    if not res.success:
        warnings.warn(f"calibration fit did not converge: {res.message}")
    return res.x


class Calibrator:
    """Base class: records the fit ids and checks them against every apply."""

    name = "base"

    def __init__(self):
        self.fit_ids = None

    def fit(self, logits, y, ids):
        z, y = _logits(logits), np.asarray(y, int)
        ids = [str(i) for i in ids]
        if not len(z) == len(y) == len(ids):
            raise ValueError("logits, y and ids differ in length")
        if len(set(ids)) != len(ids):
            raise ValueError("duplicate test ids in the fit set")
        self.fit_ids = frozenset(ids)
        self._fit(z, y)
        return self

    def apply(self, logits, ids):
        if self.fit_ids is None:
            raise RuntimeError(f"{self.name}: apply before fit")
        z = _logits(logits)
        ids = [str(i) for i in ids]
        if len(ids) != len(z):
            raise ValueError("logits and ids differ in length")
        check_disjoint(self.fit_ids, ids)
        return self._apply(z)

    def _fit(self, z, y):
        pass

    def _apply(self, z):
        raise NotImplementedError

    def params(self):
        return {}


class Raw(Calibrator):
    """No correction: softmax of the model's logits."""

    name = "raw"

    def _apply(self, z):
        return softmax(z, axis=1)


class TemperatureScaling(Calibrator):
    """One scalar T: softmax(z / T). Has no bias term, so it cannot absorb a prevalence shift (ADR 0002)."""

    name = "ts"

    def _fit(self, z, y):
        (log_t,) = _nll_fit(lambda p, z: z / np.exp(p[0]), z, y, [0.0])
        self.temperature = float(np.exp(log_t))

    def _apply(self, z):
        return softmax(z / self.temperature, axis=1)

    def params(self):
        return {"temperature": self.temperature}


class BiasCorrectedTS(Calibrator):
    """softmax(z / T + b), one bias per class with b_0 = 0 (the softmax is shift-invariant).

    `fix_absent=True` (ReproFlake, 2026-10-26): a class with no fit example keeps bias 0, so its logit is
    only temperature-scaled. Without it the NLL drives that bias towards minus infinity (unbounded) and the class gets
    probability ~0 on every applied test. Default False, so earlier datasets' calibrations are unchanged."""

    name = "bcts"

    def __init__(self, fix_absent=False):
        super().__init__()
        self.fix_absent = fix_absent

    def _fit(self, z, y):
        k = z.shape[1]
        present = np.bincount(y, minlength=k) > 0
        free = [j for j in range(1, k) if present[j] or not self.fix_absent]

        def bias(p):
            b = np.zeros(k)
            b[free] = p[1:]
            return b

        def transform(p, z):
            return z / np.exp(p[0]) + bias(p)

        p = _nll_fit(transform, z, y, np.zeros(1 + len(free)))
        self.temperature = float(np.exp(p[0]))
        self.bias = bias(p)
        self.fixed_classes = [j for j in range(1, k) if j not in free]

    def _apply(self, z):
        if z.shape[1] != len(self.bias):
            raise ValueError("class count differs between fit and apply")
        return softmax(z / self.temperature + self.bias, axis=1)

    def params(self):
        out = {"temperature": self.temperature, "bias": self.bias.tolist()}
        if self.fix_absent:
            out["bias_fixed_at_0_for_absent_classes"] = self.fixed_classes
        return out


class PlattScaling(Calibrator):
    """Binary only: P(flaky) = sigmoid(a * (z_flaky - z_nonflaky) + b), fitted by unregularized NLL."""

    name = "platt"

    def _fit(self, z, y):
        if z.shape[1] != 2:
            raise ValueError("Platt scaling is binary; use BiasCorrectedTS for K > 2")
        self.a, self.b = (float(v) for v in _nll_fit(self._transform, z, y, [1.0, 0.0]))

    @staticmethod
    def _transform(p, z):
        d = z[:, 1] - z[:, 0]
        return np.stack([np.zeros_like(d), p[0] * d + p[1]], axis=1)

    def _apply(self, z):
        return softmax(self._transform([self.a, self.b], z), axis=1)

    def params(self):
        return {"a": self.a, "b": self.b}


def reweight(probs, source_prior, target_prior):
    """p_k * (target_k / source_k), renormalized: the posterior under a pure class-prior change."""
    w = np.asarray(target_prior, float) / np.asarray(source_prior, float)
    q = np.asarray(probs, float) * w
    return q / q.sum(axis=1, keepdims=True)


class KnownPrior(Calibrator):
    """Reweight the base calibrator's probabilities by target / training class share (project design, Prior correction).

    `source_prior` is the class share the base probabilities are calibrated at (the training share for a raw
    model trained on that mix); `target_prior` is the known test share. With `base=None` the model's raw
    softmax is reweighted.
    """

    name = "known_prior"

    def __init__(self, source_prior, target_prior, base=None):
        super().__init__()
        self.base = base or Raw()
        self.source_prior = np.asarray(source_prior, float)
        self.target_prior = np.asarray(target_prior, float)

    def _fit(self, z, y):
        self.base.fit(z, y, self.fit_ids)

    def _apply(self, z):
        return reweight(self.base._apply(z), self.source_prior, self.target_prior)

    def params(self):
        return {"base": self.base.name, **self.base.params(), "source_prior": self.source_prior.tolist(),
                "target_prior": self.target_prior.tolist()}


def saerens_em(probs, source_prior, tol=EM_TOL, max_iter=EM_MAX_ITER):
    """Saerens et al. (2002): estimate the test class prior from probabilities calibrated at `source_prior`.

    Starts from the source prior; each step reweights the probabilities to the current prior estimate and
    takes their mean as the next estimate. Stops when no class moves by more than `tol`. Returns (adjusted
    probabilities, estimated prior, diagnostics).
    """
    p = np.clip(np.asarray(probs, float), 1e-12, None)
    p = p / p.sum(axis=1, keepdims=True)
    source = np.asarray(source_prior, float)
    prior, converged, it = source.copy(), False, 0
    for it in range(1, max_iter + 1):
        new = reweight(p, source, prior).mean(axis=0)
        step = float(np.abs(new - prior).max())
        prior = new
        if step < tol:
            converged = True
            break
    if not converged:
        warnings.warn(f"Saerens EM did not converge in {max_iter} iterations (last step {step:.2e})")
    diag = {"source_prior": source.tolist(), "estimated_prior": prior.tolist(), "n_iter": it,
            "converged": converged, "tol": tol, "max_iter": max_iter}
    return reweight(p, source, prior), prior, diag


class EMPriorAdaptation(Calibrator):
    """Base calibrator, then Saerens EM on the unlabelled test predictions (ADR 0002; Alexandari et al. 2020).

    The source prior is the mean calibrated validation prediction (ADR 0002), the prior the base calibrator's
    output is calibrated at; EM starts from it. `diagnostics` holds the estimated test prior, iterations,
    convergence, tolerance and max iterations of the last `apply`; report the estimated prior next to every
    result (EM fails silently on scores without signal).
    """

    def __init__(self, base=None, tol=EM_TOL, max_iter=EM_MAX_ITER):
        super().__init__()
        self.base = base or PlattScaling()
        self.name = f"{self.base.name}_em"
        self.tol, self.max_iter = tol, max_iter
        self.diagnostics = None

    def _fit(self, z, y):
        self.base.fit(z, y, self.fit_ids)
        self.source_prior = self.base._apply(z).mean(axis=0)

    def _apply(self, z):
        q, _, self.diagnostics = saerens_em(self.base._apply(z), self.source_prior, self.tol, self.max_iter)
        return q

    def params(self):
        return {"base": self.base.name, **self.base.params(), "source_prior": self.source_prior.tolist(),
                "tol": self.tol, "max_iter": self.max_iter}


def make(method, **kw):
    """Calibrator by name: raw, ts, platt, bcts, platt_em, bcts_em (known_prior needs its priors)."""
    simple = {"raw": Raw, "ts": TemperatureScaling, "platt": PlattScaling, "bcts": BiasCorrectedTS}
    if method in simple:
        return simple[method]()
    if method.endswith("_em") and method[:-3] in simple:
        return EMPriorAdaptation(simple[method[:-3]](), **kw)
    if method == "known_prior":
        return KnownPrior(**kw)
    raise ValueError(f"unknown calibration method {method!r}")
