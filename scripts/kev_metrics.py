"""Calibration and metrics for Kev-4B runs, from the prediction files `kev_run_4bit.py` wrote.

`kev_run_4bit.py` (kev venv) writes predictions and `train_info.json` only. This step (flakycal venv) does for each
finished Kev run what `src/pipeline.py::run` does after a Laya run: calibrate on the fold's validation ids only, score
the test fold with `evaluate`, and write `metrics.json` and `summary.md` beside the predictions, so the sweep and
decision scripts (which key on `metrics.json`) take Kev runs like any other.

Each Kev run uses the task, dataset and calibration methods of its Laya counterpart (`RUN_CONFIG`), so Kev and Laya
tables compare the same methods: detection raw, TS, Platt, Platt + EM, known prior; six-way raw, TS, BCTS, BCTS + EM.
Predictions are realigned to the frozen fold rows by test id, and every row's label must equal our target for that
test (this checks the Choice option order against CATEGORIES). Kev states are never truncated (records over the
budget are pre-truncated in `data/processed/kev/`, `kev_lengths.py --truncate`), so `truncation` is 0.

    python scripts/kev_metrics.py           # every finished Kev run without metrics.json
    python scripts/kev_metrics.py --force   # recompute all
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.pipeline import (RUNS, calibrate, evaluate, fold_splits, load_config, read_predictions, summary_rows, target,
                          training_rows)

RUN_CONFIG = {"kev4b": "laya512_rlcd_advnone", "kev4b_sixway": "laya512_rlcd_advnone_sixway",
              "kev4b_idoft_xfb": "laya512_rlcd_advnone_idoft_xfb", "kev4b_balanced": "laya512_rlcd_advnone"}


def kev_config(run, seed):
    cfg = load_config(ROOT / "configs" / f"{RUN_CONFIG[run]}.yaml")
    return {**cfg, "name": run, "model": "kev", "seed": seed,
            "train_subsample": "balanced" if run.endswith("_balanced") else None}


def aligned_logits(path, rows, task):
    """Logits in `rows` order; refuses missing, extra or mislabelled tests."""
    by_id = {r["test_id"]: r for r in read_predictions(path)}
    ids = [r["test_id"] for r in rows]
    if set(by_id) != set(ids) or len(by_id) != len(ids):
        raise ValueError(f"{path}: prediction ids differ from the fold's ({len(by_id)} vs {len(ids)})")
    bad = [i for i, r in zip(ids, rows) if by_id[i]["label"] != target(r, task)]
    if bad:
        raise ValueError(f"{path}: {len(bad)} labels differ from the targets, e.g. {bad[:3]}")
    return np.array([by_id[i]["logits"] for i in ids], float)


def finished(d):
    """Scoring wrote every split: train_info.json is written last."""
    return (d / "train_info.json").exists() and (d / "predictions_test.jsonl").exists()


def score_run(run, d):
    fold, seed = (int(x) for x in d.name.removeprefix("fold").split("_seed"))
    cfg = kev_config(run, seed)
    splits = fold_splits(fold, cfg["dataset"])
    zv = aligned_logits(d / "predictions_val.jsonl", splits["val"], cfg["task"])
    zt = aligned_logits(d / "predictions_test.jsonl", splits["test"], cfg["task"])
    probs, cal_info = calibrate(cfg, splits["val"], zv, splits["test"], zt, training_rows(cfg, splits["train"], fold))
    metrics = evaluate(cfg, splits["test"], probs, cal_info)
    metrics["truncation"] = {"all": 0.0, "flaky": 0.0, "nonflaky": 0.0}
    (d / "metrics.json").write_text(json.dumps(metrics, indent=1, default=float) + "\n", encoding="utf-8")
    (d / "summary.md").write_text(summary_rows(cfg, metrics) + "\n", encoding="utf-8")
    return metrics


def main(force=False):
    done = []
    for run in RUN_CONFIG:
        for d in sorted((RUNS / run).glob("fold*_seed*")):
            if finished(d) and (force or not (d / "metrics.json").exists()):
                m = score_run(run, d)
                done.append(d)
                print(f"{run}/{d.name}: raw AUPRC {m['methods']['raw']['detection']['overall']['auprc']:.3f}")
    print(f"{len(done)} run(s) scored")
    return done


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    main(ap.parse_args().force)
