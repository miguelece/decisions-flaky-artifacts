"""Write-up W step 5b/5c: the final table set. Unchanged tables against the preliminary analysis's, every verdict
cell against its A15 or A17 row, the †/§/‡ marks against their sources, D2's hedge, captions through A31, the
top-2 note, the text-block tests, the LaTeX marks, and the word scan."""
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


W = _load("final_tables")
REC = json.loads((W.OUT / "tables.json").read_text(encoding="utf-8"))
MD = (W.OUT / "tables.md").read_text(encoding="utf-8")
NUM = r"[+-]?\d+\.\d+"


def _j(key):
    return json.loads((ROOT / W.SRC[key]).read_text(encoding="utf-8"))


def _rows(key):
    return {tuple(r["key"]): r for r in _j(key)["rows"]}


NOT_STABLE = {tuple(x["key"]) for x in _j("a15")["not_stable"]}


def _lead(cell):
    """The point and the interval ends a cell starts with."""
    m = re.match(rf"({NUM}) \[({NUM}), ({NUM})\]", cell)
    return tuple(float(x) for x in m.groups()) if m else None


def _check_cell(cell, r, key=None, nd=3):
    want = tuple(round(x, nd) for x in (r["point"], r["new"]["lo"], r["new"]["hi"]))
    assert _lead(cell) == pytest.approx(want, abs=0.6 * 10 ** -nd), (key, cell)
    assert ("§" in cell) == (r["old_verdict"] != r["new_verdict"]), (key, cell)
    assert (r["new_verdict"] in cell) == (r["new_verdict"] != "level"), (key, cell)
    if key is not None:
        assert ("†" in cell) == (key in NOT_STABLE), (key, cell)


def test_unchanged_tables_keep_report_2s_rows():
    p2 = (ROOT / "results/report_package/tables.md").read_text(encoding="utf-8")
    for key in ("drops", "categories-flakebench", "categories-reproflake", "usefulness-detection",
                "usefulness-idoft-nonflaky", "usefulness-categorization"):
        mine = ["| " + " | ".join(str(c) for c in row) + " |" for row in REC["rows"][key]]
        for row, line in zip(REC["rows"][key], mine):
            if line in p2:
                continue
            # FL's FlakeBench rows are new with the release (2026-11-24); the preliminary analysis had none and is kept as submitted
            assert row[0] == "FlakyLens focal" and key in ("categories-flakebench", "usefulness-categorization",
                                                           "usefulness-detection"), (key, row)
    # every FlakyLens row the preliminary analysis had (IDoFT, ReproFlake) is still in the final tables, unchanged
    final = {"| " + " | ".join(str(c) for c in row) + " |" for rows in REC["rows"].values() for row in rows}
    p2_fl = [ln for ln in p2.splitlines() if ln.startswith("| FlakyLens focal |")]
    assert p2_fl and all(ln in final for ln in p2_fl)


def _r(point, lo, hi, kind="seeds", old="level", new="level", ka=0, kb=0):
    return {"point": point, "new": {"lo": lo, "hi": hi}, "kind": kind, "old_verdict": old, "new_verdict": new,
            "k_above": ka, "k_below": kb}


def test_vcell_formats():
    assert W.vcell(_r(0.1234, 0.05, 0.2, old="ahead", new="ahead", ka=3)) == "+0.123 [+0.050, +0.200] 3/0 of 3 ahead"
    assert W.vcell(_r(0.1234, 0.05, 0.2, new="ahead", ka=3)).endswith("ahead § (preliminary: level)")
    assert W.vcell(_r(-0.1, -0.2, -0.01, kind="runs", new="behind"), stable=False) == \
        "-0.100 [-0.200, -0.010] behind † § (preliminary: level)"
    assert W.vcell(_r(5.0, 1.0, 9.0, kind="zero-shot"), nd=1) == "+5.0 [+1.0, +9.0]"
    assert W.vcell(None) == "—"


def test_transfer_cells_are_a15s():
    a15 = _rows("a15_t")
    names = {"FlakeBench → ReproFlake": ("flakebench", "reproflake"), "ReproFlake → FlakeBench": ("reproflake", "flakebench")}
    n = 0
    for row in REC["rows"]["transfer"]:
        if row[0] not in names:
            assert "[" not in row[5] + row[6]          # without shared repositories: k/3 only, as a preliminary analysis
            continue
        method = "raw" if row[2] == "raw" else "bcts"
        for col, what in ((5, "transfer_minus_floor"), (6, "transfer_minus_in_dataset")):
            k = ("category_transfer", "main", *names[row[0]], row[1], method, what)
            if k not in a15:
                assert row[col] == "—" and row[4].startswith("—"), k      # transfer-only: no in-dataset run
                continue
            _check_cell(row[col], a15[k], k)
            n += 1
    assert n == sum(1 for k in a15 if k[1] == "main" and k[-1] != "in_dataset_minus_floor")


def test_context_cells_are_a15s_and_a17s_rule():
    a15, a17 = _rows("a15_f7"), _rows("a17")
    ds = {"ReproFlake": "reproflake", "IDoFT": "idoft"}
    for row in REC["rows"]["context"]:
        d, model, metric, method = ds[row[0]], row[1], row[2], row[3].lower()
        if metric.startswith("Brier skill"):
            _check_cell(row[6], a17[("context", d, model, method, "brier_skill_rule", "context")])
            arms = ("level:test_only", "level:context" if model == "Kev-4B" else "level:no_sentence")
            assert [row[4], row[5]] == [f"{a17[('context', d, model, method, 'brier_skill_rule', a)]['point']:.3f}"
                                        for a in arms]
        elif metric.startswith("ID/OD/TD"):
            assert row[6].endswith("(project-only, 1,000)")
        else:
            stat = "macro_f1" if metric.startswith("Four-way") else "auprc"
            k = ("context", d, model, method, stat, "context")
            _check_cell(row[6], a15[k], k)
    jev_brier = [r for r in REC["rows"]["context"] if r[0] == "IDoFT" and r[1] == "Jev" and r[2].startswith("Brier")]
    assert len(jev_brier) == 1 and "§ (preliminary: ahead)" in jev_brier[0][6]          # D2's hedge
    assert " ahead" not in jev_brier[0][6].split("§")[0]


def test_jev_run_2_under_the_rule():
    pts = _j("rule")["j_repeat"]["points"]
    assert REC["jev_run2_brier_rule"]["idoft"] == pytest.approx(pts["no_sentence@2"]["rule"] - pts["test_only@2"]["rule"])
    run2 = {r[0]: r[7] for r in REC["rows"]["context"] if r[1] == "Jev" and r[2].startswith("Brier")}
    assert run2 == {"ReproFlake": "+0.119", "IDoFT": "+0.058"}            # printed by final_tables.py, 2026-11-11


def test_baselines_cells_and_labelling_marks():
    """‡ = the verdict differs between L9's three labellings (L10, the project decisions of 2026-11-24), FL's rows too."""
    a8 = _rows("a15_a8")
    changes = W.labelling_changes(_j("l9"))
    stats = [s for s, *_ in W.A8_STATS]
    n = 0
    for row in REC["rows"]["baselines"]:
        model, base = row[0], row[1]
        for (stat, _, nd, _), cell in zip(W.A8_STATS, row[2:]):
            k = ("budget_seeds", base, model, "raw", stat)
            _check_cell(cell, a8[k], k, nd=nd)
            assert ("‡" in cell) == ((model, base, stat) in changes), (k, cell)
            n += 1
    assert n == len(a8) == 72 and len(stats) == 4                 # nine models with FlakyLens focal (FL release)
    assert "FlakyLens focal" in {r[0] for r in REC["rows"]["baselines"]}
    assert sum("‡" in c for r in REC["rows"]["baselines"] for c in r[2:]) == len(changes)
    assert REC["labelling_changes"] == [{"model": m, "baseline": b, "stat": s, "changed_by": v}
                                        for (m, b, s), v in sorted(changes.items())]
    fake = {"cells": [{"family": "detection", "key": ["Length-only", "M", "auprc_fold"], "differs": True,
                       "changed_by": ["flaky_wins"]},
                      {"family": "detection", "key": ["Length-only", "N", "auprc_fold"], "differs": False,
                       "changed_by": []},
                      {"family": "3b", "key": ["M", "CodeBERT CE", "auprc_fold"], "differs": True,
                       "changed_by": ["conflicts_left_out"]}]}
    assert W.labelling_changes(fake) == {("M", "Length-only", "auprc_fold"): ["flaky_wins"]}


def test_captions_and_notes_placed():
    assert REC["captions_missing"] == {} and all(all(v.values()) for v in REC["caption_elements"].values())
    caps = REC["captions"]
    mc = "Monte Carlo error of about 0.003 on a bound"
    kept = "4 tests (3 on FlakeBench, 1 on ReproFlake) reached the model under their real name"
    for key in ("categories-flakebench", "categories-reproflake", "usefulness-detection", "usefulness-categorization",
                "context", "transfer"):
        assert kept in caps[key], key
    for key in ("categories-flakebench", "usefulness-detection", "usefulness-idoft-nonflaky"):
        assert mc in caps[key], key
    assert W.TOP2_NOTE in caps["usefulness-categorization"]
    assert "both caveats" in caps["baselines"] and "§" in caps["context"] and "†" in caps["transfer"]
    # the block captions carry the transfer table's denominators (the kept-name note's "4 tests" is not one)
    assert "836 target tests" in caps["transfer"] and "243 target tests" in caps["transfer"]


def test_text_block_tests():
    tb = REC["text_block_tests"]
    assert tb == {t: {"dataset": "reproflake", "project": "apache/servicecomb-java-chassis", "scored": True}
                  for t in ("reproflake-0223", "reproflake-0235")}


def test_monte_carlo_spread_of_a_published_bound():
    """The note's error is measured on 1,000-resample bounds (A15's replicates), not A15's 10,000-resample SE."""
    mc = REC["monte_carlo"]
    a15 = json.loads((ROOT / W.SRC["a15"]).read_text(encoding="utf-8"))
    parts = [json.loads((ROOT / W.SRC[f"a15_{p}"]).read_text(encoding="utf-8"))["rows"]
             for p in ("categories", "a8", "f7", "t")]
    assert W.mc_spread(a15, parts) == mc
    assert mc["borderline_cells"] == sum(f["borderline"] for f in a15["summary"].values())
    assert mc["replicates"] == 10 and mc["se_10000"] == a15["median_mcse_borderline"]
    assert 2.5 < mc["se_1000"] / mc["se_10000"] < 3.6                      # about sqrt(10), as the resample counts imply
    assert abs(mc["settled"] - a15["mc_z"] * mc["se_1000"]) < 1e-12
    note = W.mc_note(mc)
    assert all(note in REC["captions"][k] for k in ("categories-flakebench", "usefulness-detection"))
    # hand-built: two replicates of one borderline cell, bounds 0.004 / 0.006 -> SD 0.001414
    cell = {"key": ["context", "x"], "replicates": [{"old": {"lo": 0.004, "hi": 0.5}, "new": {"lo": 0.004, "hi": 0.5}},
                                               {"old": {"lo": 0.006, "hi": 0.5}, "new": {"lo": 0.006, "hi": 0.5}}]}
    far = {"key": ["context", "y"], "replicates": [{"old": {"lo": 0.2, "hi": 0.5}, "new": {"lo": 0.2, "hi": 0.5}}] * 2}
    fake = {"near": 0.01, "near_per_100": 1.0, "replicate": 5000, "mc_z": 2, "median_mcse_borderline": 0.0005,
            "resamples": {"context": 10000}, "summary": {"context": {"borderline": 1}}}
    got = W.mc_spread(fake, [[cell, far]])                 # bound SDs 0.001414, 0, 0.001414, 0 -> median 0.000707
    assert got["borderline_cells"] == 1 and got["bounds"] == 4 and got["replicates"] == 2
    assert abs(got["se_1000"] - 0.0007071067811865) < 1e-12 and abs(got["settled"] - 0.0014142135623731) < 1e-12
    with pytest.raises(SystemExit, match="borderline cells"):
        W.mc_spread({**fake, "summary": {"context": {"borderline": 2}}}, [[cell, far]])
    with pytest.raises(SystemExit, match="replicates"):
        W.mc_spread({**fake, "replicate": 1000}, [[cell, far]])


def test_a_full_run_rewrites_the_saved_outputs(tmp_path):
    """main() into a temporary folder gives the saved tables and record byte for byte."""
    rec = W.main(out=tmp_path)
    assert rec["monte_carlo"] == REC["monte_carlo"]
    out = ROOT / "results" / "final" / "tables"
    for name in ("tables.json", "tables.md"):
        assert (tmp_path / name).read_bytes() == (out / name).read_bytes(), name


def test_notes_on_hand_built_inputs():
    note = W.mc_note({"se_1000": 0.00342, "se_10000": 0.00112, "settled": 0.00684, "replicates": 10})
    assert note == ("Intervals from 1,000 project resamples carry Monte Carlo error of about 0.003 on a bound (the "
                    "median spread of a borderline bound across 10 replicates of 1,000; 0.001 at 10,000 "
                    "resamples), so a bound within about 0.007 of zero is not settled.")
    u = {"unplaced": {"flakebench|scored|declaration kept": 2, "reproflake|scored|declaration kept": 5}}
    assert W.kept_name_note(u).startswith("Every scored test is kept: 7 tests (2 on FlakeBench, 5 on ReproFlake)")


def test_captions_carry_no_internal_task_labels():
    """the project decisions of 2026-11-24: no "A15's", "(F6)" or "(F2)" in a caption the report inputs, on any line of the
    .tex (not only the caption line); P2's own tables keep their labels."""
    for p in (W.OUT / "tex").glob("*.tex"):
        assert W.internal_labels(p.read_text(encoding="utf-8")) == [], p.name
    assert all(W.internal_labels(c) == [] for c in REC["captions"].values())
    p2 = (ROOT / "results/report_package/tex/drops.tex").read_text(encoding="utf-8")
    assert "(F2)" in p2                                                   # The preliminary analysis's own table is left as submitted
    assert W.internal_labels("across A15's 10 replicates (F6); macro-F1, A8 cells") == ["A15's", "(F6)"]
    t = W.adopt(W.P2.Table("k", "T", ["a"], "note (F6) here"))
    assert t.note == "note here"


def test_tex_marks_and_labels():
    tex = {p.stem: p.read_text(encoding="utf-8") for p in (W.OUT / "tex").glob("*.tex")}
    assert set(tex) == set(REC["rows"])
    for k, s in tex.items():
        assert rf"\label{{tab:final-{k}}}" in s and "report_package" not in s
        assert "§" not in s and "‡" not in s and "†" not in s
    assert r"\S{}" in tex["context"] and r"$^\ddagger$" in tex["baselines"]


def test_no_barred_words():
    blob = MD + json.dumps(REC, ensure_ascii=False) + "".join(
        p.read_text(encoding="utf-8") for p in (W.OUT / "tex").glob("*.tex"))
    assert W.barred_words(blob) == []
    assert W.barred_words("RQ1a") == ["RQ1a"]
