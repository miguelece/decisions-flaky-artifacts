"""The zero-shot full pass of Clef, Clef-flash and Jev, through the System One harness (`src/api/systemone.py`).

Every test of canonical FlakeBench (8,210, the frozen fold file's ids) and canonical IDoFT (3,693): the binary
question on both, the six-way question on FlakeBench only. One request per (test, question)
through `src/api/systemone.py::Harness`, so the state is `model_input(record)`, the run resumes, and failures
land in `<model>/failures.jsonl`. Test ids are disjoint across datasets (`fb-`, `idoft-`), so one directory per
model holds both: results/hosted_zeroshot/<model>/<model>.jsonl. One directory per model also keeps each process the only
writer of the files its harness reads, so the three models can run in parallel.

Spend: the $25 stop is cumulative over all models. Each model process gets a third of it, so the
three together stop at $25 at most; a model that reaches its share raises `BudgetStop` (stop and ask before spending more).

    python scripts/hosted_zeroshot.py run clef [flakebench idoft]    # live: the full pass needs approval
    python scripts/hosted_zeroshot.py dryrun clef                     # first 5 tests per dataset -> results/hosted_zeroshot/dryrun/
    python scripts/hosted_zeroshot.py status [dryrun]                 # coverage, spend, failures per model
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.api.systemone import MODELS, SPEND_CAP_USD, Harness
from src.data.folds import load_folds
from src.pipeline import LOADERS

OUT = ROOT / "results" / "hosted_zeroshot"
QUESTIONS = {"flakebench": ("flaky", "category"), "idoft": ("flaky",)}
PREFIX = {"flakebench": "fb-", "idoft": "idoft-"}
PER_MODEL_CAP = SPEND_CAP_USD / len(MODELS)
DRYRUN_TESTS = 5


def records(dataset):
    """The dataset's canonical tests: every id in the frozen fold file (SHA-256 checked), in id order."""
    by_id = {r["test_id"]: r for r in LOADERS[dataset]()}
    return [by_id[t] for t in sorted(load_folds(dataset)["fold_of"])]


def expected():
    """{(dataset, question): number of tests} for the full pass."""
    return {(d, q): len(load_folds(d)["fold_of"]) for d in QUESTIONS for q in QUESTIONS[d]}


def run(model, datasets=tuple(QUESTIONS), out=OUT, limit=None, **harness_kw):
    harness_kw.setdefault("env", ROOT / ".env")
    h = Harness(Path(out) / model, spend_cap=PER_MODEL_CAP, **harness_kw)
    counts = {}
    for d in datasets:
        recs = records(d)
        counts[d] = h.run(model, recs[:limit] if limit else recs, questions=QUESTIONS[d], tag=f"zeroshot:{d}")
    return counts


def dataset_of(test_id):
    return next(d for d, p in PREFIX.items() if test_id.startswith(p))


def status(out=OUT):
    """Per model: answered per (dataset, question), spend, largest input, unresolved failures."""
    exp, lines, total = expected(), [], 0.0
    for m in MODELS:
        p = Path(out) / m / f"{m}.jsonl"
        rows = [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []
        done = {(r["test_id"], r["question"]) for r in rows}
        spend = sum(r["cost_usd"] for r in rows)
        total += spend
        cov = ", ".join(f"{d}/{q} {sum(1 for t, qq in done if qq == q and dataset_of(t) == d)}/{n}"
                        for (d, q), n in exp.items())
        f = Path(out) / m / "failures.jsonl"
        failed = {(r["test_id"], r["question"]) for r in map(json.loads, filter(str.strip, f.read_text(
            encoding="utf-8").splitlines()))} if f.exists() else set()
        biggest = max((r["input_tokens"] or 0 for r in rows), default=0)
        lines.append(f"{m}: {cov}; spend ${spend:.4f} (cap ${PER_MODEL_CAP:.2f}); largest input {biggest} tokens; "
                     f"failures logged for {len(failed)} items, {len(failed - done)} still unanswered")
    lines.append(f"total spend ${total:.4f} (stop at ${SPEND_CAP_USD:.2f})")
    print("\n".join(lines))
    return lines


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "run":
        print(run(sys.argv[2], tuple(sys.argv[3:]) or tuple(QUESTIONS)))
    elif cmd == "dryrun":
        print(run(sys.argv[2], out=OUT / "dryrun", limit=DRYRUN_TESTS))
    elif cmd == "status":
        status(OUT / sys.argv[2] if len(sys.argv) > 2 else OUT)
