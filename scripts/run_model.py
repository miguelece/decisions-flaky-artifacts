"""Train, predict, calibrate and score one model config on FlakeBench folds.

    python scripts/run_model.py configs/codebert_ce.yaml --folds 1
    python scripts/run_model.py configs/laya512_ce.yaml --folds 1 2 3 4

Writes results/runs/<name>/fold<k>_seed<s>/{predictions_val,predictions_test}.jsonl, train_info.json,
metrics.json and summary.md (see src/pipeline.py).
"""
import argparse
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("USE_TF", "0")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.pipeline import load_config, run


def log(msg):
    print(time.strftime("%H:%M:%S"), msg, flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--folds", type=int, nargs="+", default=[1])
    ap.add_argument("--seed", type=int)
    args = ap.parse_args()
    cfg = load_config(args.config)
    if args.seed is not None:
        cfg["seed"] = args.seed
    for k in args.folds:
        run(cfg, k, log=log)


if __name__ == "__main__":
    main()
