"""What truncation at 512 tokens does to each arm, before any training.

The Javadoc comparison pits IDoFT's comments-dropped input (`model_input(record)`, the detection-on-IDoFT runs)
against the comments-kept input
(`model_input(record, keep_comments=True)`). IDoFT's only comments are a leading Javadoc, which `layout`
puts on the first line of the kept input. Both models cut the end of the input: CodeBERT keeps the first
510 tokens (`src/models/codebert.py::encode`), and Laya keeps as many state tokens as fit after its question
head (`laya.common.build_sequence`, `state_tokens_used`). So the Javadoc survives unless it alone exceeds the
budget, and in the kept arm it pushes code tokens off the end instead.

Per model and arm, over the 3,693 tests of the frozen IDoFT folds, by class:

* tests truncated;
* Javadoc tests (kept input opens with `/**`) and how many lose Javadoc tokens to truncation;
* tests truncated only in the kept arm, and the code tokens the Javadoc displaces.

The Javadoc's token count is that of the kept input's first line tokenized alone (the comment is one line
with its whitespace collapsed; the line break after it is not counted).

    python scripts/javadoc_truncation.py      # writes results/javadoc/truncation.{json,md}
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("HF_HUB_OFFLINE", "1")

from src.data.datasets import load_idoft
from src.data.folds import load_folds
from src.data.inputs import model_input

OUT = ROOT / "results" / "javadoc"


def javadoc_line(kept):
    """The leading Javadoc line of a comments-kept input, or None."""
    return kept.split("\n", 1)[0] if kept.startswith("/**") else None


def codebert_counter():
    from transformers import AutoTokenizer
    from src.models.codebert import MAX_LEN, MODEL_ID, MODEL_REVISION
    tok = AutoTokenizer.from_pretrained(MODEL_ID, revision=MODEL_REVISION)
    n = lambda s: len(tok(s, add_special_tokens=False)["input_ids"])
    return lambda text: (n(text), MAX_LEN - 2), n


def laya_counter():
    from laya.common import build_sequence, encode_text
    from src.models import laya_rlcd as L
    tok, cfg = L.load_tokenizer_and_cfg(L.laya_model_dir(), 512, 192)
    n = lambda s: len(encode_text(tok, s, add_special_tokens=False)["input_ids"])

    def total_and_room(text):
        _, _, st = build_sequence(tok, text, L.FLAKY_QUESTION, cfg["max_len"], cfg["head_max_len"],
                                  return_truncation_stats=True)
        # room is exact when truncated; otherwise at least the state length
        return st["state_tokens"], st["state_tokens_used"] if st["truncated"] else 10 ** 9
    return total_and_room, n


def measure(records, total_and_room, n_tokens):
    rows = []
    for r in records:
        dropped, kept = model_input(r), model_input(r, keep_comments=True)
        nd, room_d = total_and_room(dropped)
        nk, room_k = total_and_room(kept)
        jd = javadoc_line(kept)
        nj = n_tokens(jd) if jd else 0
        # Both arms share one budget (same model, same question head); it is exact once the kept arm truncates.
        room = room_k
        rows.append({"y": r["label_binary"], "javadoc": jd is not None, "trunc_dropped": nd > room_d,
                     "trunc_kept": nk > room_k, "javadoc_tokens": nj,
                     "javadoc_tokens_lost": max(0, nj - room) if jd else 0,
                     # code tokens inside the budget in the dropped arm but pushed past it by the Javadoc
                     "code_displaced": max(0, min(nd, room) - max(0, room - nj)) if jd and nk > room else 0})
    return rows


def summarize(rows):
    out = {}
    for name, sel in (("all", lambda r: True), ("flaky", lambda r: r["y"] == 1), ("non-flaky", lambda r: r["y"] == 0)):
        rs = [r for r in rows if sel(r)]
        jd = [r for r in rs if r["javadoc"]]
        out[name] = {"n": len(rs), "truncated_dropped": sum(r["trunc_dropped"] for r in rs),
                     "truncated_kept": sum(r["trunc_kept"] for r in rs),
                     "javadoc_tests": len(jd),
                     "javadoc_tests_truncated_kept": sum(r["trunc_kept"] for r in jd),
                     "javadoc_tests_losing_javadoc_tokens": sum(r["javadoc_tokens_lost"] > 0 for r in jd),
                     "truncated_only_in_kept_arm": sum(r["trunc_kept"] and not r["trunc_dropped"] for r in jd),
                     "code_tokens_displaced_total": sum(r["code_displaced"] for r in jd),
                     "javadoc_tokens_median": sorted(r["javadoc_tokens"] for r in jd)[len(jd) // 2] if jd else None,
                     "javadoc_tokens_max": max((r["javadoc_tokens"] for r in jd), default=None)}
    return out


def main():
    folds = load_folds("idoft")
    records = [r for r in load_idoft() if r["test_id"] in folds["fold_of"]]
    assert len(records) == len(folds["fold_of"])
    out = {"n": len(records), "models": {}}
    for model, make in (("codebert", codebert_counter), ("laya512", laya_counter)):
        out["models"][model] = summarize(measure(records, *make()))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "truncation.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    lines = ["| Model | Class | n | Truncated, dropped arm | Truncated, kept arm | Javadoc tests | "
             "… truncated in kept arm | … losing Javadoc tokens | … truncated only in kept arm | "
             "Code tokens displaced | Javadoc tokens median / max |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for model, by in out["models"].items():
        for cls, s in by.items():
            lines.append(f"| {model} | {cls} | {s['n']} | {s['truncated_dropped']} | {s['truncated_kept']} | "
                         f"{s['javadoc_tests']} | {s['javadoc_tests_truncated_kept']} | "
                         f"{s['javadoc_tests_losing_javadoc_tokens']} | {s['truncated_only_in_kept_arm']} | "
                         f"{s['code_tokens_displaced_total']} | {s['javadoc_tokens_median']} / {s['javadoc_tokens_max']} |")
    (OUT / "truncation.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
