"""Category transfer without the overlap: repository names, and the saved run against the transfer and its counts."""
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("transfer_overlap", ROOT / "scripts" / "transfer_overlap.py")
transfer_overlap = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(transfer_overlap)


def test_repo_name_matches_forks():
    assert transfer_overlap.repo_name("hwang-pku_ormlite-core") == transfer_overlap.repo_name("j256/ormlite-core") == "ormlite-core"
    assert transfer_overlap.repo_name("apache_hadoop") == transfer_overlap.repo_name("apache/hadoop") == "hadoop"


def test_saved_run_reproduces_category_transfer_and_counts():
    out = ROOT / "results/transfer_overlap/transfer_overlap.json"
    if not out.exists():
        pytest.skip("transfer_overlap.py not run")
    overlap = json.loads(out.read_text(encoding="utf-8"))
    t = json.loads((ROOT / "results/category_transfer/transfer.json").read_text(encoding="utf-8"))["main"]
    for d in ("flakebench_to_reproflake", "reproflake_to_flakebench"):
        for model, m in t[d]["models"].items():
            got = overlap["arms"]["all"][d]["models"][model]["summary"]
            for meth in ("raw", "bcts"):
                assert got[meth]["transfer"]["macro_f1"]["mean"] == pytest.approx(m["summary"][meth]["transfer"]["macro_f1"]["mean"], abs=1e-12)
    c = overlap["counts"]
    assert c["overlap"]["reproflake"]["by_category"].get("OD") == 38
    assert len(c["shared_repositories"]["repositories"]) == 30
    n_all = overlap["arms"]["all"]["flakebench_to_reproflake"]["n"]
    assert overlap["arms"]["overlap"]["flakebench_to_reproflake"]["n"] < n_all


def test_count_is_sorted_whatever_the_set_order():
    cat = {"a": "OD", "b": "ID", "c": "OD", "d": "NOD"}
    for ids in (["a", "b", "c", "d"], ["d", "c", "b", "a"], ["b", "d", "a", "c"]):
        got = transfer_overlap._count(cat, ids)
        assert list(got) == ["ID", "NOD", "OD"]
        assert got == {"ID": 1, "NOD": 1, "OD": 2}


def test_saved_counts_are_sorted():
    out = ROOT / "results/transfer_overlap/transfer_overlap.json"
    if not out.exists():
        pytest.skip("A12 not run")
    c = json.loads(out.read_text(encoding="utf-8"))["counts"]
    blocks = list(c["overlap"].values()) + [v for k, v in c["shared_repositories"].items() if k != "repositories"]
    assert len(blocks) == 4
    for b in blocks:
        assert list(b["by_category"]) == sorted(b["by_category"])
