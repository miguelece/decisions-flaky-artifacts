"""Equivalence tests: the TOST verdict rule, the interval reading, and the saved run against the six-way head comparison
and the paired tests among the top models (95% intervals)."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("equivalence", ROOT / "scripts" / "equivalence.py")
equivalence = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(equivalence)


def test_verdict_rule():
    assert equivalence.verdict([-0.01, 0.01], [-0.012, 0.012], 0.02) == "equivalent"
    assert equivalence.verdict([0.005, 0.015], [0.004, 0.016], 0.02) == "equivalent"       # excludes zero but too small to matter
    assert equivalence.verdict([0.01, 0.05], [0.005, 0.06], 0.02) == "different"
    assert equivalence.verdict([-0.03, 0.04], [-0.04, 0.05], 0.02) == "inconclusive"


def test_row_reads_both_levels_and_writes_a_replacement():
    draws = np.linspace(-0.05, 0.05, 1001)
    r = equivalence.row("X", "c", "w", "a − b", 0.0, draws, "fb_auprc")
    assert r["ci90"] == pytest.approx([-0.045, 0.045]) and r["ci95"] == pytest.approx([-0.0475, 0.0475])
    assert r["verdict"] == "inconclusive" and "below -0.045 or above +0.045" in r["replacement"]


def test_sesoi_is_the_approved_rerun_noise_per_dataset_values():
    noise = ROOT / "results/rerun_noise/rerun_noise.json"
    if not noise.exists():
        pytest.skip("rerun noise not run")
    per = json.loads(noise.read_text(encoding="utf-8"))["per_table"]
    want = {"fb_auprc": per["fb_auprc | flakebench"], "idoft_auprc": per["idoft_auprc | idoft"],
            "fb_macro_f1": per["macro_f1 | flakebench"], "rf_macro_f1": per["macro_f1 | reproflake"],
            "fb_topk": per["topk | flakebench"], "rf_topk": per["topk | reproflake"],
            "brier_skill": per["brier_skill | flakebench"], "per_100": per["per_100 | flakebench"]}
    assert equivalence.SESOI == {k: v["proposed"] for k, v in want.items()}
    assert per["brier_skill | idoft"]["proposed"] == equivalence.SESOI["brier_skill"]
    assert equivalence.SESOI_STATUS.startswith("approved")


def test_each_claim_uses_its_own_datasets_threshold():
    out = ROOT / "results/equivalence/equivalence.json"
    if not out.exists():
        pytest.skip("equivalence tests not run")
    for r in json.loads(out.read_text(encoding="utf-8"))["rows"]:
        text = r["what"] + " " + r["claim"]
        if r["sesoi_key"].startswith("fb_"):
            assert "ReproFlake" not in text and "IDoFT" not in text, r["what"]
        if r["sesoi_key"].startswith("rf_"):
            assert "ReproFlake" in text or "always ID" in r["what"], r["what"]
        assert r["sesoi"] == equivalence.SESOI[r["sesoi_key"]]


def test_saved_run_agrees_with_sixway_head_and_top_pairs():
    out = ROOT / "results/equivalence/equivalence.json"
    if not out.exists():
        pytest.skip("equivalence tests not run")
    rows = json.loads(out.read_text(encoding="utf-8"))["rows"]
    sixway = json.loads((ROOT / "results/sixway_head/sixway_head.json").read_text(encoding="utf-8"))["results"]
    auprc = next(r for r in rows if r["id"] == "surface_auprc" and r["what"].startswith("Kev-4B (six-way head)"))
    want = sixway["Kev-4B (six-way head)"]["Length + surface features"]["auprc_fold"]["diff"]
    assert auprc["ci95"] == pytest.approx([want["lo"], want["hi"]], abs=1e-12)
    pairs = json.loads((ROOT / "results/top_pairs/top_pairs.json").read_text(encoding="utf-8"))["tables"]
    kj = next(x for x in pairs["rf_idodtd"]["bcts"] if (x["a"], x["b"]) == ("Kev-4B", "Jev"))
    top = next(r for r in rows if r["id"] == "top_models" and "ReproFlake" in r["claim"] and r["what"] == "Kev-4B − Jev, BCTS")
    assert top["ci95"] == pytest.approx([kj["diff"]["lo"], kj["diff"]["hi"]], abs=1e-12)
