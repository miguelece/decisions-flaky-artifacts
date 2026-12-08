"""The report package: the table renderers, the example rule and checks, the shared-text scan, and the fold-averaged
AUPRC against the names-in-input results on the saved predictions."""
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("report_package", ROOT / "scripts" / "report_package.py")
report_package = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(report_package)


def test_cells_and_tex_escaping():
    assert report_package.ci({"point": 0.5, "lo": 0.4, "hi": 0.6, "sd": 0.01}) == "0.500 [0.400, 0.600] (SD 0.010)"
    assert report_package.ci({"point": 0.5, "lo": 0.4, "hi": 0.6, "sd": 0.01}, sd=False) == "0.500 [0.400, 0.600]"
    assert report_package.diff({"point": 0.05, "lo": 0.01, "hi": 0.1}) == "+0.050 [+0.010, +0.100]*"
    assert report_package.diff({"point": 0.05, "lo": -0.01, "hi": 0.1, "excludes_zero": False}).endswith("]")
    t = report_package.Table("k", "A & B", ["x_1", "50%"]).block("cap", [["a ± b", "→"]])
    tex = t.tex()
    assert r"A \& B" in tex and r"x\_1 & 50\%" in tex and r"a $\pm$ b & $\to$" in tex and r"\label{tab:k}" in tex
    assert "| x_1 | 50% |" in t.md()


def _ex(tid, lines, code="@Test\npublic void testMethod() {\n}", cue=""):
    return {"test_id": tid, "lines": str(lines), "excerpt": code, "cue_line": cue, "project": "p", "label": "l",
            "scores": {}}


def test_pick_takes_first_short_right_else_contrast_and_first_short_wrong():
    examples = {s: {"examples": {"right": [_ex("r1", 20), _ex("r2", 10)], "wrong": [_ex("w1", 9)],
                                 "contrast": [_ex("c1", 5)]}} for s in report_package.SECTION_MODELS}
    examples["IDoFT detection"]["examples"]["right"] = [_ex("r9", 30)]
    got = [(x["section"], x["group"], x["test_id"]) for x in report_package.pick_examples(examples)]
    assert ("FlakeBench detection", "right", "r2") in got and ("FlakeBench detection", "wrong", "w1") in got
    assert ("IDoFT detection", "contrast", "c1") in got and len(got) == 8


def test_example_checks_catch_pairs_names_and_formatting():
    names = {"cases": [{"test_id": "fb-2", "kind": "declaration kept"}]}
    picked = [_ex("fb-1", 3), _ex("fb-3", 3), _ex("fb-2", 3), _ex("fb-4", 20),
              _ex("fb-5", 3, code="void realName() {}"), _ex("fb-6", 3, code="x\ntestMethod", cue="indentation")]
    problems = " | ".join(report_package.check_examples(picked, {}, names))
    for s in ("fb-3 shows the same code as fb-1", "fb-2: its own name", "fb-4: 20 lines", "fb-5: the test's name",
              "fb-6: the cue is about formatting"):
        assert s in problems
    assert report_package.check_examples([_ex("fb-1", 3)], {}, names) == []


def test_scan_ignores_code_blocks(tmp_path, monkeypatch):
    monkeypatch.setattr(report_package, "ROOT", tmp_path)
    p = tmp_path / "x.md"
    p.write_text("fine text\n```java\nthrow new Error(flaw);\n```\n", encoding="utf-8")
    q = tmp_path / "y.md"
    q.write_text("an error in the rows, and a flaw\n", encoding="utf-8")
    assert report_package.scan_shared([p]) == {}
    assert set(report_package.scan_shared([q])["y.md"]) == {"error", "flaw"}


def test_shared_package_is_clean():
    out = ROOT / "results/report_package"
    if not (out / "values.json").exists():
        pytest.skip("package not built")
    v = json.loads((out / "values.json").read_text(encoding="utf-8"))
    assert v["problems"] == [] and v["hits"] == {}
    assert report_package.scan_shared([out / "README.md"]) == {}


def test_fold_auprc_matches_names_in_input():
    names_path = ROOT / "results/names_in_input/names.json"
    if not (names_path.exists() and (ROOT / "results/runs/kev4b").exists()
            and (ROOT / "results/hosted_zeroshot/jev/jev.jsonl").exists()):
        pytest.skip("saved predictions, the hosted answers or the names-in-input results not present")
    names = json.loads(names_path.read_text(encoding="utf-8"))["detection"]["flakebench"]["all"]["models"]
    mine = report_package.fold_auprc("flakebench")
    for name in ("Kev-4B (binary head)", "Kev-4B (six-way head)", "Jev (six-way P(flaky))", "Length-only"):
        for k in ("point", "lo", "hi"):
            assert mine[name][k] == pytest.approx(names[name]["value"][k], abs=1e-12), (name, k)
