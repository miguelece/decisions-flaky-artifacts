"""The Laya context-length comparison on stand-in predictions (no GPU)."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

from src.data.datasets import FLAKEBENCH_CSV

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _write_run(root, run, seed, strength, truncated, rng, finished=True):
    from src.pipeline import fold_splits, target, write_predictions
    for k in range(1, 5):
        s = fold_splits(k, "flakebench")
        d = root / run / f"fold{k}_seed{seed}"
        d.mkdir(parents=True)
        for split in ("val", "test"):
            t = np.array([target(r, "binary") for r in s[split]])
            z = np.stack([np.zeros(len(t)), rng.normal(0, 1, len(t)) + strength * t], axis=1)
            write_predictions(d / f"predictions_{split}.jsonl", s[split], z, [truncated] * len(t), k, seed, "binary")
        (d / "train_info.json").write_text(json.dumps({"best_epoch": 2}), encoding="utf-8")
        if finished or k < 4:
            (d / "metrics.json").write_text("{}", encoding="utf-8")


@pytest.mark.skipif(not Path(FLAKEBENCH_CSV).exists(), reason="data/raw absent")
def test_context_length_end_to_end_on_stand_in_runs(tmp_path, monkeypatch):
    context_length = _load("laya_context_length")
    monkeypatch.setattr(context_length.laya_sweeps, "RUNS", tmp_path / "runs")
    monkeypatch.setattr(context_length, "OUT", tmp_path / "out")
    rng = np.random.default_rng(0)
    runs = {512: "short", 1024: "mid", 8192: "long"}
    spec = {"short": (0.5, True), "mid": (0.5, False), "long": (3.0, False)}
    for run, (a, trunc) in spec.items():
        for seed in (42, 43):
            _write_run(tmp_path / "runs", run, seed, a, trunc, rng, finished=(run, seed) != ("mid", 43))
    context_length.main(runs=runs, seeds=(42, 43))
    out = json.loads((tmp_path / "out" / "context.json").read_text(encoding="utf-8"))

    assert out["missing"] == ["mid seed 43"]
    assert list(out["lengths"]["1024"]["per_seed"]) == ["42"]
    assert out["lengths"]["512"]["over_seeds"]["truncated_share"]["mean"] == 1.0
    assert out["lengths"]["8192"]["over_seeds"]["truncated_share"]["mean"] == 0.0
    long_minus_short = out["differences"]["8192-512"]
    assert long_minus_short["auprc"]["n"] == 2 and long_minus_short["auprc"]["mean"] > 0      # direction: a minus b
    assert long_minus_short["auprc_seeds_excluding_zero"] == {"above": 2, "below": 0}
    assert list(out["differences"]["1024-512"]["per_seed"]) == ["42"]                         # unfinished seed drops
    assert out["baseline_auprc"]["length"] == pytest.approx(0.075, abs=0.001)

    md = (tmp_path / "out" / "context.md").read_text(encoding="utf-8")
    assert "Not yet complete, not scored: mid seed 43." in md and "| 8192-512 |" in md
