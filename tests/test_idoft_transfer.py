"""IDoFT -> FlakeBench transfer scoring on stand-in predictions (no GPU)."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest

from src.data.datasets import FLAKEBENCH_CSV

ROOT = Path(__file__).resolve().parents[1]


def _load():
    sys.path.insert(0, str(ROOT / "scripts"))
    spec = importlib.util.spec_from_file_location("idoft_transfer", ROOT / "scripts" / "idoft_transfer.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _logits(y, strength, rng):
    return np.stack([np.zeros(len(y)), rng.normal(0, 1, len(y)) + strength * (2 * y - 1)], axis=1)


def _write_xfb(root, run, seed, strength, rng, finished=True):
    """IDoFT fold runs with validation, test and FlakeBench predictions; `strength` separates the classes."""
    from src.pipeline import extra_test_rows, fold_splits, write_predictions
    fb = extra_test_rows("flakebench")
    for k in range(1, 5):
        s, d = fold_splits(k, "idoft"), root / run / f"fold{k}_seed{seed}"
        d.mkdir(parents=True)
        for name, rows in (("val", s["val"]), ("test", s["test"]), ("extra_flakebench", fb)):
            y = np.array([r["label_binary"] for r in rows])
            write_predictions(d / f"predictions_{name}.jsonl", rows, _logits(y, strength, rng), [False] * len(y), k,
                              seed, "binary")
        if finished or k < 4:
            (d / "metrics.json").write_text("{}", encoding="utf-8")


def _write_in_domain(root, run, seed, rng):
    from src.pipeline import fold_splits, write_predictions
    for k in range(1, 5):
        s, d = fold_splits(k, "flakebench"), root / run / f"fold{k}_seed{seed}"
        d.mkdir(parents=True)
        for split in ("val", "test"):
            y = np.array([r["label_binary"] for r in s[split]])
            write_predictions(d / f"predictions_{split}.jsonl", s[split], _logits(y, 1.0, rng), [False] * len(y), k,
                              seed, "binary")
        (d / "train_info.json").write_text(json.dumps({"best_epoch": 1}), encoding="utf-8")
        (d / "metrics.json").write_text("{}", encoding="utf-8")


@pytest.mark.skipif(not Path(FLAKEBENCH_CSV).exists(), reason="data/raw absent")
def test_transfer_end_to_end_on_stand_in_runs(tmp_path, monkeypatch):
    transfer = _load()
    runs = tmp_path / "runs"
    for mod in (transfer, transfer.laya_sweeps):
        monkeypatch.setattr(mod, "RUNS", runs)
    rng = np.random.default_rng(0)
    _write_xfb(runs, "codebert_ce_idoft_xfb", 42, 3.0, rng)
    _write_xfb(runs, "codebert_focal_idoft_xfb", 42, 0.0, rng)
    _write_xfb(runs, "codebert_focal_idoft_xfb", 43, 0.0, rng, finished=False)
    _write_in_domain(runs, "codebert_ce", 42, rng)
    models = {k: transfer.MODELS[k] for k in ("codebert_ce_idoft_xfb", "codebert_focal_idoft_xfb")}
    out = transfer.main(models=models, seeds=(42, 43), out_dir=tmp_path / "out", n_resamples=20)
    assert json.loads((tmp_path / "out" / "transfer.json").read_text(encoding="utf-8"))["sets"] == out["sets"]

    # The transfer sets: 48 shared repositories and 192 identical-input tests out
    assert {k: (v["n"], v["n_flaky"]) for k, v in out["sets"].items()} == \
        {"primary": (3926, 105), "all": (8210, 276), "no_identical": (8018, 210)}

    # an unfinished seed is listed, not scored
    assert out["missing"] == ["codebert_focal_idoft_xfb seed 43"]
    assert list(out["models"]["codebert_focal_idoft_xfb"]["per_seed"]) == ["42"]

    ce = out["models"]["codebert_ce_idoft_xfb"]["per_seed"]["42"]["primary"]
    assert ce["n"] == 3926 and len(ce["auprc_per_fold"]) == 4
    assert ce["methods"]["raw"]["auprc"] > 0.5 and ce["ci"]["auprc_raw"][0] > 0.1      # strong stand-in signal
    # Platt + EM on a well-separated score recovers the FlakeBench share from IDoFT's ~0.86
    assert ce["platt_em_source_prior"] > 0.8 and ce["em_converged"]
    assert ce["em_estimated_prior"] == pytest.approx(105 / 3926, abs=0.01)
    assert abs(ce["methods"]["platt_em"]["signed_gap_flaky_class"]) < 0.01 < ce["methods"]["raw"]["signed_gap_flaky_class"]
    from src.pipeline import class_prior, fold_splits
    assert ce["known_prior_source"] == pytest.approx(class_prior(fold_splits(1, "idoft")["train"], "binary")[1])
    # FlakyLens's class-weighted loss is calibrated at a uniform prior; a no-signal score ranks at the base rate
    fl = out["models"]["codebert_focal_idoft_xfb"]["per_seed"]["42"]["primary"]
    assert fl["known_prior_source"] == 0.5
    assert fl["methods"]["raw"]["auprc"] < 0.06

    # reference rows: the in-domain run pooled as in the Laya sweeps, and the length baselines, on each set
    ref = out["reference"]
    assert ref["in_domain"]["codebert_ce"]["seeds"] == [42] and ref["in_domain"]["laya512_ce"]["seeds"] == []
    assert ref["in_domain"]["codebert_ce"]["all"]["auprc"]["n"] == 1
    assert ref["baselines"]["all"]["length"]["auprc"] == pytest.approx(0.075, abs=0.001)
    md = (tmp_path / "out" / "transfer.md").read_text(encoding="utf-8")
    assert "FlakyLens (CodeBERT, focal)" in md and "Not scored (unfinished): codebert_focal_idoft_xfb seed 43" in md
