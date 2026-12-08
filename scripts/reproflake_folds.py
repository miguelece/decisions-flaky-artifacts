"""ReproFlake's project-disjoint four-way folds.

Over the 1,082 extracted tests (`scripts/reproflake_tests.py`), the same steps as `src/data/folds.py::build_folds`, with the category in
place of the binary label:

  1. ADR 0003 on model input, category as the label (`scripts/reproflake_checks.py`: 141 duplicates dropped, no conflicting group).
  2. Projects keyed by `project_key`, linked when they share an identical model input.
  3. Clusters to 4 test folds balancing test count and each category's count
     (`src/data/folds.py::assign_category_folds`).
  4. Per test fold, a project-disjoint validation set from the training clusters with about 20% of their tests
     and their category mix (`choose_category_validation`); a cluster holding more than half of the training
     pool's tests of a category stays in training.

  draft   Build without freezing. -> results/reproflake/folds/draft.json, and the per-fold table on stdout.
  freeze  Write data/processed/folds/reproflake.json and its SHA-256 (refuses to overwrite). Run once, after reviewing the draft.

    python scripts/reproflake_folds.py draft | freeze
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data.datasets import read_jsonl
from src.data.folds import (N_FOLDS, SEED, VAL_SHARE, assign_category_folds, choose_category_validation,
                            deduplicate, project_clusters, project_key, write_frozen)
from src.data.inputs import model_input

TESTS = ROOT / "data/processed/reproflake/tests.jsonl"
OUT = ROOT / "results/reproflake/folds"
CATEGORIES = ("ID", "OD", "NIO", "TD")
DATASET = "reproflake"


def build(records, texts, seed=SEED):
    kept, dropped, conflicting = deduplicate(records, texts, label="category")
    cluster_of = project_clusters(kept, texts)
    sizes = defaultdict(lambda: [0] * (1 + len(CATEGORIES)))
    for r in kept:
        s = sizes[cluster_of[project_key(r["project"])]]
        s[0] += 1
        s[1 + CATEGORIES.index(r["category"])] += 1
    sizes = {c: tuple(v) for c, v in sizes.items()}
    test_fold = assign_category_folds(sizes, seed)
    fold_of = {r["test_id"]: test_fold[cluster_of[project_key(r["project"])]] for r in kept}
    cat = {r["test_id"]: r["category"] for r in kept}
    project_of = {r["test_id"]: project_key(r["project"]) for r in kept}

    def counts(ids):
        return {c: sum(cat[t] == c for t in ids) for c in CATEGORIES}

    validation, splits = {}, []
    for k in range(1, N_FOLDS + 1):
        test_ids = [t for t, f in fold_of.items() if f == k]
        train_clusters = [c for c, f in test_fold.items() if f != k]
        chosen, tv, frac = choose_category_validation(sizes, train_clusters, seed + k)
        chosen = set(chosen)
        val_ids = sorted(t for t in fold_of if fold_of[t] != k and cluster_of[project_of[t]] in chosen)
        train_ids = [t for t in fold_of if fold_of[t] != k and t not in set(val_ids)]
        validation[str(k)] = val_ids
        splits.append({"fold": k, "test": len(test_ids), "val": len(val_ids), "train": len(train_ids),
                       "test_by_category": counts(test_ids), "val_by_category": counts(val_ids),
                       "train_by_category": counts(train_ids), "val_category_tv_distance": tv,
                       "val_fraction_of_training": frac,
                       "test_projects": sorted({project_of[t] for t in test_ids})})
    return {
        "dataset": DATASET, "seed": seed, "n_folds": N_FOLDS, "val_share": VAL_SHARE, "categories": list(CATEGORIES),
        "rules": ["model input = src/data/inputs.py::model_input (ADR 0001, 0004)",
                  "ADR 0003 on model input text with the category as label: same-category groups keep the smallest "
                  "test_id; conflicting groups keep every row, in one fold",
                  "projects keyed by project_key and linked when they share an identical model input",
                  "test folds balance test count and each category's count (assign_category_folds)",
                  "validation is project-disjoint from train and test, about 20% of the training clusters' tests, "
                  "category mix matched to them; no cluster with more than half of a category's training tests"],
        "counts": {"records": len(records), "dropped_duplicates": len(dropped), "kept": len(kept),
                   "kept_by_category": {c: sum(r["category"] == c for r in kept) for c in CATEGORIES},
                   "conflicting_groups": len(conflicting), "projects": len(cluster_of), "clusters": len(sizes)},
        "dropped_duplicates": dict(sorted(dropped.items())),
        "conflicting_groups": conflicting,
        "splits": splits,
        "fold_of": dict(sorted(fold_of.items())),
        "validation": validation,
    }


def _table(content):
    lines = ["| Fold | Projects | Test ID / OD / NIO / TD | Val ID / OD / NIO / TD | Train ID / OD / NIO / TD |",
             "|---|---|---|---|---|"]
    for s in content["splits"]:
        f = lambda d: " / ".join(str(d[c]) for c in CATEGORIES)
        lines.append(f"| {s['fold']} | {len(s['test_projects'])} | {f(s['test_by_category'])} | "
                     f"{f(s['val_by_category'])} | {f(s['train_by_category'])} |")
    return "\n".join(lines)


def _content():
    recs = read_jsonl(TESTS)
    return build(recs, {r["test_id"]: str(model_input(r)) for r in recs})


def draft():
    content = _content()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "draft.json").write_text(json.dumps(content, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(content["counts"]))
    print(_table(content))
    for s in content["splits"]:
        print(s["fold"], "val TV", round(s["val_category_tv_distance"], 3), "val frac",
              round(s["val_fraction_of_training"], 3), "test projects:", s["test_projects"][:8])


def freeze():
    content = _content()
    digest = write_frozen(content, DATASET)
    print(f"froze data/processed/folds/{DATASET}.json sha256 {digest}")
    print(_table(content))


if __name__ == "__main__":
    {"draft": draft, "freeze": freeze}[sys.argv[1]]()
