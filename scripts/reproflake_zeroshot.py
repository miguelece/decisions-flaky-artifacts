"""Clef, Clef-flash and Jev zero-shot on ReproFlake's four-way question. **Live calls spend
money**: run only with approval (harness rules in `src/api/systemone.py`).

One Choice question per request, `QUESTIONS["fourway"]`: the text Laya and Kev train on (2026-10-20). The
state is `model_input` of every test in the frozen folds (941).

  smoke-before  10 tests (ID 3, OD 3, NIO 2, TD 2; seeded) per model -> results/reproflake/zeroshot/smoke_before/
  main          all 941 tests per model                               -> results/reproflake/zeroshot/main/
  smoke-after   the same 10 tests again                               -> results/reproflake/zeroshot/smoke_after/
  compare       smoke before vs after: Clef and Clef-flash should be identical (largest absolute difference per
                test), Jev is nondeterministic (its spread is logged)  -> results/reproflake/zeroshot/smoke.json
  spend         USD per phase and model, from input tokens x published price

Spend stops at $10 over the three directories: each phase's harness gets the cap minus what the
other two have spent. Clef needs Workers Paid; ask before re-subscribing.

    python scripts/reproflake_zeroshot.py smoke-before | main | smoke-after | compare | spend [--models clef jev]
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.api.systemone import MODELS, Harness
from src.data.datasets import load_reproflake
from src.data.folds import load_folds
from src.pipeline import REPROFLAKE_CATEGORIES

OUT = ROOT / "results/reproflake/zeroshot"
PHASES = {"smoke-before": "smoke_before", "main": "main", "smoke-after": "smoke_after"}
SMOKE_PER_CATEGORY = {"ID": 3, "OD": 3, "NIO": 2, "TD": 2}
SEED = 20261020
CAP_USD = 10.0
QID = "fourway"


def records():
    ids = set(load_folds("reproflake")["fold_of"])
    return sorted((r for r in load_reproflake() if r["test_id"] in ids), key=lambda r: r["test_id"])


def smoke_records(recs, seed=SEED):
    """SMOKE_PER_CATEGORY tests drawn per category without replacement, in test_id order."""
    rng = np.random.default_rng(seed)
    out = []
    for c, n in SMOKE_PER_CATEGORY.items():
        pool = [r for r in recs if r["category"] == c]
        out += [pool[i] for i in sorted(rng.choice(len(pool), n, replace=False))]
    return sorted(out, key=lambda r: r["test_id"])


def _read(path):
    if not path.exists():
        return []
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def spend():
    """{phase dir: {model: USD}} from the answer files."""
    out = {}
    for d in PHASES.values():
        h = Harness(OUT / d, env=None, log=lambda *_: None)
        out[d] = h.spend()
    return out


def run_phase(phase, models):
    d = PHASES[phase]
    recs = records()
    recs = smoke_records(recs) if phase.startswith("smoke") else recs
    others = sum(v for k, s in spend().items() if k != d for v in s.values())
    h = Harness(OUT / d, spend_cap=CAP_USD - others)
    for m in models:
        h.run(m, recs, questions=(QID,), tag=f"reproflake_{d}")
    print(json.dumps(spend(), indent=1))


def compare():
    before, after = OUT / "smoke_before", OUT / "smoke_after"
    out = {}
    for m in MODELS:
        a = {r["test_id"]: r["probs"] for r in _read(before / f"{m}.jsonl")}
        b = {r["test_id"]: r["probs"] for r in _read(after / f"{m}.jsonl")}
        both = sorted(set(a) & set(b))
        if not both:
            continue
        diffs = [max(abs(a[t][c] - b[t][c]) for c in REPROFLAKE_CATEGORIES) for t in both]
        out[m] = {"tests": len(both), "max_abs_diff": max(diffs), "mean_abs_diff": float(np.mean(diffs)),
                  "identical": all(d == 0 for d in diffs),
                  "argmax_agree": sum(max(a[t], key=a[t].get) == max(b[t], key=b[t].get) for t in both)}
    (OUT / "smoke.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=[*PHASES, "compare", "spend"])
    ap.add_argument("--models", nargs="+", default=list(MODELS), choices=list(MODELS))
    a = ap.parse_args()
    if a.step in PHASES:
        run_phase(a.step, a.models)
    elif a.step == "compare":
        compare()
    else:
        print(json.dumps(spend(), indent=1))


if __name__ == "__main__":
    main()
