"""Write-up A18: the oracle and random references on hand-built labels, coverage at error against the library and its
closed form, T9's rule and curve, the published-value check, and the saved report's consistency and wording."""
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


A18 = _load("risk_coverage")
OUT = ROOT / "results" / "risk_coverage"


def test_oracle_and_random_on_hand_built_labels():
    correct = np.array([1, 0, 1, 1, 0], float)                 # 3 of 5 correct
    assert np.allclose(A18.oracle_risk(correct), [0, 0, 0, 1 / 4, 2 / 5])
    assert np.allclose(A18.random_risk(correct), [2 / 5] * 5)
    assert A18.coverage_at(A18.oracle_risk(correct), 0.0) == 3 / 5
    assert A18.coverage_at(A18.oracle_risk(correct), 0.25) == 4 / 5
    assert A18.coverage_at(A18.random_risk(correct), 0.39) == 0.0
    assert A18.coverage_at(A18.random_risk(correct), 0.40) == 1.0


def test_coverage_matches_the_library_and_the_oracle_closed_form():
    from src.eval.metrics import coverage_at_risk, risk_coverage
    rng = np.random.default_rng(0)
    for _ in range(30):
        n = int(rng.integers(50, 400))
        conf = rng.random(n)
        correct = (rng.random(n) < rng.uniform(0.6, 0.99)).astype(float)
        for e in (0.005, 0.01, 0.02, 0.05, 0.1):
            assert A18.coverage_at(risk_coverage(conf, correct), e) == coverage_at_risk(conf, correct, e)
            k = min(n, int(np.floor(correct.sum() / (1 - e) + 1e-9)))
            assert A18.coverage_at(A18.oracle_risk(correct), e) == pytest.approx(k / n)
        assert np.all(A18.oracle_risk(correct) <= risk_coverage(conf, correct) + 1e-12)   # no order beats the oracle


def test_rule_and_curve_are_t9s():
    T9 = _load("decisions")
    rng = np.random.default_rng(1)
    p = rng.random(500)
    p[:20] = 0.5                                              # the threshold itself labels flaky
    y = (rng.random(500) < 0.2).astype(int)
    for a, b in zip(A18.selective(p, y), T9.selective(p, y)):
        assert np.array_equal(a, b)
    from src.eval.metrics import risk_coverage
    assert A18.curve(risk_coverage(*A18.selective(p, y))) == T9.curve(p, y)


def test_evaluate_orders_the_references():
    rng = np.random.default_rng(2)
    p, y = rng.random(800), (rng.random(800) < 0.15).astype(int)
    r = A18.evaluate(p, y, (0.05, 0.1))
    assert r["aurc_oracle"] <= r["aurc"]
    assert r["aurc_random"] == pytest.approx(r["risk_full_coverage"])
    for e in (0.05, 0.1):
        assert r[f"coverage_at_{e:g}"] <= r[f"oracle_coverage_at_{e:g}"]
        assert r[f"random_coverage_at_{e:g}"] == (1.0 if r["risk_full_coverage"] <= e else 0.0)


def test_references_differ_from_the_model_on_hand_built_orders():
    y = np.zeros(10, int)
    worst = np.r_[[0.95, 0.95], [0.2] * 8]                   # the two most confident labels are the two wrong ones
    r = A18.evaluate(worst, y, (0.1,))
    assert r["coverage_at_0.1"] == 0.0 and r["random_coverage_at_0.1"] == 0.0
    assert r["oracle_coverage_at_0.1"] == 0.8                # 8 correct first: 8 / 0.9 -> 8 of 10
    best = np.r_[[0.05] * 8, [0.6, 0.6]]                     # the two wrong labels are the least confident
    r = A18.evaluate(best, y, (0.1,))
    assert r["coverage_at_0.1"] == 0.8 and r["oracle_coverage_at_0.1"] == 0.8
    assert r["random_coverage_at_0.1"] == 0.0                # full-coverage error 0.2 > 0.1


def test_check_t9_flags_a_mismatch():
    row = {"aurc": 0.1, "risk_full_coverage": 0.03, "coverage_at_0.01": 0.4, "curve": {"risk": [0.0, 0.01]}}
    t9 = {"models": {"kev4b": {"per_seed": {"42": {"raw": dict(row)}}}},
          "reference": {"length_only": dict(row)}}
    assert A18.check_t9({"Kev-4B": {"42": {"raw": row}}}, row, t9) == []
    off = {**row, "coverage_at_0.01": 0.4 + 1e-6}
    assert A18.check_t9({"Kev-4B": {"42": {"raw": off}}}, row, t9)
    bent = {**row, "curve": {"risk": [0.0, 0.02]}}
    assert A18.check_t9({"Kev-4B": {"42": {"raw": bent}}}, row, t9)


@pytest.mark.skipif(not (OUT / "risk_coverage.json").exists(), reason="A18 not run yet")
def test_saved_report_is_consistent():
    res = json.loads((OUT / "risk_coverage.json").read_text(encoding="utf-8"))
    md = (OUT / "risk_coverage.md").read_text(encoding="utf-8")
    assert (OUT / "risk_coverage.png").exists() and len(res["checks"]) == 2
    assert res["flakebench"]["risks"] == [0.005, 0.01, 0.02] and res["idoft"]["risks"] == [0.05, 0.1]
    for ds in ("flakebench", "idoft"):
        d = res[ds]
        assert [m[1] for m in A18.MODELS[ds]] == list(d["summary"])
        for name, by in d["summary"].items():
            for m in A18.METHODS:
                r = by[m]
                for e in d["risks"]:
                    assert r[f"coverage_at_{e:g}"]["mean"] <= r[f"oracle_coverage_at_{e:g}"]["mean"] + 1e-12
                    assert r[f"random_coverage_at_{e:g}"]["mean"] in (0.0, 1.0)
                assert f"| {name} |" in md
                seeds = d["rows"][name]
                assert r["aurc"]["mean"] == pytest.approx(np.mean([seeds[s][m]["aurc"] for s in seeds]))
    assert res["caption"] in md and "Risk = share of the automatically labelled tests whose label is wrong" in md
    for path in (OUT / "risk_coverage.md", OUT / "risk_coverage.json"):
        text = path.read_text(encoding="utf-8")
        for word in ("issue", "T4", "A22"):
            assert word not in text, (path.name, word)
