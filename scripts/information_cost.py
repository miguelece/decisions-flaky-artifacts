"""Information and cost per arm.

One row per model x dataset x task (the context experiment's arms separately), read from what the runs saved:
  training examples   the frozen folds' training split per fold (`src/pipeline.py::fold_splits`); Kev-4B's own
                      count (`training_metrics.records_seen` / epochs) is checked against it; hosted models: 0;
  definitions         whether the input carries the one-line category definitions (file:line of the constants and
                      of the code that puts them in each model's input);
  input budget        the model's own token limit (CodeBERT and Laya 512 tokens, Kev-4B its --max_state);
                      hosted models take the whole input, and their mean input tokens per request are given;
  truncated           the share of scored test inputs cut at the budget (`truncated` in the saved predictions), all
                      tests, flaky tests, and per category for the multi-class tasks;
  training GPU-hours  `train_info.json` (CodeBERT and Laya: wall_seconds, scoring included; Kev-4B:
                      training_metrics.wall_seconds), summed over folds and seeds;
  inference           hosted: USD per 1,000 tests from the request logs (`cost_usd`); Kev-4B: GPU-seconds per
                      1,000 scored tests (`score_seconds`); CodeBERT and Laya score inside their training run.
    python scripts/information_cost.py      # -> results/information_cost/information_cost.{json,md}
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.pipeline import LOADERS, fold_splits

OUT = ROOT / "results" / "information_cost"
RUNS = ROOT / "results" / "runs"
FOLDS, SEEDS = (1, 2, 3, 4), (42, 43, 44)
BUDGET = {"CodeBERT CE": 512, "FlakyLens focal": 512, "RLCD Laya-512": 512, "CE-only Laya-512": 512}
# (model, dataset, task, arm, run, training dataset)
LOCAL = [
    ("CodeBERT CE", "FlakeBench", "detection", "test only", "codebert_ce", "flakebench"),
    ("RLCD Laya-512", "FlakeBench", "detection", "test only", "laya512_rlcd_advnone", "flakebench"),
    ("CE-only Laya-512", "FlakeBench", "detection", "test only", "laya512_ce", "flakebench"),
    ("Kev-4B", "FlakeBench", "detection", "test only", "kev4b", "flakebench"),
    ("CodeBERT CE", "FlakeBench", "six-way", "test only", "codebert_ce_sixway", "flakebench"),
    ("RLCD Laya-512", "FlakeBench", "six-way", "test only", "laya512_rlcd_advnone_sixway", "flakebench"),
    ("CE-only Laya-512", "FlakeBench", "six-way", "test only", "laya512_ce_sixway", "flakebench"),
    ("Kev-4B", "FlakeBench", "six-way", "test only", "kev4b_sixway", "flakebench"),
    ("CodeBERT CE", "IDoFT", "detection", "test only", "codebert_ce_idoft_xfb", "idoft"),
    ("FlakyLens focal", "IDoFT", "detection", "test only", "codebert_focal_idoft_xfb", "idoft"),
    ("RLCD Laya-512", "IDoFT", "detection", "test only", "laya512_rlcd_advnone_idoft_xfb", "idoft"),
    ("CE-only Laya-512", "IDoFT", "detection", "test only", "laya512_ce_idoft_xfb", "idoft"),
    ("Kev-4B", "IDoFT", "detection", "test only", "kev4b_idoft_xfb", "idoft"),
    ("Kev-4B", "IDoFT", "detection", "context", "kev4b_idoft_context", "idoft"),
    ("CodeBERT CE", "ReproFlake", "four-way", "test only", "codebert_ce_reproflake", "reproflake"),
    ("FlakyLens focal", "ReproFlake", "four-way", "test only", "codebert_focal_reproflake", "reproflake"),
    ("RLCD Laya-512", "ReproFlake", "four-way", "test only", "laya512_rlcd_advnone_reproflake", "reproflake"),
    ("CE-only Laya-512", "ReproFlake", "four-way", "test only", "laya512_ce_reproflake", "reproflake"),
    ("Kev-4B", "ReproFlake", "four-way", "test only", "kev4b_reproflake", "reproflake"),
    ("Kev-4B", "ReproFlake", "four-way", "context", "kev4b_reproflake_context", "reproflake"),
    # FL on FlakeBench, released 2026-11-24; appended so the earlier rows keep their places
    ("FlakyLens focal", "FlakeBench", "detection", "test only", "codebert_focal_flakebench", "flakebench"),
    ("FlakyLens focal", "FlakeBench", "six-way", "test only", "codebert_focal_flakebench_sixway", "flakebench"),
]
# (model, dataset, task, arm, request log, question, test-id prefix)
HOSTED = []
for m, name in (("clef", "Clef"), ("clef-flash", "Clef-flash"), ("jev", "Jev")):
    HOSTED += [(name, "FlakeBench", "detection (six-way answer)", "test only", f"results/hosted_zeroshot/{m}/{m}.jsonl", "category", "fb-"),
               (name, "FlakeBench", "six-way", "test only", f"results/hosted_zeroshot/{m}/{m}.jsonl", "category", "fb-"),
               (name, "IDoFT", "detection", "test only", f"results/hosted_zeroshot/{m}/{m}.jsonl", "flaky", "idoft-"),
               (name, "ReproFlake", "four-way", "test only", f"results/reproflake/zeroshot/main/{m}.jsonl", None, "reproflake-")]
HOSTED += [("Jev", "IDoFT", "detection", "context", "results/context/jev/idoft_nosentence/jev.jsonl", None, "idoft-"),
           ("Jev", "IDoFT", "detection", "context + sentence", "results/context/jev/idoft/jev.jsonl", None, "idoft-"),
           ("Jev", "ReproFlake", "four-way", "context", "results/context/jev/reproflake_nosentence/jev.jsonl", None, "reproflake-"),
           ("Jev", "ReproFlake", "four-way", "context + sentence", "results/context/jev/reproflake/jev.jsonl", None, "reproflake-")]


def line_of(rel, needle):
    for i, line in enumerate((ROOT / rel).read_text(encoding="utf-8").splitlines(), 1):
        if needle in line:
            return f"{rel}:{i}"
    return None


def definitions(model, task):
    """(yes/no, citation): binary detection questions carry no category text; the multi-class questions of Laya,
    Kev-4B and the hosted models carry the one-line definitions; CodeBERT and FlakyLens see code only."""
    multi = task in ("six-way", "four-way") or task.startswith("detection (six-way")
    const = line_of("src/pipeline.py", "REPROFLAKE_DEFINITIONS = {" if task == "four-way" else "CATEGORY_DEFINITIONS = {")
    if model in ("CodeBERT CE", "FlakyLens focal"):
        return "no", "code only (src/models/codebert.py)"
    if not multi:
        return "no", "binary question"
    where = {"RLCD Laya-512": line_of("src/pipeline.py", "def choice_question"),
             "CE-only Laya-512": line_of("src/pipeline.py", "def choice_question"),
             "Kev-4B": line_of("scripts/kev_data.py", "REPROFLAKE_DEFINITIONS[c]" if task == "four-way" else '"criteria": dict(CATEGORY_DEFINITIONS)')}
    where = where.get(model) or line_of("src/api/systemone.py", "REPROFLAKE_DEFINITIONS[c]" if task == "four-way" else "CATEGORY_DEFINITIONS[c]")
    return "yes", f"{const}; used at {where}"


def _jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def local_row(model, ds, task, arm, run, train_ds, labels):
    trunc, gpu_s, score_s, n_scored, kev_train, budget = [], 0.0, 0.0, 0, [], BUDGET.get(model)
    seeds = [s for s in SEEDS if (RUNS / run / f"fold1_seed{s}" / "train_info.json").exists()]
    for s in seeds:
        for k in FOLDS:
            d = RUNS / run / f"fold{k}_seed{s}"
            info = json.loads((d / "train_info.json").read_text(encoding="utf-8"))
            if "training_metrics" in info:                                  # Kev-4B: trained in its own process
                tm = info["training_metrics"]
                gpu_s += tm.get("wall_seconds") or 0.0
                argv = info.get("train_argv") or []
                ep = int(argv[argv.index("--epochs") + 1]) if "--epochs" in argv else None
                if ep:
                    kev_train.append(tm["records_seen"] / ep)
                if "--max_state" in argv:
                    budget = int(argv[argv.index("--max_state") + 1])
                score_s += info.get("score_seconds") or 0.0
                n_scored += sum((info.get("n") or {}).values())
            else:
                gpu_s += info.get("wall_seconds") or 0.0
            for r in _jsonl(d / "predictions_test.jsonl"):
                trunc.append((r["test_id"], bool(r.get("truncated"))))
    tr = defaultdict(list)
    for t, x in trunc:
        lab = labels[t]
        tr["all"].append(x)
        if lab["flaky"]:
            tr["flaky"].append(x)
        if task in ("six-way", "four-way"):
            tr[lab["category"]].append(x)
    train_n = [len(fold_splits(k, train_ds)["train"]) for k in FOLDS]
    yes, cite = definitions(model, task)
    return {"model": model, "dataset": ds, "task": task, "arm": arm, "source": f"results/runs/{run}",
            "seeds": len(seeds), "train_per_fold": train_n,
            "kev_records_per_epoch": sorted(set(int(x) for x in kev_train)) or None,
            "definitions": yes, "definitions_source": cite, "budget_tokens": budget,
            "truncated": {k: float(np.mean(v)) for k, v in tr.items()},
            "train_gpu_hours": gpu_s / 3600, "train_gpu_hours_per_run": gpu_s / 3600 / max(1, len(seeds) * len(FOLDS)),
            "inference": (f"{1000 * score_s / n_scored:.0f} GPU-s per 1,000 tests" if n_scored else "inside training run")}


def hosted_row(model, ds, task, arm, path, question, prefix):
    recs = [r for r in _jsonl(ROOT / path) if r["test_id"].startswith(prefix) and (question is None or r.get("question") == question)]
    cost = sum(r.get("cost_usd") or 0.0 for r in recs)
    tok = [r["input_tokens"] for r in recs if r.get("input_tokens") is not None]
    yes, cite = definitions(model, task)
    return {"model": model, "dataset": ds, "task": task, "arm": arm, "source": path, "seeds": 1,
            "train_per_fold": [0, 0, 0, 0], "definitions": yes, "definitions_source": cite, "budget_tokens": None,
            "mean_input_tokens": float(np.mean(tok)) if tok else None, "truncated": {"all": 0.0},
            "train_gpu_hours": 0.0, "requests": len(recs), "spend_usd": cost,
            "inference": f"${1000 * cost / len(recs):.3f} per 1,000 tests" if recs else "—"}


def main(out=OUT):
    labels = {}
    for ds in LOADERS:
        for r in LOADERS[ds]():
            labels[r["test_id"]] = {"flaky": str(r["label_binary"]) == "1", "category": r.get("category")}
    rows = [local_row(*x, labels) for x in LOCAL] + [hosted_row(*x) for x in HOSTED]
    out.mkdir(parents=True, exist_ok=True)
    (out / "information_cost.json").write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8")
    (out / "information_cost.md").write_text(render(rows), encoding="utf-8")
    return rows


def render(rows):
    L = ["# Information and cost per arm", "",
         "`python scripts/information_cost.py`. Sources per column in the script's docstring; each row's run "
         "folder or request log is in the JSON. Training examples are per fold (folds 1–4). Truncated: share of "
         "scored test inputs cut at the budget, over all seeds and folds. GPU-hours: training, summed over folds and "
         "seeds (CodeBERT and Laya include their own scoring). Hosted models take the whole input; their mean input "
         "tokens per request are shown instead of a budget.", "",
         "| Model | Dataset | Task | Arm | Training examples per fold | Definitions in input | Budget (tokens) | "
         "Truncated: all / flaky | Training GPU-h (per run) | Inference |", "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        t = r["truncated"]
        trunc = f"{100 * t['all']:.1f}%" + (f" / {100 * t['flaky']:.1f}%" if "flaky" in t else "")
        budget = (f"{r['budget_tokens']:,}" if r.get("budget_tokens") else
                  f"whole input (mean {r['mean_input_tokens']:.0f} tokens)" if r.get("mean_input_tokens") else "—")
        gpu = "0" if r["train_gpu_hours"] == 0 else f"{r['train_gpu_hours']:.1f} ({r['train_gpu_hours_per_run']:.2f})"
        L.append(f"| {r['model']} | {r['dataset']} | {r['task']} | {r['arm']} | {', '.join(f'{n:,}' for n in r['train_per_fold'])} | "
                 f"{r['definitions']} | {budget} | {trunc} | {gpu} | {r['inference']} |")
    L += ["", "## Truncation per category (multi-class tasks, local models)", "", "| Model | Dataset | Arm | Per category |", "|---|---|---|---|"]
    for r in rows:
        cats = {k: v for k, v in r["truncated"].items() if k not in ("all", "flaky")}
        if cats:
            L.append(f"| {r['model']} | {r['dataset']} | {r['arm']} | " + ", ".join(f"{k} {100 * v:.1f}%" for k, v in cats.items()) + " |")
    L += ["", "## Definitions: sources", ""]
    L += sorted({f"- {r['model']}, {r['task']}: {r['definitions']} ({r['definitions_source']})" for r in rows})
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    for r in main():
        print(r["model"], r["dataset"], r["task"], r["arm"], f"{100 * r['truncated']['all']:.1f}%", r["inference"])
