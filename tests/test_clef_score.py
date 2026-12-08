"""One Clef detection score: the checks catch a binary Clef score anywhere, and pass on the saved outputs."""
import importlib.util
import json
import shutil
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("clef_score", ROOT / "scripts" / "clef_score.py")
clef_score = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(clef_score)

FILES = ("results/usefulness/usefulness.json", "results/examples/examples.json", "results/decisions/decisions.json",
         "results/prevalence/prevalence.json", "results/report_package/tables.md", "results/report_package/tex/usefulness-detection.tex")


def _have():
    return all((ROOT / f).exists() for f in FILES)


def test_saved_outputs_use_one_clef_score():
    if not _have():
        pytest.skip("outputs not present")
    assert all(ok for _, ok, _ in clef_score.checks())


def test_checks_catch_the_binary_score(tmp_path, monkeypatch):
    if not _have():
        pytest.skip("outputs not present")
    for f in FILES:
        (tmp_path / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / f, tmp_path / f)
    monkeypatch.setattr(clef_score, "ROOT", tmp_path)
    usefulness = json.loads((tmp_path / FILES[0]).read_text(encoding="utf-8"))
    rows = usefulness["detection"]["flakebench"]["models"]
    rows["Clef (binary)"] = rows.pop(clef_score.SIXWAY)
    (tmp_path / FILES[0]).write_text(json.dumps(usefulness), encoding="utf-8")
    decisions = json.loads((tmp_path / FILES[2]).read_text(encoding="utf-8"))
    decisions["models"]["clef"]["primary"] = "bcts"
    (tmp_path / FILES[2]).write_text(json.dumps(decisions), encoding="utf-8")
    t = tmp_path / FILES[4]
    t.write_text(t.read_text(encoding="utf-8") + "\n| Clef (binary) | 0.126 |\n", encoding="utf-8")
    bad = [w for w, ok, _ in clef_score.checks() if not ok]
    assert bad == ["Usefulness: FlakeBench detection row", "Decision analysis: Clef primary calibration",
                   "Report package tables.md: no binary Clef row"]
