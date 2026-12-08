"""Temperature scaling for binary (2-logit) classifiers, fitted by NLL on a held-out split."""
import numpy as np
import torch


def fit_temperature(logits, y, t_min=0.05, t_max=20.0):
    """logits: [n, 2] (non-flaky, flaky); y: [n] in {0, 1}. Returns the NLL-optimal T."""
    z = torch.as_tensor(np.asarray(logits), dtype=torch.float64)
    t = torch.as_tensor(np.asarray(y), dtype=torch.long)
    log_t = torch.zeros(1, dtype=torch.float64, requires_grad=True)
    opt = torch.optim.LBFGS([log_t], lr=0.1, max_iter=200, line_search_fn="strong_wolfe")

    def closure():
        opt.zero_grad()
        loss = torch.nn.functional.cross_entropy(z / log_t.exp(), t)
        loss.backward()
        return loss

    opt.step(closure)
    return float(np.clip(log_t.exp().item(), t_min, t_max))


def p_flaky(logits, temperature=1.0):
    z = np.asarray(logits, float) / temperature
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e[:, 1] / e.sum(axis=1)


def fit_platt(logits, y):
    """Platt scaling on the binary log-odds (= bias-corrected TS for two classes; Alexandari et al. 2020).
    Returns (a, b) for P(flaky) = sigmoid(a * (z_flaky - z_nonflaky) + b)."""
    from sklearn.linear_model import LogisticRegression
    d = (np.asarray(logits)[:, 1] - np.asarray(logits)[:, 0]).reshape(-1, 1)
    lr = LogisticRegression(C=1e6, max_iter=1000).fit(d, np.asarray(y))
    return float(lr.coef_[0, 0]), float(lr.intercept_[0])


def platt_p(logits, a, b):
    d = np.asarray(logits, float)[:, 1] - np.asarray(logits, float)[:, 0]
    return 1.0 / (1.0 + np.exp(-(a * d + b)))


def em_prior_shift(p, source_prior, iters=200, tol=1e-8):
    """Saerens et al. (2002) EM: estimate the target prevalence from unlabeled calibrated
    predictions `p` (calibrated at `source_prior`) and return (adjusted p, estimated prevalence)."""
    p = np.clip(np.asarray(p, float), 1e-12, 1 - 1e-12)
    pi_t = source_prior
    for _ in range(iters):
        num = (pi_t / source_prior) * p
        adj = num / (num + ((1 - pi_t) / (1 - source_prior)) * (1 - p))
        new = float(adj.mean())
        if abs(new - pi_t) < tol:
            pi_t = new
            break
        pi_t = new
    num = (pi_t / source_prior) * p
    return num / (num + ((1 - pi_t) / (1 - source_prior)) * (1 - p)), pi_t
