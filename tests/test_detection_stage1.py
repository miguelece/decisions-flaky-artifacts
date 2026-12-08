"""The stage-1 detection rule and the aggregation script on stand-in predictions (no GPU)."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest

from src.data.datasets import FLAKEBENCH_CSV

ROOT = Path(__file__).resolve().parents[1]


def _load():
    spec = importlib.util.spec_from_file_location("detection_stage1", ROOT / "scripts" / "detection_stage1.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_rule():
    stage1 = _load()
    d = lambda p, lo, hi: {"point": p, "lo": lo, "hi": hi}
    assert stage1.rule({"a": d(0.02, 0.001, 0.05), "b": d(-0.01, -0.03, 0.01)}) == "Go"
    assert stage1.rule({"a": d(0.02, -0.01, 0.05)}) == "Ambiguous"
    assert stage1.rule({"a": d(-0.02, -0.05, 0.01), "b": d(0.0, -0.02, 0.02)}) == "No-go"


@pytest.mark.skipif(not Path(FLAKEBENCH_CSV).exists(), reason="data/raw absent")
def test_flakebench_end_to_end_on_stand_in_runs(tmp_path, monkeypatch):
    from src.pipeline import fold_splits, write_predictions
    stage1 = _load()
    monkeypatch.setattr(stage1, "RUNS", tmp_path)
    monkeypatch.setattr(stage1, "OUT", tmp_path / "detection_stage1")
    rng = np.random.default_rng(0)
    for k in range(1, 5):
        s = fold_splits(k)
        d = tmp_path / "stand_in" / f"fold{k}_seed42"
        d.mkdir(parents=True)
        for split in ("val", "test"):
            y = np.array([r["label_binary"] for r in s[split]])
            z = np.stack([np.full(len(y), 3.0), rng.normal(0, 1, len(y)) + 2.0 * y], axis=1)
            write_predictions(d / f"predictions_{split}.jsonl", s[split], z, [False] * len(y), k, 42, "binary")
    monkeypatch.setattr(sys, "argv", ["detection_stage1", "--decide", "stand_in"])
    stage1.main()
    out = json.loads((tmp_path / "detection_stage1" / "flakebench.json").read_text(encoding="utf-8"))
    m = out["models"]["stand_in"]
    assert m["n"] == 8210 and m["n_flaky"] == 276 and m["n_without_conflicting"] == 8210 - 94
    assert m["vs"]["length"]["lo"] > 0 and out["outcome"] == "Go"           # signal far above length-only
    assert m["baseline_auprc"]["length"] == pytest.approx(0.075, abs=0.001)  # the pooled fresh length-only baseline
    assert all(f["em_converged"] for f in m["folds"].values())


@pytest.mark.skipif(not Path(FLAKEBENCH_CSV).exists(), reason="data/raw absent")
def test_idoft_end_to_end_on_stand_in_idoft_runs(tmp_path, monkeypatch):
    from src.pipeline import fold_splits, write_predictions
    stage1 = _load()
    monkeypatch.setattr(stage1, "RUNS", tmp_path)
    monkeypatch.setattr(stage1, "OUT", tmp_path / "detection_stage1")
    rng = np.random.default_rng(0)
    for k in range(1, 5):
        s = fold_splits(k, "idoft")
        d = tmp_path / "stand_in" / f"fold{k}_seed42"
        d.mkdir(parents=True)
        for split in ("val", "test"):
            y = np.array([r["label_binary"] for r in s[split]])
            z = np.stack([np.zeros(len(y)), rng.normal(0, 1, len(y)) + 3.0 * y], axis=1)
            write_predictions(d / f"predictions_{split}.jsonl", s[split], z, [False] * len(y), k, 42, "binary")
    monkeypatch.setattr(sys, "argv", ["detection_stage1", "--dataset", "idoft", "--decide", "stand_in"])
    stage1.main()
    out = json.loads((tmp_path / "detection_stage1" / "idoft.json").read_text(encoding="utf-8"))
    m = out["models"]["stand_in"]
    assert out["dataset"] == "idoft" and not (tmp_path / "detection_stage1" / "flakebench.json").exists()
    assert m["n"] == 3693 and m["n_flaky"] == 3128 and m["n_without_conflicting"] == 3693 - 88
    assert m["per_category_auprc"] == {} and 0 < m["auprc_nonflaky_positive"] < 1
    assert m["baseline_auprc"]["length"] == pytest.approx(0.881, abs=0.001)  # the pooled fresh IDoFT length-only baseline
    assert m["vs"]["length"]["lo"] > 0 and out["outcome"] == "Go"
    assert "IDoFT release rule" in (tmp_path / "detection_stage1" / "idoft.md").read_text(encoding="utf-8")
