"""Write-up A31: the caption checker and its parsers, the funnel's tests and steps on hand-built counts, the cell flags
and where each cell's n comes from, the ECE bin counts (`src/eval/metrics.py::bin_counts`) and A26's whole-block bins,
and the saved report's consistency and wording."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.stats import chi2_contingency, fisher_exact

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.eval.metrics import MIN_BIN, bin_counts, count_summary, ece


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


A31 = _load("table_hygiene")
OUT = ROOT / "results" / "table_hygiene"


# ---------------------------------------------------------------- (a)

FULL = ("One prediction per test, on the 276 flaky tests, the four test folds pooled. Raw and BCTS rows. "
        "Each cell: point [95% project-clustered interval].")


def test_caption_elements_each_needed():
    assert all(A31.caption_elements(FULL).values())
    for drop, element in (("per test", "unit"), ("four test folds", "split"), ("276 flaky tests", "denominator"),
                          ("Raw and BCTS", "calibration"), ("95% project-clustered interval", "interval")):
        found = A31.caption_elements(FULL.replace(drop, "something"))
        assert not found[element] and sum(found.values()) == 4, element
    none = "Each removed test, whole dataset: 8,574 tests. Counts only: no calibration, no interval."
    assert all(A31.caption_elements(none).values())
    assert not A31.caption_elements("raw scores")["unit"]          # 'raw' alone names no unit


def test_markdown_captions_take_prose_and_blocks_not_rows():
    md = ("# Title\n\nGenerated.\n\n## First\n\nNote one.\n\n**Block: 8,210 tests**\n\n| a | b |\n|---|---|\n"
          "| per test | 1 |\n\n## Second\n\n| x |\n|---|\n| y |\n")
    caps = dict(A31.md_captions(md))
    assert caps["First"] == "Note one. Block: 8,210 tests" and caps["Second"] == ""


def test_tex_caption_long_form_blocks_and_escapes():
    tex = ("% Title. Generated\n\\begin{table*}\n\\caption[Short]{Short. 95\\% interval, $\\pm$ SD, a\\_b}\n"
           "\\begin{tabular}{ll}\n\\multicolumn{2}{l}{\\textit{FlakeBench: 8,210 tests}} \\\\\nx & y \\\\\n")
    title, cap = A31.tex_caption(tex)
    assert title == "Short" and cap == "Short. 95% interval, ± SD, a_b FlakeBench: 8,210 tests"
    title, cap = A31.tex_caption("\\caption{Only {nested} title}\n")
    assert title == cap == "Only {nested} title"


def test_check_captions_reports_missing_elements():
    md = "## T\n\nOne prediction per test.\n\n| a |\n|---|\n| 1 |\n"
    rows = A31.check_captions(md, {"t.tex": "\\caption[T]{T. " + FULL + "}"})
    assert rows[0]["format"] == "Markdown" and rows[0]["missing"] == ["split", "denominator", "calibration", "interval"]
    assert rows[1]["format"] == "LaTeX (t.tex)" and rows[1]["missing"] == []


# ---------------------------------------------------------------- (b)

def test_chi2_matches_scipy_and_fisher_on_two_rows():
    total, removed = np.array([800, 125, 121, 36]), np.array([123, 2, 16, 0])
    obs = np.stack([removed, total - removed], 1)
    assert A31.chi2_stat(total, removed) == pytest.approx(chi2_contingency(obs, correction=False)[0])
    t = A31.removal_test(total, removed, draws=2000)
    assert t["test"] == "chi-square" and t["df"] == 3 and 0 < t["p_mc"] <= 1 and t["p"] == t["p_mc"]
    assert A31.removal_test(total, removed, draws=2000) == t                      # seeded
    two = A31.removal_test([280, 8123], [0, 139], draws=500)
    assert two["test"] == "Fisher" and two["p"] == pytest.approx(fisher_exact([[0, 280], [139, 7984]])[1])
    assert A31.removal_test([5, 5], [0, 0])["test"].startswith("none")
    assert A31.chi2_stat([10, 0, 10], [2, 0, 8]) == pytest.approx(
        chi2_contingency([[2, 8], [8, 2]], correction=False)[0])                  # empty category left out


def test_mc_p_is_small_only_when_removal_follows_the_category():
    biased = A31.removal_test([100, 100], [30, 0], draws=2000)
    even = A31.removal_test([100, 100], [15, 15], draws=2000)
    assert biased["p_mc"] < 0.01 < even["p_mc"]


def test_multilabel_counts_each_category_of_a_row():
    rows = [["x", "y"], ["x"], ["y"], ["y"], ["z"]]
    t = A31.multilabel_test(rows, [True, True, False, False, False])
    per = {c["category"]: c for c in t["per_category"]}
    assert (per["x"]["removed"], per["x"]["kept"], per["y"]["removed"], per["y"]["kept"]) == (2, 0, 1, 2)
    assert per["x"]["p"] == pytest.approx(fisher_exact([[2, 0], [0, 3]])[1])
    assert [c["p_holm"] for c in t["per_category"]] == pytest.approx(A31.holm([c["p"] for c in t["per_category"]]))
    assert t["p"] == min(c["p_holm"] for c in t["per_category"])


F2 = {"ds": {"records": 100, "kept": 90,
             "table": {"empty": {"flaky": 0, "non_flaky": 4}, "dup": {"flaky": 2, "non_flaky": 4},
                       "total": {"flaky": 2, "non_flaky": 8}},
             "rows": [{"reason": "empty", "label_binary": 0}] * 4 + [{"reason": "dup", "label_binary": 1}] * 2
                     + [{"reason": "dup", "label_binary": 0}] * 4}}


def test_binary_funnel_runs_reasons_in_order_and_checks():
    s = A31.binary_funnel("ds", F2, 8)
    assert [x["in"] for x in s] == [[10, 90], [10, 86]] and s[-1]["kept"] == [8, 82]
    f6 = {"detection": {"ds": {"n": 90, "n_flaky": 8}}}
    assert A31.check_binary("ds", s, F2, f6) == []
    assert A31.check_binary("ds", s, F2, {"detection": {"ds": {"n": 90, "n_flaky": 9}}})
    bad = json.loads(json.dumps(F2))
    bad["ds"]["rows"][0]["label_binary"] = 1
    assert A31.check_binary("ds", s, bad, f6)


def test_reproflake_funnel_steps_and_checks():
    per = [{"category": "ID", "in_csv": 10, "class_file_found": 9, "extracted": 9, "model_input_ok": 9},
           {"category": "TD", "in_csv": 5, "class_file_found": 5, "extracted": 4, "model_input_ok": 4}]
    x1 = {"per_category": per, "excluded": {"u": 2}, "total": {"in_csv": 15}}
    dupes = {"tests": 13, "kept": 11, "dropped": 2, "kept_by_category": {"ID": 7, "TD": 4}}
    s = A31.reproflake_funnel(x1, dupes)
    assert [x["removed"] for x in s] == [[2], [1, 0], [0, 1], [0, 0], [2, 0]] and s[-1]["kept"] == [7, 4]
    f4 = {"datasets": {"ReproFlake": {"facts": {"ID": {"n": 7}, "TD": {"n": 4}}}}}
    assert [b[1] for b in A31.check_reproflake(s, x1, dupes, f4)] == ["rows listed"]      # 17, not 1,115
    f4["datasets"]["ReproFlake"]["facts"]["TD"]["n"] = 5
    assert "kept by category" in [b[1] for b in A31.check_reproflake(s, x1, dupes, f4)]


# ---------------------------------------------------------------- (c)

def test_flag_cell_rules():
    f = A31.flag_cell
    assert f("Share", "1.00 [1.00, 1.00]", True) == ["zero-width interval", "exactly 0 or 1"]
    assert f("Share", "0.85 [0.85, 0.85]", False) == ["zero-width interval"]
    assert f("Share", "1.000 [0.9, 1.0]", False) == []                              # not per class: no 0/1 flag
    assert f("Share", "0.491 [0.113, 1.000] †45", True) == ["bound at 0 or 1"]
    assert f("Gap", "+0.00 [-0.01, +0.01]", True) == []                              # a difference at zero is fine
    assert f("Gap", "-0.03 [-0.03, -0.03]", True) == ["zero-width interval"]
    assert f("Share", "1", True) == [] and f("Holm p", "1.000", True) == [] and f("k/3", "0 / 0", True) == []
    assert f("Top 1%: flaky per 100", "100.0 [97.0, 100.0]", True) == ["exactly 0 or 1"]
    assert f("Top 1%: flaky per 100", "1.0 [0.0, 2.0]", True) == ["bound at 0 or 1"]   # 1 per 100 is not perfect
    assert f("Truncated", "0.0%", True) == ["exactly 0 or 1"] and f("Share", "text", True) == []


def test_md_tables_tracks_heading_and_block():
    md = "## H1\n\n**First caption**\n\n| a | b |\n|---|---|\n| x | 1 |\n| y | 2 |\n\n### H2\n\n| c |\n|---|\n| z |\n"
    t = A31.md_tables(md)
    assert t[0] == ("H1", "**First caption**", ["a", "b"], [["x", "1"], ["y", "2"]])
    assert t[1] == ("H2", "", ["c"], [["z"]])


def _ctx():
    f4 = {"datasets": {"FlakeBench": {"n": 100, "n_flaky": 10, "facts": {"time": {"n": 4}, "async wait": {"n": 6}}},
                       "ReproFlake": {"facts": {"ID": {"n": 7}, "NIO": {"n": 3}}}}}
    f6 = {"detection": {"flakebench": {"models": {"m": {"top1|reviewed": {"point": 1.0}}}},
                        "idoft": {"models": {"m": {"top1|reviewed": 37.0}}}}}
    return A31.Context(f4, f6, {"misc": 23}, {"flakebench": {1: 20, 2: 25}})


def test_n_comes_from_row_heading_unit_category_fold_or_budget():
    c = _ctx()
    h = ["Category", "n (twins)", "Flaky: share", "Fixed twin: share"]
    assert c.n_of("a.md", "", "", h, ["misc", "82 (81)", "1.00", "1.00"], 2)[0] == 82
    assert c.n_of("a.md", "", "", h, ["misc", "82 (81)", "1.00", "1.00"], 3)[0] == 81
    assert c.n_of("a.md", "### pool: in another test (16) against in the test itself (80)", "**Recall**",
                  ["Model", "in the test itself"], ["Jev", "1.0"], 1) == (80, "the table's heading")
    assert c.n_of("a.md", "Saving per 1,000 failures", "", ["Model", "3.4%"], ["M", "+0.0"], 1)[0] == 1000
    assert c.n_of("p.md", "ReproFlake per-category", "", ["Model", "NIO"], ["Kev", "1.0"], 1)[0] == 3
    assert c.n_of("p.md", "FlakeBench", "", ["Model", "time"], ["Kev", "1.0"], 1)[0] == 4
    assert c.n_of("p.md", "FlakeBench", "", ["Fold", "AUPRC"], ["fold 2", "1.0"], 1)[0] == 25
    assert c.n_of("p.md", "", "**IDoFT (binary subset): 3,693 tests**", ["Model", "Top 1%: flaky per 100"],
                  ["Kev", "100.0"], 1)[0] == 37
    assert c.n_of("p.md", "", "", ["Model", "Other"], ["Kev", "1.0"], 1) == (None, "not in the table or its source")
    assert c.is_class("`time`") and c.is_class("Fold 3") and not c.is_class("Kev-4B")


def test_scan_flags_per_category_cells_only(tmp_path, monkeypatch):
    monkeypatch.setattr(A31, "ROOT", tmp_path)
    p = tmp_path / "x.md"
    p.write_text("## FlakeBench by category\n\n| Model | time | Macro-F1 |\n|---|---|---|\n"
                 "| Kev | 1.000 [0.9, 1.0] | 0.500 [0.5, 0.5] |\n\n## Shares by fold\n\n| Model | Share |\n|---|---|\n"
                 "| Kev | 0.0 [0.0, 0.2] |\n\n## Other\n\n| Model | AUPRC |\n|---|---|\n"
                 "| Kev | 1.000 [0.9, 1.0] |\n", encoding="utf-8")
    flags = A31.scan_cells([p], _ctx())
    assert [(f["column"], f["kinds"], f["n"]) for f in flags] == [("time", ["exactly 0 or 1"], 4),
                                                                  ("Macro-F1", ["zero-width interval"], None),
                                                                  ("Share", ["exactly 0 or 1"], None)]


# ---------------------------------------------------------------- (d)

def test_bin_counts_width_mass_classwise_and_small_bins():
    s = np.array([0.01] * 12 + [0.5] * 3 + [0.99] * 20)
    assert bin_counts(s) == {"bins": 3, "min_n": 3, "median_n": 12.0, "small_bins": 1}
    m = bin_counts(np.linspace(0, 1, 150), scheme="mass")
    assert m["bins"] == 15 and m["min_n"] == m["median_n"] == 10 and m["small_bins"] == 0
    P = np.array([[0.9, 0.1]] * 10 + [[0.2, 0.8]] * 5)
    assert bin_counts(P) == {"bins": 4, "min_n": 5, "median_n": 7.5, "small_bins": 2}
    assert bin_counts(np.array([])) == {"bins": 0, "min_n": None, "median_n": None, "small_bins": 0}
    assert count_summary([0, MIN_BIN - 1, MIN_BIN])["small_bins"] == 1


def test_block_whole_bins_reproduce_a26():
    A26 = _load("jev_resolution")
    rng = np.random.default_rng(0)
    from src.eval.metrics import bin_ids
    s = np.round(rng.random(400), 2)                     # more blocks than bins, so blocks share bins
    y = (rng.random(400) < s).astype(float)
    ids = A31.block_whole_ids(s)
    mine = sum((ids == k).mean() * abs(s[ids == k].mean() - y[ids == k].mean()) for k in np.unique(ids))
    assert mine == pytest.approx(A26.ece_block_whole(s, y), abs=1e-12)
    b = bin_ids(s, scheme="mass")
    for v in np.unique(s):                               # every tie block whole, in the bin of its first test
        assert set(ids[s == v]) == {b[s == v].min()}
    assert any(len(set(b[s == v])) > 1 for v in np.unique(s))                    # the data do split blocks


# ---------------------------------------------------------------- saved report

def test_saved_report_is_consistent():
    r = json.loads((OUT / "table_hygiene.json").read_text(encoding="utf-8"))
    md = (OUT / "table_hygiene.md").read_text(encoding="utf-8")
    assert all(not x["missing"] for x in r["captions"]["now"]) and len(r["captions"]["now"]) == 16
    assert all(x["missing"] for x in r["captions"]["before"])
    last = {}
    for s in r["funnel"]:
        assert [a - b for a, b in zip(s["in"], s["removed"])] == s["kept"]
        if s["dataset"] in last:
            assert sum(s["in"]) == sum(last[s["dataset"]]["kept"])
        last[s["dataset"]] = s
    assert sum(last["flakebench"]["kept"]) == 8210 and last["flakebench"]["kept"][0] == 276
    assert sum(last["idoft"]["kept"]) == 3693 and sum(last["reproflake"]["kept"]) == 941
    assert last["flakyfix"]["kept"] == [437] and last["flakyfix"]["kept_tests"] == 438
    assert r["cells"] and all(isinstance(c["n"], int) for c in r["cells"])
    assert {k for c in r["cells"] for k in c["kinds"]} <= {"zero-width interval", "exactly 0 or 1", "bound at 0 or 1"}
    for e in r["ece"]:
        assert e["flag"] == (e["small_bins"] > 0) and e["min_n"] <= e["median_n"]
    assert len(r["ece"]) == 68 and f"**{sum(e['flag'] for e in r['ece'])} of 68 marked.**" in md
    for path in (OUT / "table_hygiene.md", OUT / "table_hygiene.json"):
        text = path.read_text(encoding="utf-8")
        for word in ("issue", "T4", "A22"):
            assert word not in text, (path.name, word)
    assert set(A31.BARRED) == {"issue",
                               "T4", "A22"}


def test_p2_package_passes_the_checker():
    md, tex = A31.p2_files()
    assert len(tex) == 8 and all(not x["missing"] for x in A31.check_captions(md, tex))
