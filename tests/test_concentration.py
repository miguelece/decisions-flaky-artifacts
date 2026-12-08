"""Write-up A27: per-test budget inclusion against F6's Budget (ties at the cut), top-1 credit against F6's topk_stats,
the top-project lists and shares, drop-one by weight, and the saved report's consistency and wording."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


A27 = _load("concentration")


@pytest.fixture(scope="module")
def F6():
    return _load("usefulness")


def test_inclusion_matches_f6_budget_with_ties_at_the_cut(F6):
    rng = np.random.default_rng(0)
    for _ in range(50):
        n = int(rng.integers(20, 200))
        score = rng.integers(0, 8, n).astype(float)           # heavy ties
        y = (rng.random(n) < 0.3).astype(float)
        for frac in (0.01, 0.05, 0.1, 0.5):
            inc = A27.inclusion(score, frac)
            assert np.isclose(inc.sum(), frac * n)
            assert np.isclose((inc * y).sum(), F6.Budget(score).found(y, np.ones(n), frac)[0])
            assert np.all((inc >= 0) & (inc <= 1))
            tied = [np.unique(inc[score == v]).size for v in np.unique(score)]
            assert max(tied) == 1                                # a tied group shares one inclusion


def test_top1_credit_matches_f6_topk(F6):
    rng = np.random.default_rng(1)
    P = rng.dirichlet(np.ones(4), 300)
    P[:20, 1:] = 0.25                                            # ties
    y = rng.integers(0, 4, 300)
    cats = [1, 2, 3]
    credit = A27.top1_credit(P, y, cats)
    flaky = np.isin(y, cats).astype(float)
    want = F6.topk_stats(P, y, cats, flaky, np.ones(300))["top1"]
    assert np.isclose(credit[flaky > 0].mean(), want) and np.all(credit[flaky == 0] == 0)


def test_top_projects_ranks_sums_and_shares():
    groups = np.array(["a", "b", "b", "c", "c", "c", "d"])
    t = A27.top_projects(groups, np.array([1, 1, 1, 1, 1, 0, 2.0]), k=2)
    assert [r["project"] for r in t["rows"]] == ["b", "c"]                 # 2, 2 (ties by name), then d 2 left out
    assert t["total"] == 7 and t["projects"] == 4
    assert np.isclose(t["top_share"], 4 / 7) and np.isclose(t["rows"][0]["share"], 2 / 7)


def test_drop_one_zeroes_only_that_project():
    groups = np.array(["a", "a", "b", "c"])
    v = np.array([1.0, 3.0, 5.0, 7.0])
    stat = lambda w: float(np.sum(w * v) / np.sum(w))
    d = A27.drop_one(["a", "c"], groups, stat)
    assert np.isclose(d["all"], 4.0)
    assert np.isclose(d["projects"]["a"]["without"], 6.0) and np.isclose(d["projects"]["a"]["change"], 2.0)
    assert np.isclose(d["projects"]["c"]["without"], 3.0)


def test_saved_report_is_consistent():
    if not (A27.OUT / "concentration.json").exists():
        pytest.skip("A27 not run")
    r = json.loads((A27.OUT / "concentration.json").read_text(encoding="utf-8"))
    assert r["check"] <= A27.CHECK_TOL and len(r["checks"]) == 14
    assert r["flakebench"]["n_flaky"] == 276 and r["idoft"]["n_flaky"] == 3128 and r["e9"]["n"] == 438
    for ds in ("flakebench", "idoft"):
        assert r[ds]["lists"]["flaky tests"]["total"] == r[ds]["n_flaky"]
        for L in r[ds]["lists"].values():
            assert np.isclose(sum(x["share"] for x in L["rows"]), L["top_share"])
    text = (A27.OUT / "concentration.md").read_text(encoding="utf-8") + (A27.OUT / "concentration.json").read_text(encoding="utf-8")
    for word in ("issue", "T4", "A22"):
        assert word not in text, word
