"""ReproFlake on ID/OD/TD macro-F1: the floor draws, NIO per fold, the sentence, and the saved output against the
write-up statistics' margins and the per-category results."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("reproflake_idodtd", ROOT / "scripts" / "reproflake_idodtd.py")
idodtd = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(idodtd)


def _panel():
    labels = ["ID", "OD", "NIO", "TD"]
    y = np.array([0, 0, 0, 1, 2, 2, 3, 0, 1, 2])
    fold = np.array([1, 1, 1, 1, 1, 2, 2, 2, 2, 2])
    train = {1: np.array([6.0, 2, 0, 2]), 2: np.array([5.0, 3, 1, 1])}
    return idodtd.per_category.Panel("toy", labels, [0, 1, 2, 3], [f"t{i}" for i in range(10)], y, fold, ["p"] * 10, train,
                       fix_absent=True, secondary_exclude=2)


def test_drawn_excluding_matches_prior_draws_floor():
    p = _panel()
    draws = idodtd.drawn_excluding(p, 2, n_draws=200, seed=7)
    assert (draws[:, p.y == 2] == -1).all() and set(np.unique(draws[:, p.y != 2])) <= {0, 1, 3}
    keep = p.flaky & (p.y != 2)
    bank = idodtd.statistics.F1Bank(draws, p.y, keep, [0, 1, 3])
    want = idodtd.per_category.prior_draws(p, n_draws=200, seed=7, exclude=2)["drawn_macro_f1"]["mean"]
    assert bank.macro(np.ones(10)).mean() == pytest.approx(want, abs=1e-12)


def test_nio_per_fold_counts_and_undefined_folds():
    p = _panel()
    P = np.zeros((10, 4))
    P[np.arange(10), [0, 0, 2, 1, 2, 0, 3, 0, 1, 2]] = 1.0         # fold 1: one NIO hit, one false NIO
    models = {"M": {"per_seed": {42: {"raw": P, "bcts": P}}}}
    out = idodtd.nio_per_fold(models, p)["M"]["raw"]
    assert out[1]["n_nio"] == 1 and out[1]["predicted"] == 2 and out[1]["f1"] == pytest.approx(2 / 3)
    assert out[2]["n_nio"] == 2 and out[2]["f1"] == pytest.approx(2 * 1 / (1 + 2))
    p.y = np.where(p.y == 2, 0, p.y)
    assert idodtd.nio_per_fold(models, p)["M"]["raw"][1]["f1"] is None


def _v(x, lo, hi):
    return {"point": x, "lo": lo, "hi": hi}


def test_sentence_reports_a_tie_when_the_paired_interval_includes_zero():
    m = lambda x: {"idodtd": {"value": _v(x, 0, 1)}}
    r = {"ranks": {meth: {"idodtd": {"Kev-4B": 1, "Jev": 2, "Clef": 3}} for meth in ("raw", "bcts")},
         "margins": {meth: {"Kev-4B": m(0.579), "Jev": m(0.578), "Clef": m(0.549)} for meth in ("raw", "bcts")},
         "pairs": {"bcts": {"Jev": {"idodtd": {"diff": _v(0.001, -0.05, 0.06), "k_ahead": 0, "k_behind": 0}}}}}
    s = idodtd.sentence(r)
    assert "Kev-4B 0.579 > Jev 0.578 > Clef 0.549" in s and "no model is ahead" in s and "+0.001" in s
    r["pairs"]["bcts"]["Jev"]["idodtd"]["diff"] = _v(0.05, 0.01, 0.09)
    assert "the order holds" in idodtd.sentence(r)


def test_saved_output_reproduces_margins_and_per_category():
    out = ROOT / "results/reproflake_idodtd/reproflake_idodtd.json"
    if not out.exists():
        pytest.skip("reproflake_idodtd.py not run")
    saved = json.loads(out.read_text(encoding="utf-8"))
    margins = json.loads((ROOT / "results/statistics/statistics.json").read_text(encoding="utf-8"))["margins"]
    per_category = json.loads((ROOT / "results/per_category/per_category.json").read_text(encoding="utf-8"))["datasets"]["ReproFlake"]
    assert saved["floors"]["idodtd_drawn"] == pytest.approx(per_category["floors_secondary"]["drawn_macro_f1"]["mean"], abs=1e-12)
    for meth in ("raw", "bcts"):
        for name, row in saved["margins"][meth].items():
            for k in ("point", "lo", "hi"):          # four-way is the margins' column, same resamples
                assert row["four_way"]["margin"][k] == pytest.approx(margins[meth]["rows"][name]["reproflake"]["margin"][k], abs=1e-12)
                if row["flakebench"]:
                    assert row["flakebench"]["margin"][k] == pytest.approx(margins[meth]["rows"][name]["flakebench"]["margin"][k], abs=1e-12)
            assert row["idodtd"]["value"]["point"] == pytest.approx(per_category["models"][name][meth]["macro_f1_secondary"]["point"], abs=1e-12)
            assert row["idodtd"]["value"]["lo"] == pytest.approx(per_category["models"][name][meth]["macro_f1_secondary"]["lo"], abs=1e-12)
