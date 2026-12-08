"""Build and freeze fresh project-disjoint folds for FlakeBench and IDoFT.

Writes data/processed/folds/<dataset>.json and its .sha256 (src/data/folds.py says how). A frozen file
is never overwritten: later tasks read it with `load_folds`. `--dry-run` prints the splits without
writing.

    python scripts/build_folds.py [--dry-run] [--dataset flakebench|idoft]
"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data.datasets import load_flakebench, load_idoft
from src.data.folds import build_folds, idoft_twins, split_groups, write_frozen
from src.data.inputs import model_input

PILOT_TEST = ROOT.parent / "flaky-calibration" / "data" / "processed" / "pilot" / "flakebench_test.jsonl"
LOADERS = {"flakebench": load_flakebench, "idoft": load_idoft}


def pilot_test_projects(dataset):
    if dataset != "flakebench":
        return ()
    with open(PILOT_TEST, encoding="utf-8") as f:
        return sorted({json.loads(line)["project"] for line in f if line.strip()})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--dataset", choices=sorted(LOADERS))
    args = ap.parse_args()
    for dataset in [args.dataset] if args.dataset else sorted(LOADERS):
        records = LOADERS[dataset]()
        texts = {r["test_id"]: str(model_input(r)) for r in records}
        content = build_folds(records, texts, dataset, pilot_test_projects=pilot_test_projects(dataset))

        fold_of = content["fold_of"]
        assert not split_groups(content["conflicting_groups"], fold_of), "conflicting-label group split"
        if dataset == "idoft":
            kept_twins = [(a, b) for a, b in idoft_twins(records) if a in fold_of and b in fold_of]
            assert not split_groups(kept_twins, fold_of), "IDoFT twin split across folds"
            content["counts"]["twins_kept"] = len(kept_twins)

        print(f"== {dataset}: {json.dumps(content['counts'])}")
        print("   linked clusters:", content["clusters"])
        for s in content["splits"]:
            print(f"   fold {s['fold']}: train/val/test {s['train']}/{s['val']}/{s['test']}  flaky share "
                  f"{s['train_share']:.4f}/{s['val_share']:.4f}/{s['test_share']:.4f}  val {s['val_fraction_of_training']:.3f} "
                  f"of training, within ±{content['tolerance']}: {s['val_within_tolerance']}  "
                  f"projects in test {len(s['test_projects'])}, pilot test projects {len(s['pilot_test_projects'])}")
        by_project = Counter(r["project"] for r in records if any(r["test_id"] in g for g in content["conflicting_groups"]))
        print("   conflicting-label rows by project:", dict(sorted(by_project.items())))
        if not args.dry_run:
            digest = write_frozen(content, dataset)
            print(f"   wrote data/processed/folds/{dataset}.json  sha256 {digest}")


if __name__ == "__main__":
    main()
