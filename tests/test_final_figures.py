"""Write-up W step 4: the final figure set. The saved figure data against their sources (G1 against the RQ2 table and
numbers.tex, G3 against A31, G4a against A17's table, the risk-coverage curves against A18), the checks' stops on
hand-built data, the captions through A31's elements, and the word scan."""
import importlib.util
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


F = _load("final_figures")
N = _load("final_numbers")
A31 = _load("table_hygiene")
FIGS = ("g1_margins.pdf", "g2_category_auprc_raw.pdf", "g2_category_auprc_bcts.pdf", "g3_reliability.pdf",
        "g4a_prevalence.pdf", "g4b_risk_coverage.pdf")


def _saved():
    return json.loads((F.OUT / "figures.json").read_text(encoding="utf-8"))


def _tex():
    return dict(re.findall(r"^\\newcommand\{\\([A-Za-z]+)\}\{([^{}]*)\}$",
                           N.TEX.read_text(encoding="utf-8"), flags=re.M))


def test_every_figure_saved_as_pdf():
    rec = _saved()
    assert sorted(rec["captions"]) == sorted(FIGS) == sorted(rec["data"]) == sorted(rec["sources"])
    for f in FIGS:
        assert (F.OUT / f).read_bytes()[:5] == b"%PDF-", f
    for srcs in rec["sources"].values():
        assert all((ROOT / s).exists() for s in srcs)


def test_g1_is_the_rq2_table_and_its_macros():
    """Every G1 point is the RQ2 table's margin over the floor, and prints as numbers.tex's macro for it."""
    g1 = _saved()["data"]["g1_margins.pdf"]
    rq2 = F.J("rq2")
    tex = _tex()
    n = 0
    for row in rq2["table"]:
        for key, _ in F.G1_PANELS:
            c = (row.get(key) or {}).get("minus_floor")
            got = g1.get(key, {}).get(row["model"], {}).get(row["method"])
            if c is None:
                assert got is None
                continue
            assert got == json.loads(json.dumps(c))
            base = N.macro_name("RQTwo", N.RQ2_MODEL[row["model"]], N.RQ2_METHOD[row["method"]],
                                N.RQ2_DATASET[key], "OverFloor")
            for suffix, part in (("", "point"), ("Lo", "lo"), ("Hi", "hi")):
                assert tex[base + suffix] == N.fmt(got[part], "+3"), base + suffix
            n += 1
    assert n == 17 * 3                          # every row, FlakyLens focal on FlakeBench included (FL release)
    assert "FlakyLens focal" in g1["flakebench"] and "bcts" not in g1["flakebench"]["Length-only"]
    assert g1["four_way"]["RLCD Laya-512"]["raw"]["stable"] is False          # drawn with a dagger


def test_g1_cells_leave_out_missing_cells():
    rq2 = {"table": [{"model": "M", "method": "raw", "flakebench": None,
                      "idodtd": {"minus_floor": {"point": 0.1}}, "four_way": {"minus_floor": None}}]}
    assert F.g1_cells(rq2) == {"idodtd": {"M": {"raw": {"point": 0.1}}}}


def _g3(ece):
    return {"T": {"Kev-4B": {"42": {"calibration": "platt", "raw": {"ece": ece}, "calibrated": {"ece": 0.01}}}}}


def _a31(ece_raw, cal_method="platt"):
    return {"ece": [{"source": "G3 (P2 figure)", "task": "T", "model": "Kev-4B", "run": "42", "method": "raw",
                     "ece": ece_raw, "min_n": 3},
                    {"source": "G3 (P2 figure)", "task": "T", "model": "Kev-4B", "run": "42", "method": cal_method,
                     "ece": 0.01, "min_n": 9},
                    {"source": "A26", "task": "T", "model": "Kev-4B", "run": "42", "method": "raw", "ece": 0.5}]}


def test_g3_bins_against_a31():
    got = F.g3_bins(_g3(0.2), _a31(0.2))
    assert got[("T", "Kev-4B", "42", "raw")]["min_n"] == 3 and got[("T", "Kev-4B", "42", "calibrated")]["min_n"] == 9
    with pytest.raises(SystemExit):
        F.g3_bins(_g3(0.2), _a31(0.2 + 1e-6))
    with pytest.raises(SystemExit):
        F.g3_bins(_g3(0.2), _a31(0.2, cal_method="bcts"))            # the calibrated row must be the fitted method


def test_g3_saved_values():
    """A31's working-notes entry: Kev-4B's FlakeBench Platt rows have a bin of 1 to 4, ReproFlake top-label rows all have
    one under 10, Jev's FlakeBench rows are clean."""
    g3 = _saved()["data"]["g3_reliability.pdf"]
    fb, rf = "FlakeBench detection, P(flaky)", "ReproFlake four-way, top-label confidence"
    assert g3[f"{fb}|Kev-4B|42|raw"]["min_bin"] == 11 and round(g3[f"{fb}|Kev-4B|42|raw"]["ece"], 3) == 0.031
    assert 1 <= g3[f"{fb}|Kev-4B|42|calibrated"]["min_bin"] <= 4
    assert g3[f"{fb}|Jev|zero-shot|raw"]["min_bin"] >= 10 and g3[f"{fb}|Jev|zero-shot|calibrated"]["min_bin"] >= 10
    assert all(g3[f"{rf}|{m}|{r}|{k}"]["min_bin"] < 10 for m, r in (("Kev-4B", "42"), ("Jev", "zero-shot"))
               for k in ("raw", "calibrated"))
    assert all(b["n"] >= 10 for v in g3.values() for b in v["bins"])    # drawn bins are merged up to 10


def _model(per_seed):
    return {"per_seed": {s: {sh: {"methods": {"raw": {"brier_skill_rule": dict(zip(("mean", "lo", "hi"), v))}}}
                             for sh, v in shares.items()} for s, shares in per_seed.items()}}


def test_prevalence_lines_on_hand_built_draws():
    m = _model({"1": {"0.5": (0.2, 0.1, 0.3), "0.015": (0.0, -0.1, 0.2)},
                "2": {"0.5": (0.4, 0.05, 0.6), "0.015": (0.2, 0.01, 0.4)}})
    l = F.prevalence_lines(m)["raw"]
    assert l["shares"] == [0.015, 0.5]
    assert l["mean"] == pytest.approx([0.1, 0.3])
    assert l["lo"] == [-0.1, 0.05] and l["hi"] == [0.4, 0.6]
    assert l["robust"] == [False, True]


def test_check_robust_stops_on_disagreement():
    lines = {"m": {"raw": {"shares": [0.015, 0.5], "lo": [-0.1, 0.05], "robust": [False, True]}}}
    a17 = {"prevalence": {"m:raw": {"at_share": {"0.015": False, "0.5": True}}}}
    assert F.check_robust(lines, a17) == 1
    for bad in ({"prevalence": {"m:raw": {"at_share": {"0.015": False, "0.5": False}}}},
                {"prevalence": {"m:ts": {"at_share": {"0.015": False, "0.5": True}}}},
                {"prevalence": {**a17["prevalence"], "m:ts": {"at_share": {}}}}):
        with pytest.raises(SystemExit):
            F.check_robust(lines, bad)


def test_g4a_against_a17s_table():
    """Brier skill under the rule (mean over seeds), copied from metric_definitions.md "Prevalence: one criterion"."""
    lines = _saved()["data"]["g4a_prevalence.pdf"]["lines"]
    at = lambda k, m, s: round(lines[k][m]["mean"][lines[k][m]["shares"].index(s)], 3)
    assert at("codebert_ce", "raw", 0.015) == 0.006 and at("codebert_ce", "raw", 0.85) == -5.451
    assert at("codebert_ce", "ts", 0.03) == 0.031 and at("kev4b", "cal", 0.046) == 0.043
    assert at("kev4b", "raw", 0.1) == -0.007 and at("kev4b", "ts", 0.5) == -0.536
    robust = {(k, m): [s for s, r in zip(l["shares"], l["robust"]) if r] for k, ms in lines.items()
              for m, l in ms.items()}
    assert len(robust) == 30 and not any(len(v) == 6 for v in robust.values())       # 0 of 30 robust
    assert robust[("codebert_ce", "ts")] == [0.03, 0.046] and robust[("kev4b", "cal")] == [0.046]
    assert robust[("kev4b", "ts")] == [0.1] and robust[("codebert_ce", "raw")] == []
    assert _saved()["data"]["g4a_prevalence.pdf"]["rows_checked"] == 30


def test_panel_title_drops_plan_ids():
    assert F.panel_title("Kev-4B, balanced (E5)") == "Kev-4B, balanced"
    assert F.panel_title("Kev-4B") == "Kev-4B"


def test_risk_coverage_is_a18s():
    g4b = _saved()["data"]["g4b_risk_coverage.pdf"]
    a18 = F.J("a18")
    for ds, _ in F.DATASETS:
        for m in ("raw", "platt"):
            panel = g4b[f"{ds}|{m}"]
            assert set(panel) - {"length_only"} == set(a18[ds]["summary"])
            for name, by in a18[ds]["summary"].items():
                assert panel[name]["risk"] == by[m]["curve"]["risk"][1:]
                assert len(panel[name]["coverage"]) == 100 and panel[name]["coverage"][0] == pytest.approx(0.01)
            assert panel["length_only"]["risk"] == a18[ds]["length_only"]["curve"]["risk"][1:]
    assert g4b["flakebench"] == {"n": 8210, "n_flaky": 276, "majority_error": pytest.approx(276 / 8210)}
    assert "FlakyLens focal" in g4b["idoft|raw"] and "FlakyLens focal" not in g4b["flakebench|raw"]


def test_captions_name_every_element():
    for f, cap in _saved()["captions"].items():
        assert all(A31.caption_elements(cap).values()), (f, A31.caption_elements(cap))
    md = (F.OUT / "figures.md").read_text(encoding="utf-8")
    assert all(cap in md for cap in _saved()["captions"].values())


def test_no_barred_words():
    assert F.barred_words("an A22") == ["A22"]
    blob = (F.OUT / "figures.md").read_text(encoding="utf-8") + (F.OUT / "figures.json").read_text(encoding="utf-8")
    assert F.barred_words(blob) == [] and not re.search(r"\(E\d+\)", blob)
