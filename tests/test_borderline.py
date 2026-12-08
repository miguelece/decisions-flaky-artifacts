"""Borderline intervals: the two-level draws extended past 1,000 resamples keep the published ones first, the Monte
Carlo SE of a bound, replicate 0 reproducing a 1,000-resample run, the stability rule, and the saved report's
consistency and wording."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

from src.eval.bootstrap import project_resamples

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("borderline", ROOT / "scripts" / "borderline.py")
borderline = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(borderline)
two_level = borderline.two_level
N = two_level.N_RESAMPLES


def _groups():
    return np.repeat(np.arange(12), np.arange(1, 13))       # 12 projects of 1..12 tests


def test_project_draws_keep_the_published_first_and_extend():
    g = _groups()
    idx, ws = two_level.project_draws(g)
    for r, pub in zip(range(N), project_resamples(g)):
        assert np.array_equal(idx[r], pub)
    assert np.array_equal(ws[3], np.bincount(idx[3], minlength=len(g)))
    assert np.array_equal(idx[N + 5], two_level.project_draws(g)[0][N + 5])          # fixed
    assert not np.array_equal(idx[N + 5], idx[N + 6])
    sizes = {len(np.unique(g[idx[r]])) for r in range(N, N + 50)}
    assert max(sizes) < 12                                                     # projects drawn with replacement


def test_seed_and_run_draws_past_the_published_ones():
    first = np.random.default_rng([two_level.DRAW_SEED, 3]).integers(0, 3, (N, 3))
    assert all(np.array_equal(two_level.seed_pick(3, r), first[r]) for r in (0, 1, N - 1))   # unchanged below N
    a = two_level.seed_pick(3, N + 7)
    assert np.array_equal(a, two_level.seed_pick(3, N + 7)) and a.shape == (3,) and set(a) <= {0, 1, 2}
    later = np.stack([two_level.seed_pick(3, r) for r in range(N, N + 200)])
    assert (later.min(1) != later.max(1)).any() and (later.min(1) == later.max(1)).any()
    runs = [two_level.run_pick("x:jev:test_only", r) for r in range(N, N + 200)]
    assert set(runs) == {0, 1} and runs == [two_level.run_pick("x:jev:test_only", r) for r in range(N, N + 200)]


def test_margin_pairing_repeats_within_each_block():
    perm = np.random.default_rng(7).permutation(N)
    assert np.array_equal(two_level.margin_pair(7, N), perm)
    assert np.array_equal(two_level.margin_pair(7, 20), perm[:20] % 20)                 # the two-level smoke-run pairing
    p = two_level.margin_pair(7, 3 * N)
    assert np.array_equal(p[:N], perm)
    for b in range(3):
        assert sorted(p[b * N:(b + 1) * N]) == list(range(b * N, (b + 1) * N))
    with pytest.raises(ValueError):
        two_level.margin_pair(7, N + 1)


def test_mcse_matches_the_normal_quantile_se():
    rng = np.random.default_rng(1)
    n, p = 10_000, 0.025
    from math import exp, pi, sqrt
    phi = exp(-1.959964 ** 2 / 2) / sqrt(2 * pi)
    want = sqrt(p * (1 - p) / n) / phi                                        # SE of the 2.5% quantile of N(0, 1)
    got = np.median([borderline.mcse(rng.normal(size=n), p) for _ in range(20)])
    assert abs(got - want) / want < 0.2
    assert np.isnan(borderline.mcse([np.nan, 1.0], p))


def _cells(n_tests):
    rng = np.random.default_rng(3)
    stat = lambda P, idx, w: float(np.mean(P[idx]))
    seeds = two_level.Model([two_level.Unit(rng.normal(0.02, 1, n_tests)) for _ in range(3)], "seeds")
    hosted = two_level.Model([two_level.Unit(rng.normal(0.01, 1, n_tests))], "runs")
    zero = lambda idx, w: 0.0
    return [two_level.Cell(("x", "seeds"), stat, seeds, ref=zero), two_level.Cell(("x", "hosted"), stat, hosted, ref=zero),
            two_level.Cell(("x", "none"), stat, hosted, ref=zero, verdict=False)]


def test_replicate_zero_is_the_published_run():
    g = _groups()
    idx, ws = two_level.project_draws(g)
    draws = lambda r: (idx[r], {"main": ws[r]})
    cells = _cells(len(g))
    one = two_level.summarize(cells[:2], *[x[:2] if i < 2 else x[:, :2] for i, x in
                                     enumerate(two_level.resample_all(cells, draws, len(g), 1, N))])
    got = []
    two_level.resample_all(cells, draws, len(g), 1, 2 * N, sink=lambda c, res: got.append(borderline.block_rows(c, res, 2 * N)))
    rows = got[0]
    assert [r["key"] for r in rows] == [["x", "seeds"], ["x", "hosted"]]      # verdict cells only
    for row, pub in zip(rows, one):
        r0 = row["replicates"][0]
        assert len(row["replicates"]) == 2
        for k in ("lo", "hi"):
            assert r0["old"][k] == pub["old"][k] and r0["new"][k] == pub["new"][k]
        assert [s["lo"] for s in r0["per_unit"]] == [s["lo"] for s in pub["per_unit"]]
        assert (r0["old_verdict"], r0["new_verdict"]) == (pub["old_verdict"], pub["new_verdict"])
        assert row["old"]["se_lo"] > 0 and row["new"]["se_hi"] > 0
        assert row["replicates"][1]["old"]["lo"] != r0["old"]["lo"]           # replicate 1 is new draws


def _row(lo, se, kind="runs", reps=("ahead",) * 10, units=None):
    s = {"point": 0.1, "lo": lo, "hi": 0.3, "se_lo": se, "se_hi": 0.01, "dropped": 0}
    row = {"key": ["sensitivities", "x"], "kind": kind, "units": 1, "old": s, "new": dict(s), "per_unit": units or [dict(s)],
           "replicates": [{"old_verdict": v, "new_verdict": v} for v in reps]}
    row["old_verdict"] = row["new_verdict"] = two_level.three(s)
    return row


def test_stability_rule():
    assert borderline.stability(_row(0.05, 0.001))["old"]["stable"]
    near = borderline.stability(_row(0.0015, 0.001))["old"]                           # lo within 2 MC SEs of zero
    assert not near["stable"] and near["possible"] == ["ahead", "level"]
    flips = borderline.stability(_row(0.05, 0.001, reps=("ahead",) * 9 + ("level",)))["new"]
    assert not flips["stable"] and flips["reasons"] == ["replicates differ"]
    moved = borderline.stability(_row(0.05, 0.001, reps=("level",) * 10))["old"]
    assert "10,000 resamples differ from the published 1,000" in moved["reasons"]
    # fine-tuned, 3/3: one seed's lo near zero can make it level; the seed-mean interval is not what the rule reads
    far, close = {"lo": 0.05, "hi": 0.3, "se_lo": 0.001, "se_hi": 0.01}, {"lo": 0.001, "hi": 0.3, "se_lo": 0.001,
                                                                          "se_hi": 0.01}
    ft = _row(0.05, 0.001, kind="seeds", units=[far, far, close])
    ft["units"] = 3
    assert borderline.possible("old", ft) == {"ahead", "level"}
    ft["per_unit"] = [far, far, far]
    ft["old"] = {**ft["old"], "lo": 0.0005}                                    # seed-mean lo near zero: irrelevant
    assert borderline.possible("old", ft) == {"ahead"} and borderline.possible("new", ft) == {"ahead"}


def test_borderline_tolerance():
    r0 = {"old": {"lo": 0.02, "hi": 0.3}, "new": {"lo": 0.02, "hi": 0.3}, "per_unit": [{"lo": 0.009, "hi": 0.3}]}
    assert borderline.borderline({"key": ["sensitivities", "x"], "replicates": [r0]})            # a per-seed bound counts
    r0["per_unit"][0]["lo"] = 0.6
    assert not borderline.borderline({"key": ["sensitivities", "x"], "replicates": [r0]})
    assert borderline.borderline({"key": ["budget_seeds", "b", "m", "raw", "top5_per_100"], "replicates": [r0]})   # 1.0 per 100
    assert not borderline.borderline({"key": ["budget_seeds", "b", "m", "raw", "auprc_fold"], "replicates": [r0]})


def test_saved_report_is_consistent():
    if not (borderline.OUT / "borderline.json").exists():
        pytest.skip("borderline report not run")
    r = json.loads((borderline.OUT / "borderline.json").read_text(encoding="utf-8"))
    assert r["checked_against_published"] and set(r["resamples"]) == set(two_level.PARTS)
    assert all(v == borderline.RESAMPLES for v in r["resamples"].values())
    assert all(e is not None for e in r["examples"].values())
    assert len(r["not_stable"]) == sum(c["not_stable"] for c in r["summary"].values())
    for x in r["not_stable"]:
        assert not x["stable"] and any(s["reasons"] for s in x["stability"].values())
        assert x["stability"]["old"]["published"] in ("ahead", "level", "behind") and "primary" in x
    md = (borderline.OUT / "borderline.md").read_text(encoding="utf-8")
    if any(x["primary"] is False for x in r["not_stable"]):
        assert "secondary column" in md
