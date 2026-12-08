"""Calibration vs flaky share on stand-in predictions and a few real resampled draws (no GPU)."""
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
    spec = importlib.util.spec_from_file_location("prevalence", ROOT / "scripts" / "prevalence.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _write_run(root, run, seed, strength, rng, finished=True):
    from src.pipeline import fold_splits, write_predictions
    for k in range(1, 5):
        s, d = fold_splits(k, "flakebench"), root / run / f"fold{k}_seed{seed}"
        d.mkdir(parents=True)
        for split in ("val", "test"):
            y = np.array([r["label_binary"] for r in s[split]])
            z = np.stack([np.zeros(len(y)), rng.normal(0, 1, len(y)) + strength * y - 3.0], axis=1)
            write_predictions(d / f"predictions_{split}.jsonl", s[split], z, [False] * len(y), k, seed, "binary")
        (d / "train_info.json").write_text(json.dumps({"best_epoch": 1}), encoding="utf-8")
        if finished or k < 4:
            (d / "metrics.json").write_text("{}", encoding="utf-8")


def _few_draws(n_draws=6):
    from src.data.datasets import load_flakebench
    from src.data.folds import load_folds
    from src.data.resample import SHARES, resample_fold
    folds = load_folds("flakebench")
    labels = {r["test_id"]: r["label_binary"] for r in load_flakebench()}
    drawn = {k: resample_fold([t for t, f in folds["fold_of"].items() if f == k], labels, fold=k, n_draws=n_draws)
             for k in range(1, 5)}
    return SHARES, drawn


@pytest.mark.skipif(not Path(FLAKEBENCH_CSV).exists(), reason="data/raw absent")
def test_prevalence_end_to_end_on_stand_in_runs(tmp_path, monkeypatch):
    prevalence = _load()
    runs = tmp_path / "runs"
    for mod in (prevalence, prevalence.laya_sweeps):
        monkeypatch.setattr(mod, "RUNS", runs)
    rng = np.random.default_rng(0)
    _write_run(runs, "strong", 42, 3.0, rng)
    _write_run(runs, "strong", 43, 3.0, rng, finished=False)
    _write_run(runs, "strong_balanced", 42, 3.0, rng)
    hosted = {"clef": prevalence.HOSTED["clef"]} if (prevalence.zeroshot.OUT / "clef" / "clef.jsonl").exists() else {}
    out = prevalence.main(run_models={"strong": "Strong", "strong_balanced": "Strong, balanced"}, hosted=hosted,
                  seeds=(42, 43), out_dir=tmp_path / "out", drawn=_few_draws(40))

    # Balanced training: known prior only for balanced runs; from the 50% training share it is the identity at a 50% share
    bal = out["models"]["strong_balanced"]["per_seed"]["42"]["per_share"]
    assert "known_prior" not in out["models"]["strong"]["per_seed"]["42"]["per_share"]["0.5"]["methods"]
    for x, v in bal["0.5"]["methods"]["known_prior"].items():
        assert v["mean"] == pytest.approx(bal["0.5"]["methods"]["raw"][x]["mean"], abs=1e-12)
    assert bal["0.015"]["methods"]["known_prior"]["signed_gap"]["mean"] < bal["0.015"]["methods"]["raw"]["signed_gap"]["mean"]
    assert "| Strong, balanced | known prior |" in (tmp_path / "out" / "prevalence.md").read_text(encoding="utf-8")
    assert out["missing"] == ["strong seed 43", "strong_balanced seed 43"]
    out["missing"] = ["strong seed 43"]
    assert json.loads((tmp_path / "out" / "prevalence.json").read_text(encoding="utf-8"))["n_draws"] == 40
    assert out["missing"] == ["strong seed 43"] and list(out["models"]["strong"]["per_seed"]) == ["42"]

    s = out["models"]["strong"]["per_seed"]["42"]
    half, low = s["per_share"]["0.5"], s["per_share"]["0.015"]
    # Platt is calibrated at the natural mix, so at a 50% share it under-predicts; EM recovers most of the shift
    assert half["methods"]["cal"]["signed_gap"]["mean"] < -0.1
    assert half["em_prior"]["mean"] == pytest.approx(0.5, abs=0.1)
    assert abs(half["methods"]["cal_em"]["signed_gap"]["mean"]) < 0.1
    assert low["em_prior"]["mean"] < 0.05
    # draw-independent probabilities: flaky-only ECE cannot move with the share, the all-tests ECE does
    assert s["robust"]["raw"]["flaky_only_ece"]["robust"]
    assert not s["robust"]["raw"]["ece_flaky_class"]["robust"]
    assert s["robust"]["raw"]["ece_flaky_class"]["shares_outside"] == [0.015, 0.03, 0.046, 0.1, 0.5]
    for share in ("0.015", "0.5"):
        assert s["per_share"][share]["methods"]["raw"]["auprc"]["mean"] > min(3 * float(share), float(share) + 0.2)
        iv = s["per_share"][share]["methods"]["cal"]["brier_skill"]
        assert iv["lo"] <= iv["mean"] <= iv["hi"]
    if hosted:
        c = out["models"]["clef"]
        assert c["kind"] == "zero-shot" and list(c["per_seed"]) == ["zero-shot"]
    md = (tmp_path / "out" / "prevalence.md").read_text(encoding="utf-8")
    assert "Not scored (unfinished): strong seed 43" in md and "| Strong | Platt/BCTS + EM |" in md
