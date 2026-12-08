"""Jev's repeat run of the context arms (project decision, 2026-10-30): one repeat of each of Jev's three arms of the
context experiment on ReproFlake and IDoFT, to tell whether the context sentence's effect exceeds Jev's run-to-run
variation. **Live calls spend money**: approved 2026-10-30 and 2026-11-01 (project decisions).

The requests are the context experiment's, unchanged (`scripts/context_jev.py`): the same records, the same states
(checked against `data/processed/<ds>/context_inputs.jsonl` before any request), the same questions, the same `Harness`.

  control           both datasets: the context experiment's control tests (ReproFlake: the ReproFlake study's 10 smoke
                    tests; IDoFT: 20 seeded) with the test-only question, compared with the stored test-only answers.
                    Stops unless every answer is in and Jev's served version is `VERSION`
                    -> results/jev_repeat/<ds>_control/ (+ control.json)
  run <ds> <arm>    every test, arm test_only | no_sentence | sentence -> results/jev_repeat/<ds>_<arm>_r2/jev.jsonl
  status            answered, spend, served versions per directory
  score             repeat variation, sentence effect and context effect -> results/jev_repeat/repeat.{json,md}
Spend stops at $2 over every repeat-run directory: each harness gets $2 minus what the others spent.

Scoring, with the context experiment's scoring functions unchanged (`scripts/context_score.py`): ReproFlake four-way
macro-F1 (and the context experiment's other statistics) raw and BCTS (`fix_absent`); IDoFT AUPRC raw, Brier skill and
resolution after Platt. Run 1 is the context experiment's (test only: the stored zero-shot answers; context arms:
`results/context/jev/`). Differences, each paired on the same 1,000 project resamples:
* repeat: each arm's run 2 minus its run 1;
* sentence: with the sentence minus without, in run 1 and in run 2;
* context: context (no sentence) minus test only, in run 1 and in run 2.
Verdict: the sentence effect counts only if it has the same sign in both runs, both intervals exclude
zero, and it is larger in size, in both runs, than the larger repeat difference of the two arms it compares.

    python scripts/jev_repeat.py control | run idoft sentence | status | score
"""
import argparse
import importlib.util
import json
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.api.systemone import Harness
from src.data.datasets import read_jsonl
from src.data.folds import load_folds, project_key
from src.pipeline import LOADERS


def _script(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


context_jev, context_score = _script("context_jev"), _script("context_score")

OUT = ROOT / "results/jev_repeat"
CAP_USD = 2.0
MODEL = "jev"
VERSION = "typesafe/jev-1.13-20260917"
ARMS = ("test_only", "no_sentence", "sentence")
DATASETS = ("reproflake", "idoft")
RUN1 = context_score.JEV                        # {dataset: {arm: path}}
# The headline metrics: (method, statistic).
HEADLINE = {"reproflake": (("raw", "macro_f1"), ("bcts", "macro_f1")),
            "idoft": (("raw", "auprc"), ("platt", "brier_skill"), ("platt", "resolution"))}


def run2_dir(dataset, arm):
    return OUT / f"{dataset}_{arm}_r2"


def run2_path(dataset, arm):
    return run2_dir(dataset, arm) / f"{MODEL}.jsonl"


# ---------------------------------------------------------------- calls

def dirs():
    return sorted(p for p in OUT.iterdir() if p.is_dir()) if OUT.exists() else []


def spend():
    """{directory name: USD} over every repeat-run directory."""
    return {d.name: sum(Harness(d, env=None, log=lambda *_: None).spend().values()) for d in dirs()}


def harness(path):
    others = sum(v for k, v in spend().items() if k != path.name)
    return Harness(path, spend_cap=CAP_USD - others, env=ROOT / ".env")


def control():
    """The context control on both datasets; stops on a missing answer or another served version."""
    res = {}
    for ds in DATASETS:
        d = OUT / f"{ds}_control"
        harness(d).run(MODEL, context_jev.control_records(ds, context_jev.records(ds)), questions=(context_jev.QID[ds],),
                       tag=f"j_control:{ds}")
        res[ds] = context_jev.compare(ds, out=OUT)
        print(ds, json.dumps(res[ds]), flush=True)
    n_want = {"reproflake": 10, "idoft": 2 * context_jev.CONTROL_PER_LABEL}
    bad = [f"{ds}: {r['tests']} of {n_want[ds]} answered, versions {r['versions_now']}" for ds, r in res.items()
           if r["tests"] != n_want[ds] or r["versions_now"] != [VERSION]]
    if bad:
        raise SystemExit("control failed, stop and ask before going on: " + "; ".join(bad))
    return res


def run(dataset, arm):
    recs = context_jev.records(dataset)
    qid = context_jev.QID[dataset]
    h = harness(run2_dir(dataset, arm))
    if arm == "test_only":
        h.run(MODEL, recs, questions=(qid,), tag=f"j_test_only:{dataset}")
        return
    ctx = context_jev.pieces(dataset)
    context_jev.check_states(dataset, recs, ctx)
    h.run(MODEL, recs, questions=(qid,), tag=f"j_{arm}:{dataset}", context=ctx, sentence=arm == "sentence")


def status():
    lines = []
    for d in dirs():
        p = d / f"{MODEL}.jsonl"
        rows = read_jsonl(p) if p.exists() else []
        f = d / "failures.jsonl"
        failed = {(r["test_id"], r["question"]) for r in read_jsonl(f)} if f.exists() else set()
        done = {(r["test_id"], r["question"]) for r in rows}
        lines.append(f"{d.name}: {len(rows)} answered, ${sum(r['cost_usd'] for r in rows):.4f}, versions "
                     f"{sorted({r['model_version'] for r in rows})}, {len(failed - done)} failed and unanswered")
    lines.append(f"total ${sum(spend().values()):.4f} (stop at ${CAP_USD:.2f})")
    print("\n".join(lines))
    return lines


# ---------------------------------------------------------------- scoring

def reproflake_arms(paths):
    """stats, groups and {method: {key: P}} for answer files {key: path}, as the context scoring builds Jev's arms."""
    data = context_score.reproflake_scores.Data()
    ids = set(data.ids)
    rows = {k: context_score.jev_rows(p, ids, "fourway") for k, p in paths.items()}
    P = {k: context_score.reproflake_scores.probabilities(context_score.jev_reproflake_logits(r, data), data)
         for k, r in rows.items()}
    cols = {"raw": 0, "bcts": 1}
    versions = sorted({r["model_version"] for rs in rows.values() for r in rs.values()})
    return (context_score.reproflake_stats(data), data.groups, {m: {k: P[k][c] for k in paths} for m, c in cols.items()},
            versions)


def idoft_arms(paths):
    by_id = {r["test_id"]: r for r in LOADERS["idoft"]()}
    folds = load_folds("idoft")
    order = sorted(folds["fold_of"])
    y = np.array([by_id[t]["label_binary"] for t in order])
    groups = np.array([project_key(by_id[t]["project"]) for t in order])
    rows = {k: context_score.jev_rows(p, set(order), "flaky") for k, p in paths.items()}
    out = {"raw": {}, "platt": {}}
    for k, rs in rows.items():
        zeroshot = context_score.hosted_zeroshot_score
        ans = {(t, "flaky"): [r["probs"][o] for o in zeroshot.OUTCOMES["flaky"]] for t, r in rs.items()}
        jids, probs, _, _ = zeroshot.pooled("jev", "idoft", "flaky", ans, by_id, folds)
        pos = {t: i for i, t in enumerate(jids)}
        sel = [pos[t] for t in order]
        for m in out:
            out[m][k] = probs[m][sel, 1]
    versions = sorted({r["model_version"] for rs in rows.values() for r in rs.values()})
    return context_score.idoft_stats(y), groups, out, versions


def differences():
    """(name, minuend key, subtrahend key) over the six arm-runs, keyed `<arm>@<run>`."""
    out = [(f"repeat {a}", f"{a}@2", f"{a}@1") for a in ARMS]
    for r in (1, 2):
        out += [(f"sentence run {r}", f"sentence@{r}", f"no_sentence@{r}"),
                (f"context run {r}", f"no_sentence@{r}", f"test_only@{r}")]
    return out


def verdict(diffs, stat):
    """The verdict rule on one statistic's {name: {point, lo, hi, excludes_zero}}."""
    s1, s2 = diffs["sentence run 1"][stat], diffs["sentence run 2"][stat]
    noise = max(abs(diffs["repeat sentence"][stat]["point"]), abs(diffs["repeat no_sentence"][stat]["point"]))
    same_sign = np.sign(s1["point"]) == np.sign(s2["point"]) != 0
    both_exclude = s1["excludes_zero"] and s2["excludes_zero"]
    above = min(abs(s1["point"]), abs(s2["point"])) > noise
    return {"same_sign": bool(same_sign), "both_exclude_zero": bool(both_exclude), "repeat_size": noise,
            "above_repeat": bool(above), "counts": bool(same_sign and both_exclude and above)}


def score_dataset(dataset):
    paths = {f"{a}@1": RUN1[dataset][a] for a in ARMS}
    paths.update({f"{a}@2": run2_path(dataset, a) for a in ARMS})
    stats, groups, P, versions = (reproflake_arms if dataset == "reproflake" else idoft_arms)(paths)
    out = {"files": {k: str(Path(p).relative_to(ROOT)) for k, p in paths.items()}, "versions": versions,
           "methods": {}}
    for m, arms in P.items():
        diffs = {name: context_score.paired(stats, [arms[a]], [arms[b]], groups) for name, a, b in differences()}
        out["methods"][m] = {"points": {k: context_score.points(stats, Pk) for k, Pk in arms.items()},
                             "differences": diffs}
    out["verdicts"] = {f"{m} {s}": verdict(out["methods"][m]["differences"], s) for m, s in HEADLINE[dataset]}
    return out


def score():
    res = {"generated": datetime.now().isoformat(timespec="minutes"), "spend_usd": spend(),
           "datasets": {ds: score_dataset(ds) for ds in DATASETS}}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "repeat.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    (OUT / "repeat.md").write_text(render(res), encoding="utf-8")
    print(render(res))
    return res


def _ci(d, nd=3):
    return f"{d['point']:+.{nd}f} [{d['lo']:+.{nd}f}, {d['hi']:+.{nd}f}]"


NAMES = {"reproflake": "ReproFlake (four-way)", "idoft": "IDoFT (binary)"}
STAT_NAMES = {"macro_f1": "four-way macro-F1", "auprc": "AUPRC", "brier_skill": "Brier skill",
              "resolution": "Brier resolution"}
METHOD_NAMES = {"raw": "raw", "bcts": "BCTS", "platt": "Platt"}


def render(res):
    L = ["# Jev's repeat run on the context experiment's inputs", "",
         "`python scripts/jev_repeat.py score`. Run 1 is the context experiment's; run 2 repeats each arm once with "
         "the same requests. Every difference is paired on the same 1,000 project resamples, 95% percentile "
         "intervals; they hold calibration fits fixed. Arms: test only; context with the test-only question (no "
         "sentence); context with the added sentence.", "",
         f"Spend: ${sum(res['spend_usd'].values()):.4f} over {len(res['spend_usd'])} directories.", ""]
    for ds, r in res["datasets"].items():
        L += [f"## {NAMES[ds]}", "", f"Served versions: {', '.join(r['versions'])}.", "",
              "| Statistic | " + " | ".join(n for n, _, _ in differences()) + " |",
              "| --- |" + " --- |" * len(differences())]
        for m, s in HEADLINE[ds]:
            d = r["methods"][m]["differences"]
            L.append(f"| {STAT_NAMES[s]}, {METHOD_NAMES[m]} | " + " | ".join(_ci(d[n][s]) for n, _, _ in differences())
                     + " |")
        L += ["", "| Statistic | " + " | ".join(f"{a} run {k}" for a in ARMS for k in (1, 2)) + " |",
              "| --- |" + " --- |" * 6]
        for m, s in HEADLINE[ds]:
            p = r["methods"][m]["points"]
            L.append(f"| {STAT_NAMES[s]}, {METHOD_NAMES[m]} | " + " | ".join(f"{p[f'{a}@{k}'][s]:.3f}" for a in ARMS
                                                                           for k in (1, 2)) + " |")
        L += ["", "Sentence effect, by the rule (same sign in both runs, both intervals exclude zero, larger than "
              "the larger repeat difference of the two arms):", ""]
        for key, v in r["verdicts"].items():
            m, s = key.split(" ")
            L.append(f"- {STAT_NAMES[s]}, {METHOD_NAMES[m]}: {'counts' if v['counts'] else 'does not count'} "
                     f"(same sign {v['same_sign']}, both exclude zero {v['both_exclude_zero']}, repeat size "
                     f"{v['repeat_size']:.4f}, above it {v['above_repeat']})")
        L.append("")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["control", "run", "status", "score"])
    ap.add_argument("dataset", nargs="?", choices=DATASETS)
    ap.add_argument("arm", nargs="?", choices=ARMS)
    a = ap.parse_args()
    if a.step == "run":
        if not (a.dataset and a.arm):
            ap.error("run needs a dataset and an arm")
        run(a.dataset, a.arm)
        status()
    else:
        {"control": control, "status": status, "score": score}[a.step]()


if __name__ == "__main__":
    main()
