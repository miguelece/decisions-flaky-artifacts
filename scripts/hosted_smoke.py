"""The System One API smoke test, run before and after every full pass.

A fixed 20-test set (10 flaky, 10 non-flaky) drawn once from FlakeBench fold 1's validation ids (development
data for fold 1; the models are zero-shot, so no training data is involved; seed 20261015) and frozen in
results/hosted_smoke/smoke_ids.json. Both questions, one request each, for every model given. `diff` compares two smoke
runs per (model, question, test) and flags any probability that moved by more than 0.01 (Jev rounds to 0.01).

    python scripts/hosted_smoke.py run before [clef clef-flash jev]     # -> results/hosted_smoke/smoke_before/
    python scripts/hosted_smoke.py diff before after                    # -> results/hosted_smoke/smoke_diff_<a>_<b>.md
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.api.systemone import MODELS, Harness
from src.data.datasets import load_flakebench
from src.data.folds import load_folds

OUT = ROOT / "results" / "hosted_smoke"
IDS = OUT / "smoke_ids.json"
SEED = 20261015
SMOKE_SPEND_CAP = 1.00          # a smoke run costs well under a cent (pilot: ~$0.0005 for 9 calls)
TOLERANCE = 0.01


def smoke_ids():
    if IDS.exists():
        return json.loads(IDS.read_text(encoding="utf-8"))["test_ids"]
    folds = load_folds("flakebench")
    by_id = {r["test_id"]: r for r in load_flakebench()}
    val = sorted(folds["validation"]["1"])
    rng = np.random.default_rng(SEED)
    pick = [t for c in (1, 0) for t in rng.choice([t for t in val if by_id[t]["label_binary"] == c], 10, replace=False)]
    OUT.mkdir(parents=True, exist_ok=True)
    IDS.write_text(json.dumps({"source": "FlakeBench fold 1 validation ids", "seed": SEED,
                               "test_ids": sorted(map(str, pick))}, indent=1) + "\n", encoding="utf-8")
    return json.loads(IDS.read_text(encoding="utf-8"))["test_ids"]


def run(label, models):
    by_id = {r["test_id"]: r for r in load_flakebench()}
    records = [by_id[t] for t in smoke_ids()]
    h = Harness(OUT / f"smoke_{label}", spend_cap=SMOKE_SPEND_CAP, env=ROOT / ".env")
    for m in models:
        h.run(m, records, tag=f"smoke:{label}")


def _load(label):
    out = {}
    for p in sorted((OUT / f"smoke_{label}").glob("*.jsonl")):
        if p.name == "failures.jsonl":
            continue
        for r in map(json.loads, filter(str.strip, p.read_text(encoding="utf-8").splitlines())):
            out[r["model"], r["question"], r["test_id"]] = r
    return out


def diff(a, b):
    ra, rb = _load(a), _load(b)
    lines = [f"Smoke diff {a} -> {b}: largest absolute change in any returned probability, per model and question "
             f"(flag above {TOLERANCE}).", "", "| Model | Question | Tests in both | Max change | Tests above tolerance | "
             f"Model version {a} / {b} |", "|---|---|---|---|---|---|"]
    keys = sorted({k[:2] for k in ra} | {k[:2] for k in rb})
    for m, q in keys:
        common = sorted(t for (mm, qq, t) in ra if (mm, qq) == (m, q) and (m, q, t) in rb)
        ch = {t: max(abs(ra[m, q, t]["probs"][o] - rb[m, q, t]["probs"][o]) for o in ra[m, q, t]["probs"]) for t in common}
        va = sorted({str(ra[m, q, t]["model_version"]) for t in common})
        vb = sorted({str(rb[m, q, t]["model_version"]) for t in common})
        lines.append(f"| {m} | {q} | {len(common)} | {max(ch.values(), default=float('nan')):.4f} | "
                     f"{sum(v > TOLERANCE for v in ch.values())} | {', '.join(va)} / {', '.join(vb)} |")
    path = OUT / f"smoke_diff_{a}_{b}.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "run":
        run(sys.argv[2], sys.argv[3:] or list(MODELS))
    elif cmd == "diff":
        diff(sys.argv[2], sys.argv[3])
    elif cmd == "ids":
        print(smoke_ids())
