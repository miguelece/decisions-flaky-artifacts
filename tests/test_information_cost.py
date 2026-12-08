"""Information and cost per arm: the definitions rule and its citations, and the saved table's consistency checks."""
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("information_cost", ROOT / "scripts" / "information_cost.py")
information_cost = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(information_cost)


def test_definitions_rule_and_citations():
    assert information_cost.definitions("CodeBERT CE", "six-way")[0] == "no"
    assert information_cost.definitions("Kev-4B", "detection")[0] == "no"
    yes, cite = information_cost.definitions("Kev-4B", "four-way")
    assert yes == "yes" and "src/pipeline.py:" in cite and "scripts/kev_data.py:" in cite
    yes, cite = information_cost.definitions("Jev", "detection (six-way answer)")
    assert yes == "yes" and "src/api/systemone.py:" in cite
    assert information_cost.definitions("RLCD Laya-512", "six-way")[1].count(":") >= 2


def test_saved_table():
    out = ROOT / "results/information_cost/information_cost.json"
    if not out.exists():
        pytest.skip("information and cost table not run")
    rows = json.loads(out.read_text(encoding="utf-8"))
    for r in rows:
        if r.get("kev_records_per_epoch"):                     # Kev-4B trained on exactly the frozen training splits
            assert set(r["kev_records_per_epoch"]) <= set(r["train_per_fold"])
        if r["model"] in ("Clef", "Clef-flash", "Jev"):
            assert r["requests"] > 0 and r["spend_usd"] > 0 and r["train_per_fold"] == [0, 0, 0, 0]
        if r["model"] == "Kev-4B":
            assert r["truncated"]["all"] == 0.0
    assert {r["arm"] for r in rows} >= {"test only", "context"}
