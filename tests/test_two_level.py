"""Two-level intervals: weighted calibration refits, the seed and run draws, seed pairing, the verdict rules, and the
saved report's consistency and wording."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

from src.calibration.posthoc import BiasCorrectedTS, PlattScaling

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("two_level", ROOT / "scripts" / "two_level.py")
two_level = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(two_level)
OUT = ROOT / "results/two_level"


def _unit(kind, k=4, n_val=60, n_test=30, seed=0):
    """A one-fold unit whose validation rows are panel rows 0..n_val-1 and test rows the next n_test."""
    rng = np.random.default_rng(seed)
    zv, zt = rng.normal(size=(n_val, k)), rng.normal(size=(n_test, k))
    yv = rng.integers(0, k, n_val)
    vr, tr = np.arange(n_val), np.arange(n_val, n_val + n_test)
    cal = (PlattScaling() if kind == "platt" else BiasCorrectedTS(fix_absent=True)).fit(zv, yv, [f"v{i}" for i in vr])
    p = cal.apply(zt, [f"t{i}" for i in tr])
    P = np.zeros(n_val + n_test) if kind == "platt" else np.zeros((n_val + n_test, k))
    P[tr] = p[:, 1] if kind == "platt" else p
    return two_level.Unit(P, kind, [(vr, zv, yv, tr, zt)], binary=kind == "platt"), (zv, yv, zt, tr)


@pytest.mark.parametrize("kind,k", [("bcts", 4), ("platt", 2)])
def test_refit_with_unit_weights_is_the_published_fit(kind, k):
    u, _ = _unit(kind, k)
    assert two_level.check_refit(u, "synthetic") < 1e-9
    n = len(u.P)
    np.testing.assert_allclose(u.refit({"main": np.ones(n)}), u.refit(None), atol=1e-12)


def test_weights_count_validation_rows_like_duplicated_tests():
    u, (zv, yv, zt, tr) = _unit("bcts")
    w = np.ones(len(u.P))
    w[:20], w[20:30] = 3, 0                       # rows 0-19 drawn three times, rows 20-29 not drawn
    rep = np.repeat(np.arange(len(yv)), w[:len(yv)].astype(int))
    ids = [f"d{i}" for i in range(len(rep))]      # distinct ids: the public fit refuses duplicates
    want = BiasCorrectedTS(fix_absent=True).fit(zv[rep], yv[rep], ids).apply(zt, [f"t{i}" for i in tr])
    got = u.refit({"main": w})[tr]
    np.testing.assert_allclose(got, want, atol=1e-10)
    assert np.abs(got - u.P[tr]).max() > 1e-4    # a refit that ignored the weights would return the published fit


def test_platt_refit_without_both_classes_is_dropped():
    u, (_, yv, _, _) = _unit("platt", k=2)
    w = np.zeros(len(u.P))
    w[np.flatnonzero(yv == 1)] = 1                # only flaky validation rows drawn
    assert u.refit({"main": w}) is None


def test_seed_and_run_draws_are_fixed_and_shared():
    a, b = two_level.seed_pick(3, 7), two_level.seed_pick(3, 7)
    assert np.array_equal(a, b) and a.shape == (3,) and set(a) <= {0, 1, 2}
    draws = np.stack([two_level.seed_pick(3, r) for r in range(two_level.N_RESAMPLES)])
    assert (draws.min(1) != draws.max(1)).any() and (draws.min(1) == draws.max(1)).any()   # with replacement
    runs = [two_level.run_pick("x:jev:test_only", r) for r in range(200)]
    assert set(runs) == {0, 1} and runs == [two_level.run_pick("x:jev:test_only", r) for r in range(200)]
    assert runs != [two_level.run_pick("x:jev:sentence", r) for r in range(200)]


def _const_stat(P, idx, w):
    return float(P[0])


def test_arms_of_one_model_stay_paired_by_seed():
    a = two_level.Model([two_level.Unit(np.array([v])) for v in (1.0, 5.0, 9.0)], "seeds")
    b = two_level.Model([two_level.Unit(np.array([v - 0.5])) for v in (1.0, 5.0, 9.0)], "seeds")
    cell = two_level.Cell(("x",), _const_stat, a, b=b)
    ev = two_level.Evaluator([cell])
    one = {"main": np.ones(1)}
    news = [ev.run(r, np.zeros(1, int), one)[0][0] for r in range(50)]
    assert np.allclose(news, 0.5)                 # unpaired draws would spread the difference over -8 ... +9
    singles = [two_level.Evaluator([two_level.Cell(("y",), _const_stat, a)]).run(r, np.zeros(1, int), one)[0][0] for r in range(50)]
    assert len(set(np.round(singles, 9))) > 1     # the seed draw does move a single model's mean


def test_run_one_is_the_point_and_runs_are_drawn():
    m = two_level.Model([two_level.Unit(np.array([0.0])), two_level.Unit(np.array([1.0]))], "runs", "k")
    ev = two_level.Evaluator([two_level.Cell(("j",), _const_stat, m)])
    point, _, _ = ev.run(None, np.zeros(1, int), {"main": np.ones(1)})
    assert point[0] == 0.0
    assert {ev.run(r, np.zeros(1, int), {"main": np.ones(1)})[0][0] for r in range(40)} == {0.0, 1.0}


def test_verdict_rules():
    up, span, down = {"lo": 0.1, "hi": 0.5}, {"lo": -0.1, "hi": 0.5}, {"lo": -0.5, "hi": -0.1}
    seeds = two_level.Cell(("s",), _const_stat, two_level.Model([two_level.Unit(np.zeros(1))] * 3, "seeds"))
    hosted = two_level.Cell(("h",), _const_stat, two_level.Model([two_level.Unit(np.zeros(1))], "runs"))
    assert two_level.old_verdict(seeds, [up, up, up]) == "ahead" and two_level.old_verdict(seeds, [up, up, span]) == "level"
    assert two_level.old_verdict(seeds, [down] * 3) == "behind"
    assert two_level.old_verdict(hosted, [up]) == "ahead" and two_level.old_verdict(hosted, [span]) == "level"
    assert (two_level.three(up), two_level.three(span), two_level.three(down)) == ("ahead", "level", "behind")
    # new rule: the two-level interval, and for fine-tuned models 3/3 as well (project decision, 2026-11-03)
    assert two_level.new_verdict(seeds, up, [up, up, up]) == "ahead"
    assert two_level.new_verdict(seeds, up, [up, up, span]) == "level"            # 2/3 does not loosen a verdict
    assert two_level.new_verdict(seeds, span, [up, up, up]) == "level"            # a wider interval can still drop one
    assert two_level.new_verdict(seeds, down, [down] * 3) == "behind"
    assert two_level.new_verdict(hosted, up, [span]) == "ahead"                   # one run: the interval decides
    assert two_level.new_verdict(hosted, span, [up]) == "level"


def _saved():
    if not (OUT / "two_level.json").exists():
        pytest.skip("two-level report not run")
    return json.loads((OUT / "two_level.json").read_text(encoding="utf-8"))


def test_saved_report_is_consistent():
    r = _saved()
    assert r["resamples"] == two_level.N_RESAMPLES and set(r["parts"]) == set(two_level.PARTS)
    assert all(c["old_verdict"] != c["new_verdict"] for c in r["changed"])
    # under the interval-and-3/3 rule a fine-tuned verdict can only become level
    assert all(c["new_verdict"] == "level" for c in r["changed"] if c["kind"] == "seeds" and c["units"] > 1)
    assert sum(s["changed"] for s in r["summary"].values()) == len(r["changed"])
    rows = [x for p in two_level.PARTS for x in json.loads((OUT / f"{p}.json").read_text(encoding="utf-8"))["rows"]]
    unchanged = 0
    for x in rows:
        assert x["new"]["point"] == x["old"]["point"] == x["point"]       # points stay the published ones
        method = x["key"][5] if x["key"][0] == "category_transfer" else x["key"][3]
        if x["kind"] in ("runs", "fixed") and not x["run_term"] and method == "raw":
            # nothing to draw or refit (one run or a fixed baseline, raw scores): the interval cannot move
            assert (x["new"]["lo"], x["new"]["hi"]) == (x["old"]["lo"], x["old"]["hi"]), x["key"]
            unchanged += 1
    assert unchanged > 10
