"""Kev metrics from prediction files, on stand-in predictions (no GPU, no kev venv)."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

from src.data.datasets import FLAKEBENCH_CSV

ROOT = Path(__file__).resolve().parents[1]


def _load():
    spec = importlib.util.spec_from_file_location("kev_metrics", ROOT / "scripts" / "kev_metrics.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _write_kev_run(runs, run, dataset, task, fold, seed, rng, flip_label=False):
    from src.pipeline import CATEGORIES, fold_splits, target, write_predictions
    s = fold_splits(fold, dataset)
    d = runs / run / f"fold{fold}_seed{seed}"
    d.mkdir(parents=True)
    for split in ("val", "test"):
        rows = list(s[split])[::-1]                                     # Kev's order need not be the fold's
        t = np.array([target(r, task) for r in rows])
        k = 2 if task == "binary" else len(CATEGORIES)
        z = rng.normal(0, 1, (len(t), k))
        z[np.arange(len(t)), t] += 2.0
        write_predictions(d / f"predictions_{split}.jsonl", rows, z, [False] * len(t), fold, seed, task)
        if flip_label and split == "test":
            lines = (d / "predictions_test.jsonl").read_text(encoding="utf-8").split("\n")
            row = json.loads(lines[0]); row["label"] = 1 - row["label"] if task == "binary" else (row["label"] + 1) % k
            lines[0] = json.dumps(row)
            (d / "predictions_test.jsonl").write_text("\n".join(lines), encoding="utf-8")
    (d / "train_info.json").write_text("{}", encoding="utf-8")
    return d


@pytest.mark.skipif(not Path(FLAKEBENCH_CSV).exists(), reason="data/raw absent")
def test_kev_metrics_match_the_laya_methods_and_skip_unfinished(tmp_path, monkeypatch):
    km = _load()
    monkeypatch.setattr(km, "RUNS", tmp_path)
    rng = np.random.default_rng(0)
    det = _write_kev_run(tmp_path, "kev4b", "flakebench", "binary", 1, 42, rng)
    six = _write_kev_run(tmp_path, "kev4b_sixway", "flakebench", "sixway", 2, 42, rng)
    unfinished = _write_kev_run(tmp_path, "kev4b", "flakebench", "binary", 2, 42, rng)
    (unfinished / "train_info.json").unlink()                            # still scoring
    done = km.main()
    assert set(done) == {det, six}
    m = json.loads((det / "metrics.json").read_text(encoding="utf-8"))
    assert list(m["methods"]) == ["raw", "ts", "platt", "platt_em", "known_prior"]
    assert m["n_test"] == 2015 and m["methods"]["raw"]["detection"]["overall"]["auprc"] > 0.3
    m6 = json.loads((six / "metrics.json").read_text(encoding="utf-8"))
    assert list(m6["methods"]) == ["raw", "ts", "bcts", "bcts_em"] and "sixway" in m6["methods"]["bcts"]
    assert not (unfinished / "metrics.json").exists()
    assert km.main() == []                                               # nothing left to do without --force


@pytest.mark.skipif(not Path(FLAKEBENCH_CSV).exists(), reason="data/raw absent")
def test_kev_metrics_refuse_a_label_that_disagrees_with_the_target(tmp_path, monkeypatch):
    km = _load()
    monkeypatch.setattr(km, "RUNS", tmp_path)
    d = _write_kev_run(tmp_path, "kev4b_sixway", "flakebench", "sixway", 1, 42, np.random.default_rng(1),
                       flip_label=True)
    with pytest.raises(ValueError, match="labels differ"):
        km.score_run("kev4b_sixway", d)
