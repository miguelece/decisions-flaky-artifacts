"""The figure data, checked by hand (bin merging, seed averaging, the series each figure reads)."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("figures", ROOT / "scripts" / "figures.py")
figures = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(figures)


def _rows(ns, scores, rates):
    return [{"bin": i, "n": n, "mean_score": s, "observed": o, "small": n < 10}
            for i, (n, s, o) in enumerate(zip(ns, scores, rates))]


def test_merge_small_by_hand():
    # n 3, 8, 12, 2, 15, 4: 3+8 = 11 is emitted as bins 0-1; 12 alone; 2+15 = 17 as bins 3-4; the trailing 4 goes
    # into the previous row (bins 3-5, n 21).
    rows = _rows([3, 8, 12, 2, 15, 4], [0.1, 0.2, 0.3, 0.4, 0.5, 0.6], [0.0, 0.5, 0.25, 1.0, 0.2, 0.0])
    out = figures.merge_small(rows, min_n=10)
    assert [r["bins"] for r in out] == [[0, 1], [2], [3, 4, 5]]
    assert [r["n"] for r in out] == [11, 12, 21]
    assert out[0]["mean_score"] == pytest.approx((3 * 0.1 + 8 * 0.2) / 11)
    assert out[0]["observed"] == pytest.approx(4 / 11)
    assert out[2]["mean_score"] == pytest.approx((2 * 0.4 + 15 * 0.5 + 4 * 0.6) / 21)
    assert out[2]["observed"] == pytest.approx((2 * 1.0 + 15 * 0.2) / 21)
    assert sum(r["n"] for r in out) == 44


def test_merge_small_keeps_a_bin_of_exactly_min_n():
    out = figures.merge_small(_rows([10, 12], [0.1, 0.2], [0.0, 0.5]), min_n=10)
    assert [r["bins"] for r in out] == [[0], [1]]


def test_merge_small_all_small_keeps_one_row():
    out = figures.merge_small(_rows([2, 3], [0.1, 0.9], [0.0, 1.0]), min_n=10)
    assert len(out) == 1 and out[0]["n"] == 5 and out[0]["observed"] == pytest.approx(0.6)


def test_reliability_keeps_every_prediction():
    rng = np.random.default_rng(0)
    p = rng.beta(0.5, 5, 500)
    y = (rng.random(500) < p).astype(float)
    r = figures.reliability(p, y)
    assert sum(b["n"] for b in r["bins"]) == 500 and all(b["n"] >= 10 for b in r["bins"])
    assert sum(b["observed"] * b["n"] for b in r["bins"]) == pytest.approx(y.sum())


def test_top_label():
    conf, correct = figures.top_label(np.array([[0.7, 0.2, 0.1], [0.1, 0.3, 0.6]]), np.array([0, 1]))
    assert conf.tolist() == [0.7, 0.6] and correct.tolist() == [1.0, 0.0]


def test_prevalence_lines_mean_and_widest_interval():
    def cell(mean, lo, hi):
        return {"methods": {"raw": {"ece_flaky_class": {"mean": mean, "lo": lo, "hi": hi}}}}
    # "1e-05" is how json writes a small share (str(1e-05)); as a string it sorts after "0.5"
    model = {"per_seed": {"42": {"per_share": {"0.5": cell(0.4, 0.3, 0.5), "1e-05": cell(0.1, 0.05, 0.2)}},
                          "43": {"per_share": {"0.5": cell(0.2, 0.1, 0.6), "1e-05": cell(0.3, 0.2, 0.25)}}}}
    lines = figures.prevalence_lines(model)["raw"]
    assert lines["shares"] == [1e-05, 0.5]                    # numeric order, not string order
    assert lines["mean"] == pytest.approx([0.2, 0.3])
    assert lines["lo"] == [0.05, 0.1] and lines["hi"] == [0.25, 0.6]


def test_mean_curve_drops_the_single_test_point_and_averages_seeds():
    grid = [0.0, 0.5, 1.0]
    per_seed = {"42": {"raw": {"curve": {"coverage": grid, "risk": [1.0, 0.2, 0.4]}}},
                "43": {"raw": {"curve": {"coverage": grid, "risk": [0.0, 0.0, 0.2]}}}}
    c = figures.mean_curve(per_seed, "raw")
    assert c["coverage"] == [0.5, 1.0] and c["risk"] == pytest.approx([0.1, 0.3])
    per_seed["43"]["raw"]["curve"]["coverage"] = [0.0, 0.4, 1.0]
    with pytest.raises(ValueError):
        figures.mean_curve(per_seed, "raw")


def test_category_points_use_auprc_among_flaky_tests():
    v = {"point": 0.5, "lo": 0.4, "hi": 0.6}
    fb = {"facts": {"time": {"base_rate": 0.004, "base_rate_flaky": 0.12},
                    "test order dependency": {"base_rate": 0.01, "base_rate_flaky": 0.33}},
          "models": {"Jev": {"raw": {"time|auprc": {**v, "point": 0.1}, "time|auprc_flaky_only": v,
                                     "test order dependency|auprc": {**v, "point": 0.1},
                                     "test order dependency|auprc_flaky_only": v}},
                     "Length-only": {"raw": {}}}}
    pts = figures.category_points(fb, "raw")
    assert [(n, c, b, p["point"]) for n, c, b, p in pts] == [("Jev", "time", 0.12, 0.5),
                                                              ("Jev", "test order dependency", 0.33, 0.5)]
    rf = {"facts": {"OD": {"base_rate": 0.13, "base_rate_flaky": 0.13}},
          "models": {"Jev": {"bcts": {"OD|auprc": v}}}}
    assert figures.category_points(rf, "bcts") == [("Jev", "OD", 0.13, v)]
    assert figures.category_points(rf, "raw") == []


def test_margin_rows_keep_models_without_flakebench():
    m = {"point": 0.1, "lo": 0.0, "hi": 0.2}
    margins = {"raw": {"rows": {"FlakyLens focal": {"flakebench": None, "reproflake": {"margin": m}},
                           "Jev": {"flakebench": {"margin": {**m, "point": 0.4}}, "reproflake": {"margin": m}}}}}
    assert figures.margin_rows(margins, "raw") == [("FlakyLens focal", None, m), ("Jev", {**m, "point": 0.4}, m)]


@pytest.mark.skipif(not figures.S_JSON.exists() or not figures.PER_CATEGORY_JSON.exists()
                    or not figures.PREV_JSON.exists() or not figures.DEC_JSON.exists(), reason="saved results absent")
def test_main_on_saved_results_with_stand_in_predictions(tmp_path):
    rng = np.random.default_rng(1)
    p = rng.random(200)
    y = (rng.random(200) < p).astype(float)
    d = {"raw": (p, y), "calibrated": (p, y), "calibration": "platt"}
    stand_in = {"FlakeBench detection, P(flaky)": {"Kev-4B": {"42": d}, "Jev": {"zero-shot": d}},
                "ReproFlake four-way, top-label confidence": {"Kev-4B": {"42": d}, "Jev": {"zero-shot": d}}}
    out = figures.main(tmp_path, reliability_data=stand_in)
    for f in figures.FIGURES:
        assert (tmp_path / f).stat().st_size > 10_000
    assert (tmp_path / "figures.json").exists() and (tmp_path / "figures.md").exists()
    # G1 plots S1's numbers unchanged (the working notes: Kev-4B raw FlakeBench margin +0.459)
    assert out["margins"]["raw"]["Kev-4B"]["flakebench"]["point"] == pytest.approx(0.459, abs=5e-4)
    assert out["margins"]["raw"]["FlakyLens focal"]["flakebench"] is not None    # FL release
    # every model each figure should show is there
    assert set(out["prevalence"]) == {"codebert_ce", "kev4b", "codebert_ce_balanced", "kev4b_balanced", "clef",
                               "clef-flash", "jev"}
    assert set(out["risk_coverage"]["primary"]) == set(figures.DECISION_NAMES.values())
    assert {r["model"] for r in out["category_auprc"]["ReproFlake"]["raw"]} == set(figures.STYLE)
    assert {r["model"] for r in out["category_auprc"]["FlakeBench"]["bcts"]} == set(figures.STYLE)    # FlakyLens focal too (FL release)
