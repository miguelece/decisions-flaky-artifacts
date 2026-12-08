"""Kev records for scoring each dataset's category models on the other dataset.

A record of `<source set>_on_<target>/fold<k>_test.jsonl` is a target test from `<target set>/fold<k>_test.jsonl`
(`kev_data.py`, then `kev_lengths.py --truncate`, so its state is the one Kev already scores in-dataset) with
the source model's own question: FlakeBench's six-way question on ReproFlake's tests, ReproFlake's four-way question
on FlakeBench's. Tests whose category the mapping leaves out (`src/eval/transfer.py`: NIO, time, non-flaky) are not
written. Source fold k scores the target's fold-k test tests, so each target test gets one prediction per seed, as
in-dataset. `_meta.category` keeps the target category, which the category transfer scoring reads.

    python scripts/category_transfer_kev_inputs.py      # -> data/processed/kev/{flakebench_sixway_on_reproflake,
                                        #    reproflake_fourway_on_flakebench}/fold<k>_test.jsonl
"""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from src.eval.transfer import source_question_label
from kev_data import question

DATA = ROOT / "data" / "processed" / "kev"
# target dataset: (source set, source task, target set)
DIRECTIONS = {"reproflake": ("flakebench_sixway", "sixway", "reproflake_fourway"),
              "flakebench": ("reproflake_fourway", "fourway", "flakebench_sixway")}


def read(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").split("\n") if line.strip()]


def transfer_record(record, target, task):
    """The target record with the source task's question, or None when its category is left out."""
    category = record["questions"]["flaky"]["label"]
    label = source_question_label(category, target)
    if label is None:
        return None
    q = {**question({"category": label}, task), "label": label}
    return {"state": record["state"], "questions": {"flaky": q}, "_meta": {**record["_meta"], "category": category}}


def main(data=DATA):
    counts = {}
    for target, (src_set, task, tgt_set) in DIRECTIONS.items():
        out = Path(data) / f"{src_set}_on_{target}"
        out.mkdir(parents=True, exist_ok=True)
        for k in (1, 2, 3, 4):
            recs = [t for r in read(Path(data) / tgt_set / f"fold{k}_test.jsonl")
                    if (t := transfer_record(r, target, task))]
            (out / f"fold{k}_test.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs),
                                                     encoding="utf-8", newline="\n")
            counts[f"{out.name}/fold{k}"] = dict(Counter(r["_meta"]["category"] for r in recs), n=len(recs))
    print(json.dumps(counts, indent=1))
    return counts


if __name__ == "__main__":
    main()
