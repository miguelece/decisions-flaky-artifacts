"""Paired tests among the top models: the bootstrap p-value, Holm, the pair rows, and the saved output against the
ReproFlake ID/OD/TD ranking and the names-in-input detection rows."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("top_pairs", ROOT / "scripts" / "top_pairs.py")
top_pairs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(top_pairs)


def test_p_two_sided_is_corrected_and_capped():
    assert top_pairs.p_two_sided(np.ones(999)) == pytest.approx(2 / 1000)
    assert top_pairs.p_two_sided(np.r_[np.ones(500), -np.ones(499)]) == 1.0
    assert top_pairs.p_two_sided([np.nan, 1.0, 2.0]) == pytest.approx(2 / 3)
    assert top_pairs.p_two_sided([np.nan]) is None


def test_holm_matches_hand_computation():
    got = top_pairs.holm([0.01, 0.04, 0.03, None, 0.20])
    assert got[0] == pytest.approx(0.04) and got[2] == pytest.approx(0.09) and got[1] == pytest.approx(0.09)
    assert got[3] is None and got[4] == pytest.approx(0.20)


def test_pair_rows_seed_means_k_and_verdicts():
    rng = np.random.default_rng(0)
    base = rng.normal(0, 0.01, 1000)
    values = {("Kev-4B", s): (0.65 + 0.01 * i, 0.65 + 0.01 * i + base) for i, s in enumerate((42, 43, 44))}
    values.update({("Jev", "zero-shot"): (0.50, 0.50 + base), ("Clef", "zero-shot"): (0.605, 0.61 + base * 0),
                   ("Clef-flash", "zero-shot"): (0.40, 0.40 + base)})
    rows = {(r["a"], r["b"]): r for r in top_pairs.pair_rows(values, "fb_macro_f1")}
    kj = rows["Kev-4B", "Jev"]
    assert kj["diff"]["point"] == pytest.approx(0.16) and kj["k_ahead"] == 3 and kj["holm"] and kj["meaningful"]
    assert rows["Jev", "Clef-flash"]["diff"]["point"] == pytest.approx(0.10) and "k_ahead" not in rows["Jev", "Clef-flash"]
    assert len(rows) == 6 and all(r["p_holm"] >= r["p"] for r in rows.values())


def test_group_pairs_pair_fine_tuned_seeds_and_count_the_order():
    rng = np.random.default_rng(1)
    noise = rng.normal(0, 0.005, 1000)
    values = {}
    for m, v in (("Kev-4B", 0.6), ("RLCD Laya-512", 0.4), ("CE-only Laya-512", 0.38), ("CodeBERT CE", 0.39)):
        for i, s in enumerate((42, 43, 44)):
            values[m, s] = (v + 0.01 * i, v + 0.01 * i + noise)
    for m, v in (("Jev", 0.6), ("Clef", 0.6), ("Clef-flash", 0.6)):
        values[m, "zero-shot"] = (v, v + noise)
    rows = top_pairs.pair_rows(values, "fb_macro_f1", top_pairs.GROUP_PAIRS)
    assert len(rows) == 10
    kl = next(r for r in rows if (r["a"], r["b"]) == ("Kev-4B", "RLCD Laya-512"))
    assert set(kl["per_seed"]) == {"42", "43", "44"} and kl["per_seed"]["43"]["point"] == pytest.approx(0.2)
    v = top_pairs.group_verdict(rows)
    assert v["top_minus_laya"] == {"pairs": 8, "ahead_holm": 8, "ahead_raw": 8}
    assert v["laya_minus_codebert"]["pairs"] == 2 and v["laya_minus_codebert"]["ahead_holm"] == 1


def test_saved_output_agrees_with_idodtd_ranking_and_names_in_input():
    out = ROOT / "results/top_pairs/top_pairs.json"
    if not out.exists():
        pytest.skip("paired tests not run")
    pairs = json.loads(out.read_text(encoding="utf-8"))
    idodtd = json.loads((ROOT / "results/reproflake_idodtd/reproflake_idodtd.json").read_text(encoding="utf-8"))
    names = json.loads((ROOT / "results/names_in_input/names.json").read_text(encoding="utf-8"))["detection"]["flakebench"]["all"]["models"]
    for meth in ("raw", "bcts"):
        for r in pairs["tables"]["rf_idodtd"][meth]:
            if r["a"] == "Kev-4B":                       # the ID/OD/TD ranking pairs Kev-4B with each hosted model the same way
                want = idodtd["pairs"][meth][r["b"]]["idodtd"]["diff"]
                for k in ("point", "lo", "hi"):
                    assert r["diff"][k] == pytest.approx(want[k], abs=1e-12)
        vals = {}
        for r in pairs["tables"]["fb_macro_f1"][meth]:
            vals[r["a"]], vals[r["b"]] = r["a_value"], r["b_value"]
        for m, v in vals.items():
            assert v == pytest.approx(idodtd["margins"][meth][m]["flakebench"]["value"]["point"], abs=1e-12)
    det = {}
    for r in pairs["tables"]["fb_det_auprc"]["raw"]:
        det[r["a"]], det[r["b"]] = r["a_value"], r["b_value"]
    assert det["Kev-4B"] == pytest.approx(names["Kev-4B (six-way head)"]["value"]["point"], abs=1e-9)
    assert det["Jev"] == pytest.approx(names["Jev (six-way P(flaky))"]["value"]["point"], abs=1e-9)
    assert det["Clef"] == pytest.approx(names["Clef (six-way P(flaky))"]["value"]["point"], abs=1e-9)
