"""Pooled beside fold-averaged detection: the saved table against the usefulness tables (pooled) and the names-in-input
all-tests rows (fold-averaged), and the random rows."""
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def test_fold_detection_agrees_with_usefulness_and_names_in_input():
    out = ROOT / "results/fold_detection/fold_detection.json"
    if not out.exists():
        pytest.skip("fold detection not run")
    folded = json.loads(out.read_text(encoding="utf-8"))
    useful = json.loads((ROOT / "results/usefulness/usefulness.json").read_text(encoding="utf-8"))["detection"]
    names = json.loads((ROOT / "results/names_in_input/names.json").read_text(encoding="utf-8"))["detection"]
    for ds in ("flakebench", "idoft"):
        assert folded[ds]["random"]["auprc_pooled"] == pytest.approx(useful[ds]["base_rate"])
        for name, m in folded[ds]["models"].items():
            assert m["values"]["auprc_pooled"]["point"] == pytest.approx(useful[ds]["models"][name]["auprc"]["point"], abs=1e-12)
            ref = names[ds]["all"]["models"].get(name)
            if ref is None:
                continue
            assert m["values"]["auprc_fold"]["point"] == pytest.approx(ref["value"]["point"], abs=1e-12)
            for base in ("Length-only", "Length + surface features"):
                if f"minus {base}" in m and f"minus {base}" in ref:
                    got, want = m[f"minus {base}"]["auprc_fold"], ref[f"minus {base}"]
                    assert got["diff"]["lo"] == pytest.approx(want["diff"]["lo"], abs=1e-12)
                    assert got["k_ahead"] == want["k_ahead"]
    rnd = folded["idoft"]["random"]
    assert rnd["nf_auprc_pooled"] == pytest.approx(1 - rnd["auprc_pooled"])
    kev = folded["flakebench"]["models"]["Kev-4B (binary head)"]["minus Length-only"]
    assert not kev["verdict_changes"] and kev["auprc_fold"]["verdict"] == "ahead"    # the headline holds
