"""Kev-4B training and scoring records, one JSONL file per dataset, question, fold and split.

Kev reads labelled requests (`kev.data.load_records`): {"state", "questions": {qid: {type, instructions, [criteria],
label}}}. The state is `model_input` text, the same text Laya and CodeBERT see; the questions are Laya's (detection:
Noul "Is this test flaky?"; six-way: Choice over CATEGORIES with CATEGORY_DEFINITIONS), so Kev-4B differs from Laya and
CodeBERT only by the model. `_meta.id` carries the test_id so predictions map back to tests. Splits come from the frozen folds.

Kev drops (does not truncate) a record whose state exceeds --max_state. Token counts need the Qwen tokenizer, which
lives in the `kev` venv, so `scripts/kev_lengths.py` (run there) counts them and truncates any over-length state in
these files.

    python scripts/kev_data.py             # -> data/processed/kev/<dataset>_<task>/fold<k>_{train,val,test}.jsonl
    python scripts/kev_data.py --set reproflake fourway     # ReproFlake: that set only
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data.inputs import model_input
from src.models.laya_rlcd import FLAKY_QUESTION
from src.pipeline import (CATEGORIES, CATEGORY_DEFINITIONS, CATEGORY_QUESTION, FOURWAY_QUESTION,
                          REPROFLAKE_CATEGORIES, REPROFLAKE_DEFINITIONS, fold_splits)

OUT = ROOT / "data" / "processed" / "kev"
QID = "flaky"
# {(dataset, task)} built for Kev-4B: the six-way question is not asked on IDoFT (no categories)
SETS = (("flakebench", "binary"), ("flakebench", "sixway"), ("idoft", "binary"))


def question(r, task):
    if task == "binary":
        return {"type": "noul", "instructions": FLAKY_QUESTION["ins"], "label": bool(r["label_binary"])}
    if task == "fourway":                      # ReproFlake: the question Laya gets (src/pipeline.py::choice_question)
        return {"type": "choice", "instructions": FOURWAY_QUESTION,
                "criteria": {c: REPROFLAKE_DEFINITIONS[c] for c in REPROFLAKE_CATEGORIES}, "label": r["category"]}
    assert list(CATEGORY_DEFINITIONS) == CATEGORIES
    return {"type": "choice", "instructions": CATEGORY_QUESTION, "criteria": dict(CATEGORY_DEFINITIONS),
            "label": r["category"]}


def kev_record(r, task):
    return {"state": str(model_input(r)), "questions": {QID: question(r, task)}, "_meta": {"id": r["test_id"]}}


def main(out=OUT, sets=SETS):
    counts = {}
    for dataset, task in sets:
        d = Path(out) / f"{dataset}_{task}"
        d.mkdir(parents=True, exist_ok=True)
        for k in (1, 2, 3, 4):
            for split, rows in fold_splits(k, dataset).items():
                with (d / f"fold{k}_{split}.jsonl").open("w", encoding="utf-8", newline="\n") as f:
                    for r in rows:
                        f.write(json.dumps(kev_record(r, task), ensure_ascii=False) + "\n")
                counts[f"{dataset}_{task}/fold{k}_{split}"] = len(rows)
    print(json.dumps(counts, indent=1))
    return counts


def balanced(out=OUT, dataset="flakebench", task="binary", seeds=(42, 43, 44)):
    """`<dataset>_<task>_balanced/fold<k>_seed<s>_train.jsonl`, the records of each training fold's
    balanced subsample (`src/data/resample.py::balanced_subsample`, the draw CodeBERT's `train_subsample` uses), copied
    from the full training files so `kev_lengths.py --truncate`'s edits carry over. Validation and test files are
    not copied: a balanced run scores the full ones."""
    from src.data.resample import balanced_subsample
    src, dst = Path(out) / f"{dataset}_{task}", Path(out) / f"{dataset}_{task}_balanced"
    dst.mkdir(parents=True, exist_ok=True)
    counts = {}
    for k in (1, 2, 3, 4):
        lines = [x for x in (src / f"fold{k}_train.jsonl").read_text(encoding="utf-8").split("\n") if x.strip()]
        by_id = {json.loads(x)["_meta"]["id"]: x for x in lines}
        for seed in seeds:
            keep = [r["test_id"] for r in balanced_subsample(fold_splits(k, dataset)["train"], k, seed)]
            (dst / f"fold{k}_seed{seed}_train.jsonl").write_text("".join(by_id[t] + "\n" for t in keep),
                                                                  encoding="utf-8", newline="\n")
            counts[f"fold{k}_seed{seed}"] = len(keep)
    print(json.dumps(counts, indent=1))
    return counts


if __name__ == "__main__":
    if sys.argv[1:] == ["--balanced"]:
        balanced()
    elif sys.argv[1:2] == ["--set"]:           # one set only, e.g. --set reproflake fourway (ReproFlake); the full
        main(sets=((sys.argv[2], sys.argv[3]),))   # rebuild would undo kev_lengths.py --truncate's edits
    else:
        main()
