"""Kev's records with context, cut to Kev's limit, and their token lengths.
Runs in the `kev` venv, because the limit is Kev's own count (`kev.model.user_tokens` with the pinned Qwen
tokenizer, plus the <state> token), as in `scripts/kev_lengths.py`.

For each record of the test-only set `data/processed/kev/<set>/` (`kev_data.py`, then `kev_lengths.py
--truncate`), the context set `<set>_context/` holds the same record (questions, label, id) with its state replaced
by the test's model input with context (`scripts/context.py inputs`). Over the limit, the text is cut from the
end (its first max_state - 1 tokens, decoded, re-counted), so the test method, which comes first, is never cut. A
test whose own state is over the limit keeps its test-only state (the test-only runs' truncation) and gets no context.

    cd ~/src/kev && source ~/.venvs/kev/bin/activate
    python <repo>/scripts/context_kev_inputs.py reproflake     # -> data/processed/kev/reproflake_fourway_context/,
                                                          #    results/context/lengths_reproflake.json
"""
import argparse
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed" / "kev"
OUT = ROOT / "results" / "context"
TOKENIZER = "Qwen/Qwen3.5-4B-Base"                        # as scripts/kev_lengths.py
REVISION = "1001bb4d826a52d1f399e183466143f4da7b741b"
MAX_STATE = 7552
SETS = {"reproflake": "reproflake_fourway", "idoft": "idoft_binary"}
INPUTS = {"reproflake": ROOT / "data/processed/reproflake/context_inputs.jsonl",
          "idoft": ROOT / "data/processed/idoft/context_inputs.jsonl"}


def read(path):
    # split on "\n" only, as kev.data.load_records does
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").split("\n") if line.strip()]


def fit(encode, decode, test_text, context_text, test_state, max_state=MAX_STATE):
    """(state, lengths) for one test. `encode(text)` gives Kev's state token ids, `decode(ids)` the text back; a
    state's length is len(encode(state)) + 1 (its <state> token). lengths: test, full (with all context), final,
    cut (context cut at the limit), dropped (no context: the test alone is over the limit)."""
    n = lambda s: len(encode(s)) + 1
    n_test, n_full = n(test_text), n(context_text)
    if n_test > max_state:
        return test_state, {"test": n_test, "full": n_full, "final": n(test_state), "cut": False,
                            "dropped": context_text != test_text}
    if n_full <= max_state:
        return context_text, {"test": n_test, "full": n_full, "final": n_full, "cut": False, "dropped": False}
    ids = encode(context_text)[: max_state - 1]
    text = decode(ids)
    while n(text) > max_state:                                # re-tokenizing may merge differently
        ids = ids[:-16]
        text = decode(ids)
    if not text.startswith(test_text):                        # never cut into the test method
        text = test_text
    return text, {"test": n_test, "full": n_full, "final": n(text), "cut": True, "dropped": False}


def summarize(lengths, categories):
    """Per category (and "all"): token lengths of the test-only and context inputs, and the shares cut."""
    out = {}
    for cat in [*sorted(set(categories.values())), "all"]:
        ls = [l for t, l in lengths.items() if cat == "all" or categories[t] == cat]
        q = lambda k: {"median": float(np.median([l[k] for l in ls])), "p90": float(np.percentile([l[k] for l in ls], 90)),
                       "max": int(max(l[k] for l in ls))}
        out[cat] = {"tests": len(ls), "test_tokens": q("test"), "context_tokens_uncut": q("full"),
                    "final_tokens": q("final"), "cut": sum(l["cut"] for l in ls),
                    "cut_share": sum(l["cut"] for l in ls) / len(ls), "dropped": sum(l["dropped"] for l in ls),
                    "with_context": sum(l["full"] > l["test"] for l in ls)}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dataset", choices=sorted(SETS))
    a = ap.parse_args()
    from kev.model import load_tokenizer, user_tokens            # the kev venv only
    tok = load_tokenizer(TOKENIZER, revision=REVISION)
    encode, decode = (lambda s: user_tokens(tok, s)), tok.decode
    src, dst = DATA / SETS[a.dataset], DATA / f"{SETS[a.dataset]}_context"
    inputs = {r["test_id"]: r for r in read(INPUTS[a.dataset])}
    test_state = {}
    for f in sorted(src.glob("fold*_*.jsonl")):
        for r in read(f):
            test_state.setdefault(r["_meta"]["id"], r["state"])
    state, lengths = {}, {}
    for t, r in inputs.items():
        if t in test_state:
            state[t], lengths[t] = fit(encode, decode, r["test_text"], r["context_text"], test_state[t])
    dst.mkdir(parents=True, exist_ok=True)
    for f in sorted(src.glob("fold*_*.jsonl")):
        recs = read(f)
        (dst / f.name).write_text("".join(json.dumps({**r, "state": state[r["_meta"]["id"]]}, ensure_ascii=False) + "\n"
                                          for r in recs), encoding="utf-8")
    stats = summarize(lengths, {t: inputs[t]["category"] for t in lengths})
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"lengths_{a.dataset}.json").write_text(json.dumps({"max_state": MAX_STATE, "stats": stats,
                                                               "cut": sorted(t for t, l in lengths.items() if l["cut"]),
                                                               "dropped": sorted(t for t, l in lengths.items()
                                                                                 if l["dropped"])}, indent=1) + "\n",
                                                   encoding="utf-8")
    print(json.dumps(stats, indent=1))


if __name__ == "__main__":
    main()
