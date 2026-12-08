"""Jev once on each dataset with context. **Live calls spend money**: project approval, 2026-10-27.

The question is the test-only run's (ReproFlake: the four-way Choice `QUESTIONS["fourway"]`; IDoFT: the binary
Noul `QUESTIONS["flaky"]`) plus `CONTEXT_SENTENCE` (`src/api/systemone.py::question`). The state is
`model_input(record, context=pieces)`, with `scripts/context.py::context_pieces` of each test's resolution (none
for a test that was not resolved): the text `context.py inputs` writes, checked for every test before the first
request. Every test of the frozen folds, in id order, through `Harness` (one question per request, resumable).

  control <dataset>  the test-only question on a fixed handful of tests (ReproFlake: the 10 smoke tests; IDoFT: 10
                     flaky and 10 non-flaky, seeded), then compared with the stored test-only answers
                     (`results/reproflake/zeroshot/main`, `results/hosted_zeroshot/jev`), so a change of Jev since then shows
                     -> results/context/jev/<dataset>_control/ (+ control.json)
  main <dataset>     every test, with context -> results/context/jev/<dataset>/jev.jsonl
  nosentence <dataset>  every test, with context and the test-only question (no CONTEXT_SENTENCE; project decision, 2026-10-27,
                     after the sentence alone moved Jev's ReproFlake answers) -> results/context/jev/<dataset>_nosentence/
  status             answered, spend, largest input and served versions per directory

Spend stops at $10 over every Jev directory of the context experiment: each harness gets $10 minus what the others spent.

    python scripts/context_jev.py control reproflake | main idoft | status
"""
import argparse
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.api.systemone import Harness
from src.data.datasets import read_jsonl
from src.data.inputs import model_input


def _script(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


context, hosted_zeroshot, reproflake_zeroshot = _script("context"), _script("hosted_zeroshot"), _script("reproflake_zeroshot")

OUT = ROOT / "results/context/jev"
QID = {"reproflake": "fourway", "idoft": "flaky"}
TEST_ONLY = {"reproflake": ROOT / "results/reproflake/zeroshot/main/jev.jsonl", "idoft": ROOT / "results/hosted_zeroshot/jev/jev.jsonl"}
CAP_USD = 10.0
MODEL = "jev"
CONTROL_PER_LABEL, CONTROL_SEED = 10, 20261027


def records(dataset):
    """Every test of the dataset's frozen folds, in id order (the test-only runs' records)."""
    return reproflake_zeroshot.records() if dataset == "reproflake" else hosted_zeroshot.records("idoft")


def pieces(dataset):
    """{test_id: context pieces}, as `context.py inputs` builds them."""
    out = {}
    for res in read_jsonl(context.CONTEXT[dataset]):
        out[res["test_id"]] = context.context_pieces(res) if res["status"].startswith("resolved") else []
    return out


def check_states(dataset, recs, ctx):
    """Every state equals the context text the context inputs hold (`context_inputs.jsonl`). Kev's records are this text under
    Kev's 7,552-token budget (`context_kev_inputs.py::fit`), so Kev reads otherwise on 3 tests: reproflake-0015 and
    idoft-00676 keep their truncated test-only state, idoft-00678 has its context cut (`lengths_<dataset>.json`)."""
    want = {r["test_id"]: r["context_text"] for r in read_jsonl(context.INPUTS[dataset])}
    bad = [r["test_id"] for r in recs if str(model_input(r, context=ctx[r["test_id"]])) != want[r["test_id"]]]
    if bad or len(want) != len(recs):
        raise SystemExit(f"{dataset}: {len(bad)} states differ from context_inputs ({bad[:5]}); {len(want)} inputs for "
                         f"{len(recs)} tests")


def control_records(dataset, recs):
    if dataset == "reproflake":
        return reproflake_zeroshot.smoke_records(recs)
    rng, out = np.random.default_rng(CONTROL_SEED), []
    for label in (1, 0):
        pool = [r for r in recs if r["label_binary"] == label]
        out += [pool[i] for i in sorted(rng.choice(len(pool), CONTROL_PER_LABEL, replace=False))]
    return sorted(out, key=lambda r: r["test_id"])


def dirs():
    return sorted(p for p in OUT.iterdir() if p.is_dir()) if OUT.exists() else []


def spend():
    """{directory name: USD} over every Jev directory of the context experiment."""
    return {d.name: sum(Harness(d, env=None, log=lambda *_: None).spend().values()) for d in dirs()}


def harness(name):
    others = sum(v for k, v in spend().items() if k != name)
    return Harness(OUT / name, spend_cap=CAP_USD - others, env=ROOT / ".env")


def _answers(path, qid):
    return {r["test_id"]: r for r in read_jsonl(path) if r["question"] == qid} if Path(path).exists() else {}


def compare(dataset, out=OUT, test_only=TEST_ONLY):
    """The control's answers against the stored test-only run's, per test: largest absolute probability change,
    argmax agreement, served versions."""
    qid = QID[dataset]
    now, then = _answers(out / f"{dataset}_control" / f"{MODEL}.jsonl", qid), _answers(test_only[dataset], qid)
    both = sorted(set(now) & set(then))
    diffs = [max(abs(now[t]["probs"][c] - then[t]["probs"][c]) for c in now[t]["probs"]) for t in both]
    res = {"tests": len(both), "max_abs_diff": max(diffs, default=None),
           "mean_abs_diff": float(np.mean(diffs)) if diffs else None,
           "argmax_agree": sum(max(now[t]["probs"], key=now[t]["probs"].get) ==
                               max(then[t]["probs"], key=then[t]["probs"].get) for t in both),
           "versions_now": sorted({now[t]["model_version"] for t in both}),
           "versions_then": sorted({then[t]["model_version"] for t in both})}
    (out / f"{dataset}_control" / "control.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    return res


def status():
    lines = []
    for d in dirs():
        rows = read_jsonl(d / f"{MODEL}.jsonl") if (d / f"{MODEL}.jsonl").exists() else []
        f = d / "failures.jsonl"
        failed = {(r["test_id"], r["question"]) for r in read_jsonl(f)} if f.exists() else set()
        done = {(r["test_id"], r["question"]) for r in rows}
        lines.append(f"{d.name}: {len(rows)} answered, ${sum(r['cost_usd'] for r in rows):.4f}, largest input "
                     f"{max((r['input_tokens'] or 0 for r in rows), default=0)} tokens, versions "
                     f"{sorted({r['model_version'] for r in rows})}, {len(failed - done)} failed and unanswered")
    lines.append(f"total ${sum(spend().values()):.4f} (stop at ${CAP_USD:.2f})")
    print("\n".join(lines))
    return lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["control", "main", "nosentence", "status"])
    ap.add_argument("dataset", nargs="?", choices=list(QID))
    a = ap.parse_args()
    if a.step == "status":
        status()
        return
    if not a.dataset:
        ap.error(f"{a.step} needs a dataset")
    recs = records(a.dataset)
    if a.step == "control":
        harness(f"{a.dataset}_control").run(MODEL, control_records(a.dataset, recs), questions=(QID[a.dataset],),
                                            tag=f"context_control:{a.dataset}")
        print(json.dumps(compare(a.dataset), indent=1))
    else:
        ctx = pieces(a.dataset)
        check_states(a.dataset, recs, ctx)
        sentence = a.step == "main"
        name = a.dataset if sentence else f"{a.dataset}_nosentence"
        harness(name).run(MODEL, recs, questions=(QID[a.dataset],), tag=f"context{'' if sentence else '_nosentence'}:"
                          f"{a.dataset}", context=ctx, sentence=sentence)
    status()


if __name__ == "__main__":
    main()
