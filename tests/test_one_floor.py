"""One floor rule: floors against the per-category results and the category transfer, the reproduced margins (the
margins over the floor, the ReproFlake ID/OD/TD ranking), and the mapped shares."""
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _j(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def test_one_floor_against_its_sources():
    if not (ROOT / "results/one_floor/one_floor.json").exists():
        pytest.skip("one floor rule not run")
    one_floor, per_cat = _j("results/one_floor/one_floor.json"), _j("results/per_category/per_category.json")["datasets"]
    old_margins = _j("results/statistics/statistics.json")["margins"]
    idodtd = _j("results/reproflake_idodtd/reproflake_idodtd.json")
    fp = one_floor["margins"]["floor_points"]
    assert fp["four_way"] == pytest.approx(per_cat["ReproFlake"]["floors"]["drawn_macro_f1"]["mean"], abs=1e-12)
    assert fp["idodtd"] == pytest.approx(per_cat["ReproFlake"]["floors_secondary"]["drawn_macro_f1"]["mean"], abs=1e-12)
    assert fp["flakebench"] == pytest.approx(per_cat["FlakeBench"]["floors"]["drawn_macro_f1"]["mean"], abs=1e-12)
    assert all(v["higher"] == "drawn" for v in one_floor["floors"].values())
    for meth in ("raw", "bcts"):
        for name, row in one_floor["margins"]["rows"][meth].items():
            if row["flakebench"]:
                for k in ("point", "lo", "hi"):
                    assert row["flakebench"]["margin"][k] == pytest.approx(
                        old_margins[meth]["rows"][name]["flakebench"]["margin"][k], abs=1e-12)
            for k in ("point", "lo", "hi"):
                assert row["idodtd"]["margin"][k] == pytest.approx(idodtd["margins"][meth][name]["idodtd"]["margin"][k],
                                                                   abs=1e-12)
    kev = one_floor["mapped"]["raw"]["Kev-4B"]
    assert kev["share_lost"] == pytest.approx(1 - kev["reproflake"] / kev["flakebench"])
