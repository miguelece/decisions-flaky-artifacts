"""The hosted detection-score rule and the paired comparison."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("hosted_score", ROOT / "scripts" / "hosted_score.py")
hosted = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hosted)


@pytest.mark.parametrize("point, lo, hi, want", [
    (0.02, 0.005, 0.04, "six-way"),          # higher, interval excludes zero
    (0.02, -0.005, 0.04, "binary"),          # higher, interval includes zero
    (-0.02, -0.04, -0.005, "binary"),        # lower, interval excludes zero
    (0.0, 0.0, 0.0, "binary"),               # tie
])
def test_choose_follows_the_rule(point, lo, hi, want):
    assert hosted.choose({"point": point, "lo": lo, "hi": hi}) == want


def test_compare_prefers_the_score_that_ranks_better():
    rng = np.random.default_rng(0)
    groups = np.repeat(np.arange(40), 25)
    y = (rng.random(len(groups)) < 0.1).astype(int)
    good = y + rng.normal(0, 0.3, len(y))                 # ranks flaky tests first
    noise = rng.random(len(y))                            # no signal
    r = hosted.compare(noise, good, y, groups)
    assert r["auprc_sixway"] > r["auprc_binary"] and r["chosen"] == "six-way"
    assert hosted.compare(good, noise, y, groups)["chosen"] == "binary"
