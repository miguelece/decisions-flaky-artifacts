"""The FL release's RQ1 detection comparisons (project decisions of 2026-11-24): the shared Holm, p-value and
equivalence helpers against A3's and A23's own, the decision on hand-built rows, the FL check, and the saved report."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


FR = _load("decision_rule")
R = _load("rq1_specialized_pairs")


def test_helpers_are_a3s_and_a23s():
    A3, A23 = _load("top_pairs"), _load("equivalence")
    rng = np.random.default_rng(1)
    for _ in range(20):
        d = rng.normal(rng.normal(0, 0.02), 0.02, 500)
        assert FR.p_two_sided(d) == A3.p_two_sided(d)
    ps = [0.01, None, 0.04, 0.03, 0.5]
    assert FR.holm(ps) == A3.holm(ps)
    for ci90, ci95 in (([-0.01, 0.01], [-0.02, 0.02]), ([0.01, 0.05], [0.005, 0.06]), ([-0.04, 0.01], [-0.05, 0.02]),
                       ([-0.025, 0.025], [-0.035, 0.035])):
        assert FR.equivalence(ci90, ci95, 0.03) == A23.verdict(ci90, ci95, 0.03)
    assert FR.equivalence([-0.025, 0.025], [-0.035, 0.035], 0.03) == "equivalent"   # the 90% interval decides


def _row(kind, p, verdict, lo, hi, ci90):
    return {"key": ["RQ1", "flakebench", kind, "m", "r", "auprc_fold"], "p": p, "new": {"lo": lo, "hi": hi},
            "ci90": ci90, "final": {"verdict": verdict, "stable": True}}


def test_decide_on_hand_built_rows():
    rows = [_row("3b", 0.01, "ahead", 0.01, 0.08, [0.02, 0.07]),      # ahead; Holm 0.02
            _row("3b", 0.001, "level", 0.001, 0.05, [0.005, 0.045]),  # level on 3/3, though p and the interval say not
            _row("3b", 0.6, "level", -0.01, 0.01, [-0.008, 0.008]),
            _row("3", 0.2, "level", -0.04, 0.02, [-0.034, 0.016])]
    out = R.decide(rows, "flakebench")
    assert [r["p_holm"] for r in out] == [0.02, 0.003, 0.6, 0.2]      # Holm over the three 3b rows only
    assert [r["holm"] for r in out] == [True, False, False, False]    # a level verdict never reads "after Holm"
    assert [r["equivalence"] for r in out] == ["different", "different", "equivalent", "inconclusive"]
    assert out[0]["reading"] == "ahead after Holm"
    assert out[1]["reading"].startswith("level; the seed mean's interval excludes zero")
    assert out[2]["reading"] == "level, equivalent" and out[3]["reading"] == "level, inconclusive"


def test_check_fl_uses_the_first_thousand():
    fl = {"detection": {"minus CodeBERT CE": {"FlakyLens focal (binary head)": {"auprc_fold": {
        "diff": {"point": -0.008, "lo": -0.04, "hi": 0.02}}}}}}
    row = {"key": ["RQ1", "flakebench", "3"], "point": -0.008, "old": {"lo": -0.05, "hi": 0.03},
           "replicates": [{"old": {"lo": -0.04, "hi": 0.02}}]}
    assert R.check_fl([row], fl) == []
    row["replicates"][0]["old"]["lo"] = -0.041
    assert len(R.check_fl([row], fl)) == 1


@pytest.mark.skipif(not (R.OUT / "rq1.json").exists(), reason="not run yet")
def test_saved_report():
    r = json.loads((R.OUT / "rq1.json").read_text(encoding="utf-8"))
    assert r["fl_check"] == "passed" and r["resamples"] == FR.RESAMPLES
    n = {ds: sum(x["key"][1] == ds for x in r["rows"]) for ds in ("flakebench", "idoft")}
    assert n == {"flakebench": 2 * 7 + 1, "idoft": 2 * 6}
    for ds in ("flakebench", "idoft"):
        table = [x for x in r["rows"] if x["key"][1] == ds and x["key"][2] == "3b"]
        assert [x["p_holm"] for x in table] == FR.holm([x["p"] for x in table])
    md = (R.OUT / "rq1.md").read_text(encoding="utf-8")
    assert md == R.render(r)
    assert not [w for w in R.BARRED if w in md + json.dumps(r)]
