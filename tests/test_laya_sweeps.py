"""The three-seed Laya aggregation on stand-in predictions (no GPU)."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

from src.data.datasets import FLAKEBENCH_CSV

ROOT = Path(__file__).resolve().parents[1]


def _load():
    spec = importlib.util.spec_from_file_location("laya_sweeps", ROOT / "scripts" / "laya_sweeps.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _write_run(root, run, dataset, task, seed, strength, rng, finished=True):
    from src.pipeline import CATEGORIES, fold_splits, target, write_predictions
    for k in range(1, 5):
        s = fold_splits(k, dataset)
        d = root / run / f"fold{k}_seed{seed}"
        d.mkdir(parents=True)
        for split in ("val", "test"):
            t = np.array([target(r, task) for r in s[split]])
            if task == "binary":
                z = np.stack([np.zeros(len(t)), rng.normal(0, 1, len(t)) + strength * t], axis=1)
            else:
                z = rng.normal(0, 1, (len(t), len(CATEGORIES)))
                z[:, 0] += 3.0
                z[np.arange(len(t)), t] += strength
            write_predictions(d / f"predictions_{split}.jsonl", s[split], z, [False] * len(t), k, seed, task)
        (d / "train_info.json").write_text(json.dumps({"best_epoch": 2}), encoding="utf-8")
        if finished or k < 4:                                  # an unfinished run lacks fold 4's metrics.json
            (d / "metrics.json").write_text("{}", encoding="utf-8")


@pytest.mark.skipif(not Path(FLAKEBENCH_CSV).exists(), reason="data/raw absent")
def test_sweeps_end_to_end_on_stand_in_runs(tmp_path, monkeypatch):
    sweeps = _load()
    monkeypatch.setattr(sweeps, "RUNS", tmp_path / "runs")
    monkeypatch.setattr(sweeps, "OUT", tmp_path / "sweeps")
    rng = np.random.default_rng(0)
    strength = {"rlcd": 3.0, "ce": 0.5}
    for name, a in strength.items():
        for seed in (42, 43):
            _write_run(tmp_path / "runs", name, "flakebench", "binary", seed, a, rng, finished=(name, seed) != ("ce", 43))
            _write_run(tmp_path / "runs", name + "_sixway", "flakebench", "sixway", seed, a, rng)
            _write_run(tmp_path / "runs", name + "_idoft_xfb", "idoft", "binary", seed, a, rng)
        _write_run(tmp_path / "runs", name + "_idoft", "idoft", "binary", 42, a, rng)    # the original seed-42 IDoFT run, the reference
    sweeps.main(models=("rlcd", "ce"), seeds=(42, 43))
    out = json.loads((tmp_path / "sweeps" / "laya_sweeps.json").read_text(encoding="utf-8"))
    det, six, idoft = (out["tables"][t] for t in ("flakebench_detection", "flakebench_sixway", "idoft_detection"))
    assert (det["primary"], six["primary"], idoft["primary"]) == ("platt", "bcts", "platt")

    # an unfinished seed is listed, not scored, and drops out of RLCD minus CE
    assert det["missing"] == ["ce seed 43"]
    assert list(det["models"]["ce"]["per_seed"]) == ["42"] and det["models"]["ce"]["over_seeds"]["auprc"]["n"] == 1
    assert list(det["rlcd_minus_ce"]) == ["42"] and det["rlcd_minus_ce"]["42"]["auprc"]["lo"] > 0

    rlcd = det["models"]["rlcd"]
    assert rlcd["per_seed"]["42"]["n"] == 8210 and rlcd["per_seed"]["42"]["n_flaky"] == 276
    assert rlcd["over_seeds"]["vs_length_seeds_excluding_zero_above"] == 2
    assert det["baseline_auprc"]["length"] == pytest.approx(0.075, abs=0.001)    # the pooled fresh length-only

    s6 = six["models"]["rlcd"]["per_seed"]["42"]
    assert set(s6["category_auprc_bcts"]) == {"async wait", "concurrency", "time", "unordered collections",
                                              "test order dependency"}
    assert s6["flaky_only_macro_f1_raw"] > 0.9                                   # strong stand-in signal
    assert six["models"]["rlcd"]["over_seeds"]["mean_category_auprc_raw"]["mean"] > \
        six["models"]["ce"]["over_seeds"]["mean_category_auprc_raw"]["mean"]
    assert six["flaky_only_floors"]["majority"] == pytest.approx(0.098, abs=0.001)   # the folds 1-4 floor

    assert idoft["models"]["rlcd"]["per_seed"]["42"]["n"] == 3693
    assert "auprc_nonflaky_positive" in idoft["models"]["rlcd"]["over_seeds"]
    assert idoft["baseline_auprc"]["length"] == pytest.approx(0.881, abs=0.001)
    ref = idoft["reference"]["rlcd_idoft seed 42"]
    assert set(ref["table_run_minus_reference"]) == {"auprc", "brier_skill_cal"}

    md = (tmp_path / "sweeps" / "laya_sweeps.md").read_text(encoding="utf-8")
    assert "Not yet complete, not scored: ce seed 43." in md
    assert "| rlcd_idoft (reference) | 42 |" in md and "Flaky-only macro-F1 floors" in md


@pytest.mark.skipif(not Path(FLAKEBENCH_CSV).exists(), reason="data/raw absent")
def test_kev_tables_reuse_sweeps_with_their_own_output_and_labels(tmp_path, monkeypatch):
    """Kev-4B's tables: own file, own title and difference label, no original-run reference rows."""
    spec = importlib.util.spec_from_file_location("kev_tables", ROOT / "scripts" / "kev_tables.py")
    kt = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kt)
    monkeypatch.setattr(kt.laya_sweeps, "RUNS", tmp_path / "runs")
    monkeypatch.setattr(kt.laya_sweeps, "OUT", tmp_path / "sweeps")
    monkeypatch.setattr(kt, "OUT", tmp_path / "kev")
    rng = np.random.default_rng(2)
    for name, a in {"kev": 3.0, "laya": 0.5}.items():
        _write_run(tmp_path / "runs", name + "_idoft_xfb", "idoft", "binary", 42, a, rng)
    for info in (tmp_path / "runs" / "kev_idoft_xfb").glob("fold*_seed42/train_info.json"):
        info.write_text("{}", encoding="utf-8")                         # Kev records no best epoch
    kt.main(models=("kev", "laya"), seeds=(42,), tables={"idoft_detection": kt.laya_sweeps.TABLES["idoft_detection"]})
    assert not (tmp_path / "sweeps").exists()                              # the Laya sweeps' output is untouched
    md = (tmp_path / "kev" / "kev_tables.md").read_text(encoding="utf-8")
    assert md.startswith("# Kev-4B beside") and "Kev-4B minus RLCD Laya-512, same seed and tests" in md
    assert "(reference)" not in md and "Not yet complete" not in md
    assert "| kev_idoft_xfb | 42 |" in md and "| final / final / final / final |" in md
    out = json.loads((tmp_path / "kev" / "kev_tables.json").read_text(encoding="utf-8"))
    assert out["tables"]["idoft_detection"]["rlcd_minus_ce"]["42"]["auprc"]["lo"] > 0     # kev minus laya, strong


@pytest.mark.skipif(not Path(FLAKEBENCH_CSV).exists(), reason="data/raw absent")
def test_sweeps_reference_only_table(tmp_path, monkeypatch):
    """While the queue runs, the IDoFT table may hold only the original IDoFT reference runs; they still print."""
    sweeps = _load()
    monkeypatch.setattr(sweeps, "RUNS", tmp_path / "runs")
    monkeypatch.setattr(sweeps, "OUT", tmp_path / "sweeps")
    _write_run(tmp_path / "runs", "rlcd_idoft", "idoft", "binary", 42, 1.0, np.random.default_rng(1))
    sweeps.main(models=("rlcd",), seeds=(42,), tables={"idoft_detection": sweeps.TABLES["idoft_detection"]})
    md = (tmp_path / "sweeps" / "laya_sweeps.md").read_text(encoding="utf-8")
    assert "reference runs only" in md and "| rlcd_idoft (reference) | 42 |" in md
    assert "Baselines on the same tests: length-only AUPRC 0.881" in md
