"""Final-report X3: the hosted six-way question with category names only, against the same question with definitions
(results/extensions/PREREG.md §3).

    python scripts/names_only.py smoke                      # the 20 smoke tests: are empty definitions accepted?
    python scripts/names_only.py run jev                    # names-only answers   -> x3/names/<model>.jsonl
    python scripts/names_only.py run clef-flash --arms definitions   # definitions again -> x3/definitions/<model>.jsonl
    python scripts/names_only.py repeat                     # definitions once more, flaky tests only (run-to-run noise)
    python scripts/names_only.py status
    python scripts/names_only.py score                      # -> results/extensions/names_only.{json,md}

Per model, answers cover the 276 flaky tests and every fold's validation tests (BCTS is fitted there).
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import extensions_api
from src.data.datasets import load_flakebench
from src.data.folds import load_folds

OUT = extensions_api.X / "x3"
MODELS = ("jev", "clef-flash")
QUESTION = "category_names"


def needed():
    """Test ids the two arms need: the flaky tests and every validation test, sorted."""
    folds = load_folds("flakebench")
    by_id = {r["test_id"]: r for r in load_flakebench()}
    val = set().union(*(folds["validation"][str(k)] for k in range(1, 5)))
    flaky = {t for t in folds["fold_of"] if int(by_id[t]["label_binary"]) == 1}
    return by_id, sorted(val | flaky)


def smoke():
    import hosted_smoke as S
    by_id = {r["test_id"]: r for r in load_flakebench()}
    h = extensions_api.harness(OUT / "smoke_names")
    for m in MODELS:
        print(m, h.run(m, [by_id[t] for t in S.smoke_ids()], questions=(QUESTION,), tag="x3:smoke"))
    f = OUT / "smoke_names" / "failures.jsonl"
    print("failures:", sum(1 for l in f.open(encoding="utf-8")) if f.exists() else 0)


def run(models, arms):
    """`arms`: "names" (the names-only question) and/or "definitions" (the original question, asked again)."""
    by_id, ids = needed()
    recs = [by_id[t] for t in ids]
    ask = {"names": QUESTION, "definitions": "category"}
    for m in models:
        for arm in arms:
            print(m, arm, extensions_api.harness(OUT / arm).run(m, recs, questions=(ask[arm],), tag=f"x3:{arm}"), flush=True)


def repeat(models=MODELS):
    """The with-definitions question once more on the flaky tests: how far an answer moves between runs (descriptive)."""
    by_id = {r["test_id"]: r for r in load_flakebench()}
    recs = [by_id[t] for t in sorted(load_folds("flakebench")["fold_of"]) if int(by_id[t]["label_binary"]) == 1]
    for m in models:
        print(m, "repeat", extensions_api.harness(OUT / "repeat").run(m, recs, questions=("category",), tag="x3:repeat"), flush=True)


def status():
    _, ids = needed()
    for d in ("names", "definitions"):
        for m in MODELS:
            p = OUT / d / f"{m}.jsonl"
            n = sum(1 for l in p.open(encoding="utf-8") if l.strip()) if p.exists() else 0
            print(f"{d} {m}: {n}/{len(ids)}")
    print(f"spent ${extensions_api.spent():.4f}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("smoke", "run", "repeat", "status", "score"))
    ap.add_argument("models", nargs="*")
    ap.add_argument("--arms", nargs="+", default=["names"], choices=("names", "definitions"))
    a = ap.parse_args()
    if a.cmd == "smoke":
        smoke()
    elif a.cmd == "run":
        run(a.models or MODELS, a.arms)
    elif a.cmd == "repeat":
        repeat(a.models or MODELS)
    elif a.cmd == "status":
        status()
    else:
        import names_only_score
        names_only_score.main()
