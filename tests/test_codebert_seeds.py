"""The three-seed CodeBERT aggregation on stand-in predictions (no GPU)."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

from src.data.datasets import FLAKEBENCH_CSV

ROOT = Path(__file__).resolve().parents[1]


def _load():
    spec = importlib.util.spec_from_file_location("codebert_seeds", ROOT / "scripts" / "codebert_seeds.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_spread():
    seeds_script = _load()
    s = seeds_script.spread([0.1, 0.2, 0.3])
    assert s["mean"] == pytest.approx(0.2) and s["sd"] == pytest.approx(0.1)
    assert (s["min"], s["max"]) == (0.1, 0.3)


@pytest.mark.skipif(not Path(FLAKEBENCH_CSV).exists(), reason="data/raw absent")
def test_codebert_seeds_end_to_end_on_stand_in_runs(tmp_path, monkeypatch):
    from src.pipeline import CATEGORIES, fold_splits, target, write_predictions
    seeds_script = _load()
    monkeypatch.setattr(seeds_script, "RUNS", tmp_path)
    monkeypatch.setattr(seeds_script, "OUT", tmp_path / "codebert_seeds")
    rng = np.random.default_rng(0)
    strength = {"good": 3.0, "weak": 0.5}
    for k in range(1, 5):
        s = fold_splits(k)
        for name, a in strength.items():
            for seed in (42, 43):
                for task, suffix in (("binary", ""), ("sixway", "_sixway")):
                    d = tmp_path / f"{name}{suffix}" / f"fold{k}_seed{seed}"
                    d.mkdir(parents=True)
                    for split in ("val", "test"):
                        t = np.array([target(r, task) for r in s[split]])
                        if task == "binary":
                            z = np.stack([np.full(len(t), 3.0), rng.normal(0, 1, len(t)) + a * t], axis=1)
                        else:
                            z = rng.normal(0, 1, (len(t), len(CATEGORIES)))
                            z[:, 0] += 3.0
                            z[np.arange(len(t)), t] += a
                        write_predictions(d / f"predictions_{split}.jsonl", s[split], z, [False] * len(t), k, seed, task)
                    (d / "train_info.json").write_text(json.dumps({"best_epoch": 2}), encoding="utf-8")
    seeds_script.main(models=("weak", "good"), seeds=(42, 43))
    out = json.loads((tmp_path / "codebert_seeds" / "codebert_seeds.json").read_text(encoding="utf-8"))
    det, six = out["heads"]["detection"], out["heads"]["sixway"]
    assert det["primary"] == "platt" and six["primary"] == "bcts"
    good = det["models"]["good"]
    assert good["per_seed"]["42"]["n"] == 8210 and good["per_seed"]["42"]["n_flaky"] == 276
    assert good["per_seed"]["42"]["best_epoch"] == {"1": 2, "2": 2, "3": 2, "4": 2}
    assert good["over_seeds"]["vs_length_seeds_excluding_zero_above"] == 2      # signal far above length-only
    assert good["over_seeds"]["auprc"]["mean"] == pytest.approx(
        np.mean([good["per_seed"][s]["auprc"] for s in ("42", "43")]))
    assert det["baseline_auprc"]["length"] == pytest.approx(0.075, abs=0.001)   # the pooled fresh length-only baseline
    assert all(d["auprc"]["lo"] > 0 for d in det["ls_minus_ce"].values())       # "good" minus "weak"
    g6 = six["models"]["good"]["over_seeds"]
    assert g6["macro_f1_bcts"]["mean"] > six["models"]["weak"]["over_seeds"]["macro_f1_bcts"]["mean"]
    assert "Six-way head (calibration: BCTS)" in (tmp_path / "codebert_seeds" / "codebert_seeds.md").read_text(encoding="utf-8")
