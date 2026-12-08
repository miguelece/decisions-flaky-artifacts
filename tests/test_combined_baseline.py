"""Final-report C1: the signed verdict rule, the weighted refit, the two designs, the scores' log-odds, A13's seed draw,
the stability rule, Holm over the rows, and the saved report's consistency and wording."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


C1 = _load("combined_baseline")
OUT = ROOT / "results" / "combined_baseline"


def iv(point, lo, hi):
    return {"point": point, "lo": lo, "hi": hi, "dropped": 0}


SEEDS_UP = [iv(0.05, 0.01, 0.09)] * 3
NARROW90 = iv(0.0, -0.02, 0.02)
WIDE90 = iv(0.05, -0.01, 0.10)


@pytest.mark.parametrize("ci95, seeds, p, point, ci90, want", [
    (iv(0.05, 0.01, 0.09), SEEDS_UP, 0.01, 0.05, WIDE90, "gain"),                       # every condition holds
    (iv(-0.05, -0.09, -0.01), [iv(-0.05, -0.09, -0.01)] * 3, 0.01, -0.05, WIDE90, "loss"),
    (iv(0.05, 0.01, 0.09), [], 0.01, 0.05, WIDE90, "gain"),                             # hosted: single interval
    (iv(0.05, 0.01, 0.09), SEEDS_UP[:2] + [iv(0.05, -0.01, 0.1)], 0.01, 0.05, WIDE90, "level, inconclusive"),  # 2/3
    (iv(0.05, 0.01, 0.09), SEEDS_UP, 0.06, 0.05, WIDE90, "level, inconclusive"),        # Holm fails
    (iv(0.02, 0.01, 0.03), SEEDS_UP, 0.01, 0.02, iv(0.02, 0.012, 0.028), "level, equivalent"),  # below the threshold
    (iv(0.0, -0.03, 0.03), [], 0.9, 0.0, NARROW90, "level, equivalent"),
    (iv(0.0, -0.05, 0.05), [], 0.9, 0.0, iv(0.0, -0.04, 0.04), "level, inconclusive"),
    (iv(0.0, -0.05, 0.05), [], 0.9, 0.0, iv(0.0, -0.02, 0.031), "level, inconclusive"),  # 90% bound past +0.03
])
def test_verdict_rule(ci95, seeds, p, point, ci90, want):
    assert C1.verdict(ci95, seeds, p, point, ci90) == want


def test_threshold_and_settings_are_the_signed_ones():
    A23 = _load("equivalence")
    assert C1.THRESHOLD == A23.SESOI["fb_auprc"] == 0.03
    assert C1.PUBLISHED == 1000 and C1.ALPHA == 0.05 and C1.SEEDS == (42, 43, 44)
    assert [r[0] for r in C1.ROWS][0] == "Kev-4B (binary head)" and len(C1.ROWS) == 6


def _toy(seed=0, n=240):
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, 3))
    y = (rng.random(n) < 0.3).astype(float)
    z = rng.normal(size=n) + 2 * y
    pos = np.arange(n)
    parts = [(pos[:60], pos[120:180], z[:60], z[120:180]), (pos[60:120], pos[180:], z[60:120], z[180:])]
    return X, y, z, parts


def test_refit_point_weights_and_duplication():
    X, y, z, parts = _toy()
    n = len(y)
    point = C1.refit(X, y, parts)
    assert np.array_equal(point, C1.refit(X, y, parts, np.ones(n)), equal_nan=True)   # every row once: the point fit
    w = np.random.default_rng(1).integers(0, 4, n).astype(float)
    got = C1.refit(X, y, parts, w)
    for vp, tp, zv, zt in parts:                                            # explicit duplication, row by row
        Xd = np.vstack([np.r_[X[i], zv[j]] for j, i in enumerate(vp) for _ in range(int(w[i]))])
        yd = np.array([y[i] for i in vp for _ in range(int(w[i]))])
        want = C1.fit_predict(Xd, yd, np.column_stack([X[tp], zt]))
        assert np.allclose(got[tp], want, atol=1e-12)
    assert not np.allclose(got[parts[0][1]], point[parts[0][1]])            # a refit that ignored w would not move


def test_designs_differ_only_by_the_score():
    X, y, z, parts = _toy()
    D = C1.design(X, z)
    assert D.shape[1] == X.shape[1] + 1 and np.array_equal(D[:, :-1], X) and np.array_equal(D[:, -1], z)
    assert C1.design(X) is X
    base = [(vp, tp, None, None) for vp, tp, _, _ in parts]
    assert not np.allclose(C1.refit(X, y, base), C1.refit(X, y, parts))     # the score enters the combined fit


def test_one_class_drop():
    X, y, z, parts = _toy()
    w = np.ones(len(y))
    vp = parts[0][0]
    w[vp[y[vp] == 1]] = 0                                                   # fold 1 validation keeps only non-flaky
    assert C1.one_class(y, parts, w)
    assert C1.refit(X, y, parts, w) is None
    assert not C1.one_class(y, parts, np.ones(len(y)))


def test_logodds():
    rng = np.random.default_rng(2)
    L = rng.normal(size=(50, 6))
    P = np.exp(L) / np.exp(L).sum(1, keepdims=True)
    assert np.allclose(C1.binary_logodds(L, "sixway"), np.log((1 - P[:, 0]) / P[:, 0]))
    L2 = rng.normal(size=(50, 2))
    assert np.allclose(C1.binary_logodds(L2, "binary"), L2[:, 1] - L2[:, 0])
    p = np.array([0.0, 0.003, 0.5, 0.997, 1.0])
    zh = C1.hosted_logodds(p, 0.005)
    assert np.allclose(zh, np.log(np.clip(p, 0.005, 0.995) / (1 - np.clip(p, 0.005, 0.995))))
    assert zh[0] == zh[1] and zh[3] == zh[4] and zh[2] == 0                # Jev's clip merges the extremes


def test_two_level_uses_a13_seed_draw():
    A13 = C1._m("two_level")
    d = np.random.default_rng(3).normal(size=(30, 3))
    r_index = list(range(985, 1015))                                        # straddles the published 1,000
    got = C1.two_level(d, r_index)
    want = [np.mean(d[i, A13.seed_pick(3, r)]) for i, r in enumerate(r_index)]
    assert np.allclose(got, want)
    assert not np.allclose(got, d.mean(1))                                  # not the plain seed mean


def test_summarize_holm_and_seeds():
    rng = np.random.default_rng(4)
    rd = {"A": (0.05, rng.normal(0.05, 0.01, 1000),
                [(s, 0.05, rng.normal(0.05, 0.01, 1000)) for s in ("42", "43", "44")]),
          "B": (0.0, rng.normal(0.0, 0.01, 1000), [])}
    rows = C1.summarize(rd)
    A3 = C1._m("top_pairs")
    assert [r["p_holm"] for r in rows] == A3.holm([r["p"] for r in rows])
    assert rows[0]["k_above"] == 3 and rows[0]["verdict"] == "gain" and rows[0]["why_level"] == []
    assert rows[1]["verdict"] == "level, equivalent" and "95% interval includes zero" in rows[1]["why_level"]


def test_stability_rule():
    row = {"diff": iv(0.05, 0.02, 0.08), "ci90": iv(0.05, 0.025, 0.075), "per_seed": [], "p_holm": 0.001,
           "verdict": "gain"}
    far = {"lo": 0.001, "hi": 0.001, "lo90": 0.001, "hi90": 0.001, "seeds": []}
    rep = [{"verdict": "gain"}] * 10
    assert C1.stability(row, row, rep, far)["stable"]
    near = {**far, "lo": 0.015}                                             # 0.02 is within 2 SEs of zero
    s = C1.stability(row, row, rep, near)
    assert not s["stable"] and "within 2 Monte Carlo SEs of a cut" in s["reasons"]
    s = C1.stability(row, row, rep[:9] + [{"verdict": "level, inconclusive"}], far)
    assert not s["stable"] and "replicates differ" in s["reasons"]
    s = C1.stability({**row, "verdict": "level, inconclusive"}, row, rep, far)
    assert not s["stable"] and "10,000 resamples differ from the published 1,000" in s["reasons"]


@pytest.mark.skipif(not (OUT / "combined_baseline.json").exists(), reason="C1 not run yet")
def test_saved_report_is_consistent():
    res = json.loads((OUT / "combined_baseline.json").read_text(encoding="utf-8"))
    md = (OUT / "combined_baseline.md").read_text(encoding="utf-8")
    assert res["resamples"] == 10_000 and res["published_resamples"] == 1000 and res["threshold"] == 0.03
    assert len(res["checks"]["passed"]) == 5 and res["checks"]["training_refit_max_abs_diff"] <= 1e-9
    A3 = C1._m("top_pairs")
    for arm in C1.ARMS:
        rows = res["arms"][arm]["rows"]
        assert [r["model"] for r in rows] == [r[0] for r in C1.ROWS]
        assert [r["p_holm"] for r in rows] == A3.holm([r["p"] for r in rows])
        for r in rows:
            assert r["verdict"] == C1.verdict(r["diff"], r["per_seed"], r["p_holm"], r["diff"]["point"], r["ci90"])
            assert abs(r["combined"] - r["refitted_baseline"] - r["diff"]["point"]) < 1e-12
            assert r["diff"]["lo"] <= r["diff"]["point"] <= r["diff"]["hi"] or r["diff"]["dropped"] > 0
            assert len(r["per_seed"]) == (3 if r["model"] in ("Kev-4B (binary head)", "Kev-4B (six-way head)",
                                                                 "CodeBERT CE") else 0)
            assert "stability" in r and set(r["stability"]["replicates"]) <= {"gain", "loss", "level, equivalent",
                                                                              "level, inconclusive"}
            assert f"| {r['model']} |" in md and r["verdict"] in md
    assert res["sentence"] == C1.headline(res["arms"]["primary"]["rows"]) and res["sentence"] in md
    for path in (OUT / "combined_baseline.md", OUT / "combined_baseline.json", OUT / "PREREG.md"):
        text = path.read_text(encoding="utf-8")
        for word in ("issue", "T4", "A22"):
            assert word not in text, (path.name, word)
