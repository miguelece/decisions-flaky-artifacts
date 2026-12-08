"""Six-way head: the saved run reproduces the names-in-input fold-averaged differences and the binary head's budget
differences against the surface baseline."""
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def test_sixway_head_reproduces_names_in_input_and_budget_differences():
    out = ROOT / "results/sixway_head/sixway_head.json"
    if not out.exists():
        pytest.skip("six-way head comparison not run")
    sixway = json.loads(out.read_text(encoding="utf-8"))["results"]
    names = json.loads((ROOT / "results/names_in_input/names.json").read_text(encoding="utf-8"))
    names = names["detection"]["flakebench"]["all"]["models"]
    for head in ("Kev-4B (six-way head)", "Kev-4B (binary head)"):
        for base in ("Length-only", "Length + surface features"):
            want = names[head][f"minus {base}"]
            got = sixway[head][base]["auprc_fold"]
            for k in ("point", "lo", "hi"):
                assert got["diff"][k] == pytest.approx(want["diff"][k], abs=1e-12)
            assert got["k_ahead"] == want["k_ahead"]
    # The binary head minus the surface baseline at the 5% and 10% budgets (values computed independently before).
    b = sixway["Kev-4B (binary head)"]["Length + surface features"]
    assert [round(b["top5_per_100"]["diff"][k], 1) for k in ("point", "lo", "hi")] == [7.2, 0.6, 14.0]
    assert [round(b["top10_per_100"]["diff"][k], 1) for k in ("point", "lo", "hi")] == [3.5, 0.7, 6.6]
