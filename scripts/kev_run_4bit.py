"""Train Kev-4B (NF4 base, `v7-base` warm start) on one fold and score it. Runs in the `kev` venv.

Training is `kev.train` through `scripts/kev_train_4bit.py`'s NF4 loader patch, with the Kev fine-tuning setup:
`--init_from` the clean `v7-base` revision, `--max_state 7552`, 2 epochs at
lr 5e-5 and LoRA 16 (the Kev-4B recipe), effective batch 8 as v7-base trained (`--batch 4 --accum 2`), length-aware
batching (`--length_sort 1 --pass_tokens_max`). Kev's recipe has no validation-based stopping: validation ids are used
only to fit calibration, as for every model. Records come from `scripts/kev_data.py` (+ `kev_lengths.py
--truncate`). Weights go outside the repository (`~/kev_runs/<name>/fold<k>_seed<s>`, ~135 MB each).

Scoring loads the trained run on the same NF4 base, adapter unmerged (as trained), at temperature 1.0 (raw logits; the
`v7-base` checkpoint carries no fitted temperature, so a fine-tuned run's own is 1.0 as well). It writes
`results/runs/<name>/fold<k>_seed<s>/predictions_{val,test}.jsonl` in `src/pipeline.py::write_predictions`'s format
(logits in the label order: [no, yes] for detection, CATEGORIES for six-way), `predictions_extra_flakebench.jsonl` for
`--extra_test flakebench` (IDoFT -> FlakeBench transfer), and `train_info.json` (arguments, wall times, peak memory). Calibration and metrics
are computed afterwards from these files in the `flakycal` venv, as for Laya.

**GPU guard** (2026-10-27). Windows crashed three times (bugcheck 0x00020001, hypervisor error: 2026-10-18, -20 and
-27), each time as scoring began in the process that had just
trained. Scoring a full-length record takes about 11.9 GiB on this 11.94 GiB card, because Kev scores exactly (fp32,
math attention kernel, L x L scores) below kev.model.ROW_PASS_TOKENS. Past the card's memory, WSL's GPU path spills
into shared system memory instead of failing. So:
  1. one Kev process on the GPU at a time (`gpu_lock`), and only on a card that is free (`vram_ceiling`);
  2. every process caps its allocations below what was free at its start (`torch.cuda.set_per_process_memory_fraction`),
     so an overrun is a Python OutOfMemoryError, never an oversubscription;
  3. a run never scores in the process that trained: without --train_only / --score_only it runs the two as separate
     processes (`split_argv`);
  4. rows longer than EXACT_ROW_TOKENS score under Kev's own long-row kernels (`kev.predictors.long_row_kernels`:
     fp32, memory linear in L), and an exact read that still runs out is redone with them (`guarded_predict`).
     `train_info.json` lists those records under `guard`.

    cd ~/src/kev && source ~/.venvs/kev/bin/activate
    python <repo>/scripts/kev_run_4bit.py --dataset flakebench --task binary --fold 1 --seed 42 [--extra_test flakebench]
"""
import argparse
import contextlib
import fcntl
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed" / "kev"
RUNS = ROOT / "results" / "runs"
WEIGHTS = Path.home() / "kev_runs"
BASE, BASE_REVISION = "Qwen/Qwen3.5-4B-Base", "1001bb4d826a52d1f399e183466143f4da7b741b"
INIT_FROM = "jaredpalmer/kev-4b@c1b3758b14b30d9e0e7f2e90aa12a1823ff2df46"         # v7-base: no FlakeFlagger stage
MAX_STATE = 7552
PASS_TOKENS_MAX = 8192      # >= the longest record alone (7,552 state + its branch); confirm on the timed run
QID = "flaky"

GIB = 2 ** 30
VRAM_MARGIN = 3 * GIB // 4  # left outside the ceiling: the CUDA context's workspaces, kernels, fragmentation
MIN_FREE = 10 * GIB         # less free than this at start: something else holds the card
EXACT_ROW_TOKENS = 6144     # longer rows score under Kev's long-row kernels; an exact read at 6,144 needs ~9 GiB
GPU_LOCK = WEIGHTS / ".gpu.lock"


def vram_ceiling(free, total, margin=VRAM_MARGIN, min_free=MIN_FREE):
    """The bytes this process may allocate: what was free on the card at its start, less a margin. A card that is not
    free (another Kev job, a notebook, a local model server) is refused."""
    if free < min_free:
        raise SystemExit(f"GPU guard: {free / GIB:.1f} GiB free of {total / GIB:.1f}; a Kev run needs "
                         f"{min_free / GIB:.0f} GiB free. Something else holds the card (nvidia-smi).")
    return free - margin


@contextlib.contextmanager
def gpu_lock(path=None):
    """One Kev process on the GPU at a time: an exclusive, non-blocking flock held for the process's GPU work."""
    path = Path(path or GPU_LOCK)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a+") as f:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit(f"GPU guard: another Kev process holds {path}") from None
        f.seek(0); f.truncate(); f.write(f"{os.getpid()}\n"); f.flush()
        try:
            yield
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)


def split_argv(argv):
    """A run without --train_only / --score_only as its two processes: training, then scoring in a fresh one."""
    return [argv + ["--train_only"], argv + ["--score_only"]]


def guarded_predict(predict, request, set_exact_tokens, is_oom, clear, exact_tokens=EXACT_ROW_TOKENS):
    """(prediction, kernels) for one request under the ceiling: "exact", "efficient" (a row over exact_tokens, Kev's
    long-row kernels) or "efficient after OOM" (an exact read that ran out under the ceiling, redone with those kernels).
    Running out with them too stops the run (SystemExit), not the machine."""
    set_exact_tokens(exact_tokens)
    try:
        out = predict(request)
        return out, ("efficient" if out.get("kernels") else "exact")
    except Exception as e:
        if not is_oom(e):
            raise
    clear()
    set_exact_tokens(0)
    try:
        return predict(request), "efficient after OOM"
    except Exception as e:
        if is_oom(e):
            raise SystemExit("GPU guard: out of memory under the ceiling even with the long-row kernels") from None
        raise
    finally:
        set_exact_tokens(exact_tokens)


def run_name(dataset, task, extra_test=None, train_subsample=None, context=False):
    if dataset == "reproflake":                             # four-way only
        return "kev4b_reproflake" + ("_context" if context else "")
    name = "kev4b" + ("_sixway" if task == "sixway" else "") + ("_idoft" if dataset == "idoft" else "")
    return (name + ("_xfb" if extra_test == "flakebench" else "") + ("_balanced" if train_subsample else "")
            + ("_context" if context else ""))


def train_file(src, fold, seed, train_subsample=None):
    """The fold's training records, or its balanced subsample (`kev_data.py --balanced`)."""
    if train_subsample == "balanced":
        return src.parent / f"{src.name}_balanced" / f"fold{fold}_seed{seed}_train.jsonl"
    return src / f"fold{fold}_train.jsonl"


def train_argv(data, out, seed, epochs=2, pass_tokens_max=PASS_TOKENS_MAX):
    return ["kev.train", "--base", BASE, "--base_revision", BASE_REVISION, "--init_from", INIT_FROM,
            "--lr", "5e-5", "--lora", "16", "--epochs", str(epochs), "--batch", "4", "--accum", "2",
            "--dtype", "bf16", "--weights_dtype", "bf16", "--checkpointing", "1", "--max_state", str(MAX_STATE),
            "--length_sort", "1", "--pass_tokens_max", str(pass_tokens_max), "--seed", str(seed), "--device", "cuda",
            "--data", str(data), "--out", str(out)]


def label_index(q):
    """A Kev question's label as our integer target: Noul false/true -> 0/1, Choice -> index in its criteria order."""
    return int(q["label"]) if q["type"] == "noul" else list(q["criteria"]).index(q["label"])


def prediction_row(record, logits_by_key, fold, seed):
    """One `write_predictions` row from a Kev record and LocalPredictor's {key: logit} for its question."""
    q = record["questions"][QID]
    keys = ["false", "true"] if q["type"] == "noul" else list(q["criteria"])
    z = [float(logits_by_key[k]) for k in keys]
    m = max(z)
    e = [math.exp(v - m) for v in z]
    return {"test_id": record["_meta"]["id"], "fold": fold, "seed": seed, "label": label_index(q),
            "probs": [v / sum(e) for v in e], "logits": z, "truncated": False}


def scoring_request(record, src):
    """The record with a `src` tag on each question. Kev's scoring path (`kev.data.materialize`) requires one; it is a
    source tag only (the trainer and `encode` never read it), so the logits do not depend on it."""
    return {**record, "questions": {qid: {"src": src, **q} for qid, q in record["questions"].items()}}


def read(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").split("\n") if line.strip()]


def extra_records(dataset):
    """Every test of `dataset`'s frozen folds once (fold 1's three splits hold them all), detection question."""
    return [r for s in ("train", "val", "test") for r in read(DATA / f"{dataset}_binary" / f"fold1_{s}.jsonl")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", choices=["flakebench", "idoft", "reproflake"], required=True)
    ap.add_argument("--task", choices=["binary", "sixway", "fourway"], required=True)
    ap.add_argument("--fold", type=int, required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--extra_test", choices=["flakebench"], default=None)
    ap.add_argument("--epochs", type=int, default=2)
    ap.add_argument("--pass_tokens_max", type=int, default=PASS_TOKENS_MAX)
    ap.add_argument("--score_only", action="store_true", help="skip training; score the weights already saved")
    ap.add_argument("--train_only", action="store_true",
                    help="train and save, no scoring. Without either flag a run is these two processes in turn (GPU "
                         "guard: scoring right after training in one process crashed the machine three times)")
    ap.add_argument("--train_subsample", choices=["balanced"], default=None,
                    help="train on the fold's balanced subsample (validation and test unchanged)")
    ap.add_argument("--context", action="store_true",
                    help="the records with context, callees and setup one level deep (`scripts/context_kev_inputs.py`), "
                         "run `<name>_context`")
    ap.add_argument("--score_on", choices=["flakebench", "reproflake"], default=None,
                    help="category transfer: with --score_only, score this run's saved category model on the other "
                         "dataset's fold-k test tests (`scripts/category_transfer_kev_inputs.py`), run `<name>_on_<dataset>`")
    a = ap.parse_args()
    if a.score_on and not (a.score_only and {a.dataset, a.score_on} == {"flakebench", "reproflake"}
                           and a.task in ("sixway", "fourway") and not (a.context or a.extra_test or
                                                                        a.train_subsample)):
        ap.error("--score_on is --score_only for a FlakeBench six-way or ReproFlake four-way run, on the other dataset")
    if a.train_subsample and (a.task != "binary" or a.extra_test):
        ap.error("--train_subsample is for FlakeBench detection runs")
    if a.score_only and a.train_only:
        ap.error("--score_only and --train_only exclude each other")
    if a.dataset == "idoft" and a.task == "sixway":
        ap.error("IDoFT has no flakiness categories")
    if (a.dataset == "reproflake") != (a.task == "fourway") or (a.dataset == "reproflake" and
                                                               (a.extra_test or a.train_subsample)):
        ap.error("ReproFlake runs the four-way task only, with no extra test set or subsample")
    if a.context and (a.extra_test or a.train_subsample):
        ap.error("--context runs have no extra test set or subsample")
    if not (a.train_only or a.score_only):               # GPU guard 3: never score in the process that trained
        for argv in split_argv(sys.argv[1:]):
            rc = subprocess.call([sys.executable, str(Path(__file__).resolve()), *argv])
            if rc:
                sys.exit(rc)
        return
    with gpu_lock():                                       # GPU guard 1
        run(a, ap)


def run(a, ap):
    """One process's GPU work: training (--train_only) or scoring (--score_only), under the GPU guard's ceiling."""
    src = DATA / (f"{a.dataset}_{a.task}" + ("_context" if a.context else ""))
    name = run_name(a.dataset, a.task, a.extra_test, a.train_subsample, a.context)
    weights = WEIGHTS / name / f"fold{a.fold}_seed{a.seed}"
    out = RUNS / (name + (f"_on_{a.score_on}" if a.score_on else "")) / f"fold{a.fold}_seed{a.seed}"
    head = weights / "head.pt"
    if a.score_only and not (head.is_file() and head.stat().st_size > 0):     # a crash leaves zero-length files
        ap.error(f"--score_only: no complete trained run at {weights}")
    out.mkdir(parents=True, exist_ok=True)

    import torch
    sys.path.insert(0, str(ROOT / "scripts"))
    import kev_train_4bit                                  # noqa: F401  (patches the backbone loader to NF4)
    import kev.predictors
    import kev.train
    from kev.checkpoint import LoadOptions
    from kev.device import out_of_memory
    from kev.model import training_context
    from kev.predictors import LocalPredictor

    free, total = torch.cuda.mem_get_info()               # GPU guard 1-2: a free card, and a ceiling below it
    ceiling = vram_ceiling(free, total)
    torch.cuda.set_per_process_memory_fraction(ceiling / total)
    guard = {"free_at_start_GiB": free / GIB, "total_GiB": total / GIB, "ceiling_GiB": ceiling / GIB,
             "exact_row_tokens": EXACT_ROW_TOKENS}

    if a.train_only:                                       # no train_info.json: the run is not finished until scored
        t0 = time.time()
        sys.argv = train_argv(train_file(src, a.fold, a.seed, a.train_subsample), weights, a.seed, a.epochs,
                              a.pass_tokens_max)
        kev.train.main()
        print(json.dumps({"trained": str(weights), "train_seconds": time.time() - t0,
                          "train_peak_GiB": torch.cuda.max_memory_allocated() / GIB, "guard": guard}))
        return
    train_seconds = train_peak = None                      # see the run's training_metrics.json

    t1 = time.time()
    predict = LocalPredictor(weights, "cuda", LoadOptions(merge=False, temperature=1.0),
                             context={**training_context(MAX_STATE), "truncate": False})
    splits = {s: read(src / f"fold{a.fold}_{s}.jsonl") for s in ("val", "test")}
    if a.score_on:                                         # category transfer: the source run's own val predictions fit BCTS
        splits = {"test": read(DATA / f"{src.name}_on_{a.score_on}" / f"fold{a.fold}_test.jsonl")}
    if a.extra_test:
        splits[f"extra_{a.extra_test}"] = extra_records(a.extra_test)
    kernels = {}                                           # GPU guard 4: records not read with the exact kernel
    for split, recs in splits.items():
        with (out / f"predictions_{split}.jsonl").open("w", encoding="utf-8", newline="\n") as f:
            for r in recs:
                res, how = guarded_predict(predict, scoring_request(r, f"{a.dataset}_{a.task}"),
                                           lambda n: setattr(kev.predictors, "ROW_PASS_TOKENS", n), out_of_memory,
                                           torch.cuda.empty_cache)
                if how != "exact":
                    kernels[r["_meta"]["id"]] = how
                f.write(json.dumps(prediction_row(r, res["logits"][QID], a.fold, a.seed)) + "\n")
    info = {"model": "kev-4b", "dataset": a.dataset, "task": a.task, "fold": a.fold, "seed": a.seed,
            "extra_test": a.extra_test, "train_subsample": a.train_subsample, "score_on": a.score_on,
            "train_argv": train_argv(train_file(src, a.fold, a.seed, a.train_subsample), weights, a.seed, a.epochs,
                                     a.pass_tokens_max),
            "weights_dir": str(weights), "score_only": a.score_only,
            "training_metrics": {k: json.loads((weights / "training_metrics.json").read_text(encoding="utf-8")).get(k)
                                 for k in ("wall_seconds", "optimizer_steps", "records_seen", "truncated_records",
                                           "rejected_records", "peak_device_bytes")},
            "inference": {"base": "nf4", "merge": False, "temperature": 1.0},
            "n": {s: len(v) for s, v in splits.items()}, "train_seconds": train_seconds,
            "score_seconds": time.time() - t1, "train_peak_GiB": train_peak,
            "score_peak_GiB": torch.cuda.max_memory_allocated() / GIB, "torch": torch.__version__,
            "guard": {**guard, "long_row_kernels": kernels}}
    (out / "train_info.json").write_text(json.dumps(info, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: info[k] for k in ("n", "train_seconds", "score_seconds", "train_peak_GiB")}), flush=True)


if __name__ == "__main__":
    main()
