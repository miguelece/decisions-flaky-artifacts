"""Hosted answer accounting.

Every saved hosted answer file, per experiment x model x dataset x question x arm (zero-shot, ReproFlake, context,
context repeat), against the set of tests that file must answer (the frozen folds' `fold_of` ids; for the version
controls, the ids asked):
  requests        distinct (test, question) pairs the file must answer
  answered        pairs with a saved answer (`src/api/systemone.py::Harness.run` saves only answers that parse)
  failed          pairs with no saved answer after every attempt
  retried         answered pairs that needed more than one attempt (`attempts` > 1, or a logged failure before)
  POSTs           requests actually sent: one saved answer or one `failures.jsonl` entry per POST
  malformed       options other than the question's criteria, a probability outside [0, 1], or probabilities whose
                  sum is off 1 by more than 1e-6 (Jev rounds to 2 decimals, so its choice answers can be off by 0.01)
How each scorer treats a missing or unparseable answer is cited by file:line (`TREATMENT`). Rows with a failed request
are recomputed with the missing answers scored as wrong (`scored_as_wrong`); there are none.
Jev's rounding: renormalizing a row changes neither its argmax nor a softmax calibrator's output (BCTS and TS are
shift-invariant per row in log space), only the raw 1 - P(non-flaky); `renormalized_detection` measures that on
FlakeBench detection.
Output (counts only): results/hosted_accounting/hosted_accounting.{json,md}.
    python scripts/hosted_accounting.py
"""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.api.systemone import QUESTIONS
from src.data.folds import load_folds
from src.pipeline import LOADERS, _lean

OUT = ROOT / "results" / "hosted_accounting"
PREFIX = {"FlakeBench": "fb-", "IDoFT": "idoft-", "ReproFlake": "reproflake-"}
FOLD_FILE = {"FlakeBench": "flakebench", "IDoFT": "idoft", "ReproFlake": "reproflake"}
NAMES = {"clef": "Clef", "clef-flash": "Clef-flash", "jev": "Jev"}
SUM_TOL, ROUNDING_TOL = 1e-6, 0.01 + 1e-9
# (experiment, model id, dataset, question, arm, answer file, scored)
FILES = []
for m in NAMES:
    FILES += [("zero-shot", m, "FlakeBench", "flaky", "test only", f"results/hosted_zeroshot/{m}/{m}.jsonl", True),
              ("zero-shot", m, "FlakeBench", "category", "test only", f"results/hosted_zeroshot/{m}/{m}.jsonl", True),
              ("zero-shot", m, "IDoFT", "flaky", "test only", f"results/hosted_zeroshot/{m}/{m}.jsonl", True)]
for m in NAMES:
    FILES.append(("ReproFlake", m, "ReproFlake", "fourway", "test only",
                  f"results/reproflake/zeroshot/main/{m}.jsonl", True))
for ds, d, q in (("IDoFT", "idoft", "flaky"), ("ReproFlake", "reproflake", "fourway")):
    FILES += [("context", "jev", ds, q, "context", f"results/context/jev/{d}_nosentence/jev.jsonl", True),
              ("context", "jev", ds, q, "context + sentence", f"results/context/jev/{d}/jev.jsonl", True),
              ("context", "jev", ds, q, "version control", f"results/context/jev/{d}_control/jev.jsonl", False)]
for ds, d, q in (("IDoFT", "idoft", "flaky"), ("ReproFlake", "reproflake", "fourway")):
    FILES += [("context repeat", "jev", ds, q, "test only (run 2)",
               f"results/jev_repeat/{d}_test_only_r2/jev.jsonl", True),
              ("context repeat", "jev", ds, q, "context (run 2)",
               f"results/jev_repeat/{d}_no_sentence_r2/jev.jsonl", True),
              ("context repeat", "jev", ds, q, "context + sentence (run 2)",
               f"results/jev_repeat/{d}_sentence_r2/jev.jsonl", True),
              ("context repeat", "jev", ds, q, "version control", f"results/jev_repeat/{d}_control/jev.jsonl", False)]


def line_of(rel, needle):
    for i, line in enumerate((ROOT / rel).read_text(encoding="utf-8").splitlines(), 1):
        if needle in line:
            return f"{rel}:{i}"
    raise ValueError(f"{rel}: {needle!r} not found")


# (scorer, what it reads, what a missing or unparseable answer does, (file, needle))
TREATMENT = [
    ("Harness (all four experiments)", "every request",
     "an answer that does not parse is logged to failures.jsonl and never written to the answer file, so downstream "
     "it is a missing answer", ("src/api/systemone.py", 'self._fail({**meta, "status": 200, "parse_error"')),
    ("Harness (all four experiments)", "every request",
     "probabilities are saved as returned: no renormalization, no clipping",
     ("src/api/systemone.py", "Probabilities are kept")),
    ("scripts/hosted_zeroshot_score.py::answers, pooled", "zero-shot six-way and binary heads",
     "a missing (test, question) raises KeyError and the run stops", ("scripts/hosted_zeroshot_score.py",
                                                                      "pv = np.array([ans[t, question] for t in val], float)")),
    ("scripts/hosted_zeroshot_score.py::pooled_detection", "zero-shot detection (Platt)",
     "a missing (test, question) raises KeyError and the run stops",
     ("scripts/hosted_zeroshot_score.py", "zv = detection_logits(np.array([ans[t, question] for t in val], float)")),
    ("scripts/reproflake_scores.py::hosted_logits", "ReproFlake zero-shot four-way",
     "any missing test returns None; the model is then listed under 'Missing (not scored yet)' and gets no row",
     ("scripts/reproflake_scores.py", "if set(data.ids) - set(z):")),
    ("scripts/context_score.py::jev_rows",
     "context-experiment Jev arms (and the zero-shot and ReproFlake files as its test-only arm)",
     "any missing or duplicated test stops the run (SystemExit)",
     ("scripts/context_score.py", 'raise SystemExit(f"{path}: {len(missing)} tests unanswered')),
    ("scripts/jev_repeat.py", "context-repeat run-2 arms", "reads through context_score.py::jev_rows: stops the run",
     ("scripts/jev_repeat.py", '.jev_rows(p, ids, "fourway")')),
    ("scripts/usefulness.py::hosted_scores", "usefulness review budgets (zero-shot answers)",
     "a test without a score raises ValueError in score_detection and the run stops",
     ("scripts/usefulness.py", 'raise ValueError(f"{dataset} {name} seed {s}: {len(missing)} tests without a score")')),
    ("src/calibration/posthoc.py::BiasCorrectedTS", "every BCTS row",
     "softmax of the log probabilities: a row's sum off 1 shifts its logits equally and changes nothing",
     ("src/calibration/posthoc.py", "return softmax(z / self.temperature + self.bias, axis=1)")),
]


def _jsonl(path):
    if not path.exists():
        return []
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def check_probs(probs, qid):
    """(options ok, in range, |sum - 1|) of one saved answer against its question's criteria."""
    vals = list(probs.values())
    ok_opts = set(probs) == set(QUESTIONS[qid]["criteria"])
    in_range = all(isinstance(v, (int, float)) and 0.0 <= v <= 1.0 for v in vals)
    return ok_opts, in_range, abs(sum(vals) - 1.0)


def account(exp, model, ds, qid, arm, rel, scored, expected):
    """One accounting row, plus the per-answer lists it counts (failures and sums off by more than 1e-6)."""
    keep = lambda r: r["test_id"].startswith(PREFIX[ds]) and r["question"] == qid and r.get("model", model) == model
    recs = [r for r in _jsonl(ROOT / rel) if keep(r)]
    fails = [r for r in _jsonl((ROOT / rel).parent / "failures.jsonl") if keep(r)]
    answered = {r["test_id"] for r in recs}
    want = set(expected) if scored else answered | {f["test_id"] for f in fails}
    failed_ids = {f["test_id"] for f in fails}
    retried = {r["test_id"] for r in recs if r["attempts"] > 1} | (failed_ids & answered)
    checks = [(r, *check_probs(r["probs"], qid)) for r in recs]
    off = [(r, d) for r, _, _, d in checks if d > SUM_TOL]
    row = {"experiment": exp, "model": NAMES[model], "dataset": ds, "question": qid, "arm": arm, "source": rel,
           "scored": scored, "requests": len(want), "answered": len(answered & want), "failed": len(want - answered),
           "outside_set": len(answered - want), "duplicates": len(recs) - len(answered), "retried": len(retried),
           "posts": len(recs) + len(fails), "failed_attempts": dict(Counter(str(f.get("status")) for f in fails)),
           "parse_errors": sum("parse_error" in f for f in fails),
           "bad_options": sum(not o for _, o, _, _ in checks), "out_of_range": sum(not i for _, _, i, _ in checks),
           "sum_off": len(off), "sum_off_within_rounding": sum(d <= ROUNDING_TOL for _, d in off),
           "max_sum_dev": max((d for *_, d in checks), default=0.0)}
    fail_list = [{"source": rel, "test_id": f["test_id"], "question": qid, "model": model, "attempt": f.get("attempt"),
                  "status": f.get("status"), "will_retry": f.get("will_retry"), "parse_error": f.get("parse_error"),
                  "answered_later": f["test_id"] in answered,
                  "response": json.dumps(f.get("response"))[:300]} for f in fails]
    off_list = [{"source": rel, "test_id": r["test_id"], "question": qid, "model": model, "sum": round(sum(r["probs"].values()), 6),
                 "probs": json.dumps(r["probs"])} for r, _ in off]
    return row, fail_list, off_list


def scored_as_wrong(probs, ids, truth, outcomes):
    """{test_id: probabilities in `outcomes` order} for every id: a missing answer puts all its mass on the first
    outcome that is not the test's true one (missing answers are scored as wrong)."""
    out = dict(probs)
    for t in ids:
        if t not in out:
            wrong = next(o for o in outcomes if o != truth[t])
            out[t] = [1.0 if o == wrong else 0.0 for o in outcomes]
    return out


def renormalized_detection(model="jev"):
    """Fold-averaged FlakeBench detection AUPRC of `model`'s six-way P(flaky), raw and Platt, as saved and with each
    answer renormalized to sum to 1 (the zero-shot scorer's own functions; only rows whose sum is off
    1 change)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("hosted_zeroshot_score", ROOT / "scripts" / "hosted_zeroshot_score.py")
    zeroshot = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(zeroshot)
    ans, _ = zeroshot.answers(model, zeroshot.OUT)
    ans = {k: v for k, v in ans.items() if k[1] == "category"}
    norm = {k: list(np.asarray(v, float) / np.sum(v)) for k, v in ans.items()}
    by_id = {r["test_id"]: r for r in LOADERS["flakebench"]()}
    folds = load_folds("flakebench")
    out = {}
    for name, a in (("as saved", ans), ("renormalized", norm)):
        ids, probs = zeroshot.pooled_detection(model, "category", a, by_id, folds)
        y = np.array([by_id[t]["label_binary"] for t in ids], float)
        fold = np.array([folds["fold_of"][t] for t in ids])
        out[name] = {m: float(np.mean([_lean(p[fold == k], y[fold == k])["auprc"] for k in range(1, 5)]))
                     for m, p in probs.items()}
    out["changed_rows"] = sum(abs(sum(v) - 1.0) > SUM_TOL for v in ans.values())
    return out


def main(out=OUT):
    expected = {ds: sorted(load_folds(f)["fold_of"]) for ds, f in FOLD_FILE.items()}
    rows = [account(*x, expected[x[2]])[0] for x in FILES]
    affected = [r for r in rows if r["scored"] and r["failed"]]
    if affected:                                  # scored_as_wrong would recompute these; stop for a decision first
        raise SystemExit(f"{len(affected)} scored rows have failed requests: recompute them with scored_as_wrong")
    sc = [r for r in rows if r["scored"]]
    totals = {k: sum(r[k] for r in sc) for k in ("requests", "answered", "failed", "retried", "posts", "parse_errors",
                                                 "bad_options", "out_of_range", "sum_off", "duplicates", "outside_set")}
    totals["sum_off_within_rounding"] = sum(r["sum_off_within_rounding"] for r in sc)
    res = {"rows": rows, "totals": totals, "recomputed_rows": [], "renormalized_jev_detection": renormalized_detection(),
           "treatment": [{"scorer": s, "reads": w, "missing_or_unparseable": t, "cite": line_of(*c)}
                         for s, w, t, c in TREATMENT],
           "setup_sentence": setup_sentence(totals)}
    out.mkdir(parents=True, exist_ok=True)
    (out / "hosted_accounting.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    (out / "hosted_accounting.md").write_text(render(res), encoding="utf-8")
    return res


def setup_sentence(t):
    return (f"{t['failed']} of {t['requests']:,} hosted answers failed to parse or never arrived (they would be scored "
            f"as wrong); {t['retried']} were answered after a retried transient error. Jev rounds its probabilities to "
            f"two decimals, so {t['sum_off']} of its multi-class answers sum to 1 only within 0.01; they are scored as "
            "returned.")


def render(res):
    t, rn = res["totals"], res["renormalized_jev_detection"]
    L = ["# Hosted answer accounting", "",
         "`python scripts/hosted_accounting.py`. One row per saved answer file, question and arm. Requests: the "
         "(test, question) pairs the file must answer, which are the frozen folds' tests for scored rows and the ids "
         "asked for the version controls (not scored). POSTs: requests sent, one saved answer or one logged failed "
         "attempt each. Failed: pairs without an answer after every attempt. Retried: answered after more than one "
         "attempt. Sum off: probabilities summing to 1 by more than 1e-6 (all within Jev's 2-decimal rounding: "
         "column 'within 0.01').", "",
         "| Exp. | Model | Dataset | Question | Arm | Requests | Answered | Failed | Retried | POSTs | Failed attempts "
         "(HTTP status) | Parse errors | Bad options / out of range | Sum off (within 0.01) |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in res["rows"]:
        fa = ", ".join(f"{k}: {v}" for k, v in sorted(r["failed_attempts"].items())) or "—"
        fa = fa.replace("None", "connection/timeout")
        arm = r["arm"] + ("" if r["scored"] else " (not scored)")
        L.append(f"| {r['experiment']} | {r['model']} | {r['dataset']} | {r['question']} | {arm} | {r['requests']:,} | "
                 f"{r['answered']:,} | {r['failed']} | {r['retried']} | {r['posts']:,} | {fa} | {r['parse_errors']} | "
                 f"{r['bad_options']} / {r['out_of_range']} | {r['sum_off']} ({r['sum_off_within_rounding']}) |")
    L += ["", f"**Scored rows, total:** {t['requests']:,} requests, {t['answered']:,} answered, {t['failed']} failed, "
          f"{t['retried']} retried, {t['posts']:,} POSTs, {t['parse_errors']} parse errors, {t['bad_options']} answers "
          f"with other options, {t['out_of_range']} out of range, {t['sum_off']} sums off by more than 1e-6 (all "
          f"{t['sum_off_within_rounding']} within 0.01), {t['duplicates']} duplicates, {t['outside_set']} answers "
          "outside the scored tests.", "",
          "**Recomputed rows (missing answers scored as wrong):** none; no scored row has a failed request.", "",
          "## How each scorer treats a missing or unparseable answer", "",
          "| Scorer | Reads | Missing or unparseable answer | Code |", "|---|---|---|---|"]
    L += [f"| {x['scorer']} | {x['reads']} | {x['missing_or_unparseable']} | `{x['cite']}` |" for x in res["treatment"]]
    L += ["", "## Jev's rounded sums", "",
          "Renormalizing an answer changes neither its argmax (macro-F1, accuracy) nor a softmax calibrator's output "
          "(BCTS, TS: a row's log-probabilities shift by one constant). It changes the raw P(flaky) = 1 - P(non-flaky) "
          f"behind FlakeBench detection, in {rn['changed_rows']} of Jev's 8,210 answers. Fold-averaged detection "
          "AUPRC, as saved / renormalized: " + "; ".join(
              f"{m} {rn['as saved'][m]:.4f} / {rn['renormalized'][m]:.4f}" for m in rn["as saved"]) + ".", "",
          "## Setup sentence", "", res["setup_sentence"]]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    r = main()
    print(json.dumps(r["totals"]), json.dumps(r["renormalized_jev_detection"]))
    print(r["setup_sentence"])
