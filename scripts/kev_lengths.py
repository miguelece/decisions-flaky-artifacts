"""Kev state lengths, and truncation of over-length states. Runs in the `kev` venv.

Kev's limit counts the state's tokens plus its <state> token (`kev/model.py::encode`), and `kev.train` drops a record
over --max_state rather than truncating it. This counts every test's state once (from fold 1's three splits, which
hold every test) with Kev's own `user_tokens` and the pinned Qwen tokenizer, and, with --truncate, cuts each
over-length state to its first (max_state - 1) tokens in every file of `data/processed/kev/` (training and scoring
see the same text). The cut is decoded back to text and re-counted.

    cd ~/src/kev && source ~/.venvs/kev/bin/activate
    python <repo>/scripts/kev_lengths.py [--truncate]    # -> results/kev/kev_lengths.json
    python <repo>/scripts/kev_lengths.py --set reproflake_fourway [--truncate]   # ReproFlake -> results/reproflake/kev/
"""
import argparse
import json
from pathlib import Path

import numpy as np

from kev.model import load_tokenizer, user_tokens

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed" / "kev"
OUT = ROOT / "results" / "kev"
TOKENIZER = "Qwen/Qwen3.5-4B-Base"                        # kev.checkpoint loads the base's tokenizer
REVISION = "1001bb4d826a52d1f399e183466143f4da7b741b"      # the base revision v7-base pins
MAX_STATE = 7552


def read(path):
    # split on "\n" only, as kev.data.load_records does: str.splitlines() would also split on U+2028 etc. inside states
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").split("\n") if line.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--truncate", action="store_true")
    ap.add_argument("--set", help="one record set only, e.g. reproflake_fourway: counts and truncates "
                                  "that directory alone and writes results/reproflake/kev/kev_lengths.json")
    a = ap.parse_args()
    tok = load_tokenizer(TOKENIZER, revision=REVISION)
    out = {"max_state": MAX_STATE, "datasets": {}}
    cut = {}
    dirs = ([DATA / a.set] if a.set else
            sorted(p for p in DATA.iterdir() if p.is_dir() and p.name.endswith("_binary")))
    for d in dirs:
        recs = [r for s in ("train", "val", "test") for r in read(d / f"fold1_{s}.jsonl")]
        n = np.array([len(user_tokens(tok, r["state"])) + 1 for r in recs])
        over = [(r["_meta"]["id"], int(k)) for r, k in zip(recs, n) if k > MAX_STATE]
        out["datasets"][d.name.removesuffix("_binary")] = {
            "n": len(recs), "p50": float(np.percentile(n, 50)), "p90": float(np.percentile(n, 90)),
            "p99": float(np.percentile(n, 99)), "max": int(n.max()), "over_max_state": over,
            "over_1700": int((n > 1700).sum())}
        for r in recs:
            if r["_meta"]["id"] in dict(over):
                ids = user_tokens(tok, r["state"])[: MAX_STATE - 1]
                text = tok.decode(ids)
                while len(user_tokens(tok, text)) + 1 > MAX_STATE:           # re-tokenizing may merge differently
                    ids = ids[:-16]
                    text = tok.decode(ids)
                cut[r["_meta"]["id"]] = text
    out["truncated"] = {t: len(user_tokens(tok, s)) + 1 for t, s in cut.items()}
    if a.truncate and cut:
        changed = 0
        for f in sorted((DATA / a.set).glob("*.jsonl") if a.set else DATA.glob("*/*.jsonl")):
            recs = read(f)
            hit = [r for r in recs if r["_meta"]["id"] in cut]
            for r in hit:
                r["state"] = cut[r["_meta"]["id"]]
            if hit:
                f.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs), encoding="utf-8")
                changed += 1
        out["files_rewritten"] = changed
    out_dir = ROOT / "results" / "reproflake" / "kev" if a.set else OUT
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "kev_lengths.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
