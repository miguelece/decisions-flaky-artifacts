"""Seed verdicts for the budget differences: the verdict rule, the saved table against the six-way head comparison, and
the usefulness sentence on Jev carrying intervals."""
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("budget_seeds", ROOT / "scripts" / "budget_seeds.py")
budget_seeds = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(budget_seeds)


def test_verdict_rule():
    up, span = {"lo": 0.1, "hi": 0.5}, {"lo": -0.1, "hi": 0.5}
    assert budget_seeds.verdict(up, 3, 0, 3) == "ahead" and budget_seeds.verdict(up, 2, 0, 3) == "level"   # seed mean alone is not enough
    assert budget_seeds.verdict({"lo": -0.5, "hi": -0.1}, 0, 3, 3) == "behind"
    assert budget_seeds.verdict(up, 0, 0, 1) == "ahead" and budget_seeds.verdict(span, 0, 0, 1) == "level"


def test_saved_table_matches_sixway_head_and_usefulness_sentence_has_intervals():
    seeds_path, sixway_path = ROOT / "results/budget_seeds/budget_seeds.json", ROOT / "results/sixway_head/sixway_head.json"
    if not (seeds_path.exists() and sixway_path.exists()):
        pytest.skip("six-way head comparison or budget seeds not run")
    seeds = json.loads(seeds_path.read_text(encoding="utf-8"))["differences"]
    sixway = json.loads(sixway_path.read_text(encoding="utf-8"))["results"]
    for head in ("Kev-4B (six-way head)", "Kev-4B (binary head)"):
        for base in ("Length-only", "Length + surface features"):
            for s in budget_seeds.STATS:
                for k in ("point", "lo", "hi"):
                    assert seeds[head][base][s]["diff"][k] == pytest.approx(sixway[head][base][s]["diff"][k], abs=1e-12)
                assert seeds[head][base][s]["k_ahead"] == sixway[head][base][s]["k_ahead"]
    md = (ROOT / "results/usefulness/usefulness.md").read_text(encoding="utf-8")
    line = next(l for l in md.splitlines() if l.startswith("- FlakeBench: given a test"))
    assert "Clef and Jev get the first guess right for 71 (63 to 79) and 70 (61 to 77)" in line and "similar" not in line
