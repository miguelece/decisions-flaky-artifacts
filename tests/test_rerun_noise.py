"""Rerun noise: the noise summary and the rounding rule, each pair is a true rerun, and the saved originals match the
published values."""
import importlib.util
import json
import math
from pathlib import Path

import numpy as np
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("rerun_noise", ROOT / "scripts" / "rerun_noise.py")
rerun_noise = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rerun_noise)
OUT = ROOT / "results/rerun_noise/rerun_noise.json"


def test_noise_and_bands():
    n = rerun_noise.noise([0.02, -0.02, 0.02, -0.02])
    assert n["rms"] == pytest.approx(0.02) and n["max_abs"] == pytest.approx(0.02)
    assert n["sigma"] == pytest.approx(0.02 / math.sqrt(2))
    assert n["band_mean3"] == pytest.approx(1.96 * 0.02 / math.sqrt(3))
    assert n["band_single"] == pytest.approx(1.96 * 0.02)


def test_propose_rounds_up_and_never_below_the_start():
    assert rerun_noise.propose(0.02, 0.023) == pytest.approx(0.03)
    assert rerun_noise.propose(0.02, 0.011) == pytest.approx(0.02)
    assert rerun_noise.propose(0.05, 0.05) == pytest.approx(0.05)
    assert rerun_noise.propose(3.0, 4.3) == 5.0


def test_sixway_platt_input_keeps_p_flaky():
    z = np.array([[2.0, 0.5, -1.0, 0.0, 0.3, -0.2]])
    p = np.exp(z) / np.exp(z).sum()
    b = rerun_noise._binary_z(z, "sixway")
    assert 1 / (1 + np.exp(b[0, 0] - b[0, 1])) == pytest.approx(1 - p[0, 0])


@pytest.mark.parametrize("pair", rerun_noise.PAIRS, ids=lambda p: p[3])
def test_each_pair_is_the_same_training_config(pair):
    _, _, orig, rerun, _, _ = pair
    load = lambda n: yaml.safe_load((ROOT / "configs" / f"{n}.yaml").read_text(encoding="utf-8"))
    drop = {"name", "extra_test", "save_weights"}
    a, b = load(orig), load(rerun)
    assert {k: v for k, v in a.items() if k not in drop} == {k: v for k, v in b.items() if k not in drop}


def _saved():
    if not OUT.exists():
        pytest.skip("rerun noise not run")
    return json.loads(OUT.read_text(encoding="utf-8"))


def test_originals_match_published_values():
    r = _saved()
    # FlakeBench flaky-only macro-F1, raw, three-seed means (as `scripts/reproflake_scores.py` reports them)
    for model, want in (("CodeBERT CE", 0.221), ("RLCD Laya-512", 0.411), ("CE-only Laya-512", 0.398)):
        v = [x["value_original"] for x in r["pairs"]
             if x["table"] == "flakebench" and x["model"] == model and x["stat"] == "macro_f1|raw"]
        assert len(v) == 3 and np.mean(v) == pytest.approx(want, abs=6e-4), model
    jev = {(x["table"], x["arm"], x["stat"]): x for x in r["jev"]}
    t = jev["reproflake", "test_only", "four-way macro-F1, raw"]
    assert (round(t["value_original"], 3), round(t["value_rerun"], 3)) == (0.374, 0.377)        # results/jev_repeat/repeat.md


def test_saved_summary_and_wording():
    r = _saved()
    assert set(r["keys"]) == set(r["sesoi_start"])
    for k, v in r["keys"].items():
        assert v["proposed"] >= v["start"]
        assert v["trained"]["n"] == sum(x["key"] == k for x in r["pairs"])
