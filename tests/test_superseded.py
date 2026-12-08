"""Superseded outputs: the banner is idempotent and scoped, and the fix-absent BCTS refit in the zero-shot pooling."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("superseded", ROOT / "scripts" / "superseded.py")
superseded = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(superseded)


def test_banner_once_and_scoped(tmp_path, monkeypatch):
    monkeypatch.setattr(superseded, "ROOT", tmp_path)
    (tmp_path / "a.md").write_text("# Title\n\nbody\n", encoding="utf-8")
    e = ("a.md", "w", "pooled AUPRC", "superseded for ranking", "results/x.md", "cmd")
    assert superseded.banner(e) and not superseded.banner(e)
    text = (tmp_path / "a.md").read_text(encoding="utf-8")
    assert text.count(superseded.MARK) == 1 and "for ranking.** Pooled AUPRC. Use results/x.md instead." in text
    assert text.startswith("# Title\n\n> **")


def test_every_entry_holds():
    if not (ROOT / "results/decisions/decisions.md").exists():
        pytest.skip("outputs not present")
    problems = [p for e in superseded.ENTRIES for p in superseded.check(e)]
    assert problems == []


def test_zeroshot_pooled_fix_absent_keeps_absent_bias_at_zero():
    from src.calibration.posthoc import BiasCorrectedTS
    rng = np.random.default_rng(0)
    z = rng.normal(size=(40, 6))
    y = rng.choice([0, 1, 2, 3, 4], 40)                    # class 5 absent from the fit set
    free = BiasCorrectedTS().fit(z, y, [f"t{i}" for i in range(40)]).params()
    fixed = BiasCorrectedTS(fix_absent=True).fit(z, y, [f"t{i}" for i in range(40)]).params()
    assert fixed["bias"][5] == 0.0 and free["bias"][5] != 0.0
