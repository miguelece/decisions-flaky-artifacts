"""Detection confidence by FlakyFix fix category on IDoFT.

FlakyFix (figshare 22756685, md5 1a5e2b3b97b51a9eda14ac7e6a5b9442, unpacked into `data/raw/flakyfix/`) labels 562
IDoFT flaky tests with fix categories (`Auto_labels`, comma-separated: a test can have several). Its file names
each test by simple class and method only, so the mapping to our IDoFT rows (`load_idoft`) is:

* key (class, method), matched against IDoFT **flaky** rows only;
* the project comes from FlakyFix's own IDoFT snapshot (`Data/Idoft_data-23_oct_2023.csv`): the repository names
  whose fully-qualified test name ends in `.class.method`. A match must agree with one of them (`project_key`);
* with no snapshot project, a key that names exactly one IDoFT project is matched and counted as "name only";
* a key that matches several of our rows in one project (the same test at several versions) maps to all of them.

Confidence: P(flaky) on each matched test from the run whose test fold holds it, raw and after Platt refitted per
fold on that run's validation ids (`PlattScaling`). Reported per category: tests, mean P(flaky), share with
P(flaky) >= 0.5. Categories with fewer than 10 tests are flagged. No labels are built and no model is trained.

Runs: the IDoFT detection seed-42 runs (`<model>_idoft`, saved outputs) and, beside them, the `_idoft_xfb` models
with seeds 42-44 (mean over seeds).

    python scripts/fix_categories.py      # -> results/fix_categories/{mapping.csv, fix_categories.{json,md}}
"""
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.calibration.posthoc import PlattScaling  # noqa: E402
from src.data.datasets import load_idoft, read_jsonl  # noqa: E402
from src.data.folds import project_key  # noqa: E402

FF = ROOT / "data/raw/flakyfix/FlakyFix_ReplicationPackage/FlakyFix_ReplicationPackage"
LABELS = FF / "Results/IdoFT_dataset_filtered.csv"
SNAPSHOT = FF / "Data/Idoft_data-23_oct_2023.csv"
RUNS = ROOT / "results/runs"
OUT = ROOT / "results/fix_categories"
IDOFT_RUNS = ["codebert_ce_idoft", "laya512_ce_idoft", "laya512_rlcd_advnone_idoft"]
XFB = ["kev4b_idoft_xfb", "codebert_focal_idoft_xfb", "laya512_ce_idoft_xfb", "laya512_rlcd_advnone_idoft_xfb"]
SMALL = 10


def categories(labels):
    return sorted({c.strip() for c in str(labels).split(",") if c.strip() and c.strip() != "nan"})


def snapshot_projects():
    """(class, method) -> repository names (lower case) from FlakyFix's IDoFT snapshot."""
    snap = pd.read_csv(SNAPSHOT)
    out = defaultdict(set)
    for url, fqn in zip(snap["Project URL"], snap["Fully-Qualified Test Name (packageName.ClassName.methodName)"]):
        parts = str(fqn).split(".")
        if len(parts) >= 2:
            out[(parts[-2], parts[-1])].add(project_key(str(url).rstrip("/").split("/")[-1]))
    return out


def mapping():
    ff = pd.read_csv(LABELS)
    flaky = defaultdict(list)                                   # (class, method) -> [(project_key, test_id)]
    for r in load_idoft():
        if r["label_binary"] == 1:
            flaky[(r["class_name"], r["method_name"])].append((project_key(r["project"]), r["test_id"]))
    snap = snapshot_projects()
    rows, how = [], defaultdict(int)
    for c, m, labels in zip(ff["class_name"], ff["test_name"], ff["Auto_labels"]):
        cands, projects = flaky.get((c, m), []), snap.get((c, m), set())
        hit = [(p, t) for p, t in cands if p in projects]
        kind = "project"
        if not hit and cands and len({p for p, _ in cands}) == 1:
            hit, kind = cands, "name only"
        if not hit:
            kind = "no IDoFT flaky row" if not cands else "project disagrees"
        how[kind] += 1
        for p, t in hit:
            rows.append({"test_id": t, "project": p, "class_name": c, "method_name": m, "match": kind,
                         "categories": ";".join(categories(labels))})
    by_test = {}
    for r in rows:                                              # a FlakyFix duplicate maps to the same row once
        by_test.setdefault(r["test_id"], r)
    return ff, list(by_test.values()), dict(how)


def run_probs(run, seed):
    """test_id -> (raw P(flaky), Platt P(flaky)) over the run's four test folds; None if a fold is missing."""
    out = {}
    for k in range(1, 5):
        d = RUNS / run / f"fold{k}_seed{seed}"
        if not (d / "train_info.json").exists():
            return None
        val, test = read_jsonl(d / "predictions_val.jsonl"), read_jsonl(d / "predictions_test.jsonl")
        platt = PlattScaling().fit([r["logits"] for r in val], [r["label"] for r in val], [r["test_id"] for r in val])
        cal = platt.apply([r["logits"] for r in test], [r["test_id"] for r in test])[:, 1]
        for r, p in zip(test, cal):
            out[r["test_id"]] = (float(r["probs"][1]), float(p))
    return out


def summarize(probs, groups):
    """Per group: n, mean raw / Platt P(flaky), share with Platt P(flaky) >= 0.5."""
    out = {}
    for g, ids in groups.items():
        a = np.array([probs[t] for t in ids]) if ids else np.zeros((0, 2))
        out[g] = {"n": len(ids), "raw": float(a[:, 0].mean()) if len(a) else None,
                  "platt": float(a[:, 1].mean()) if len(a) else None,
                  "platt_ge_half": float((a[:, 1] >= 0.5).mean()) if len(a) else None}
    return out


def main():
    ff, rows, how = mapping()
    scored = set(run_probs(IDOFT_RUNS[0], 42))      # the tests these runs scored (every run scores the same set)
    unscored = sorted(r["test_id"] for r in rows if r["test_id"] not in scored)
    rows = [r for r in rows if r["test_id"] in scored]
    groups = defaultdict(list)
    for r in rows:
        for c in r["categories"].split(";"):
            if c:
                groups[c].append(r["test_id"])
        groups["(all matched)"].append(r["test_id"])
        if ";" not in r["categories"] and r["categories"]:
            groups["(single-category)"].append(r["test_id"])
    idoft_flaky = [r["test_id"] for r in load_idoft() if r["label_binary"] == 1 and r["test_id"] in scored]
    matched = {r["test_id"] for r in rows}
    groups["(IDoFT flaky, not in FlakyFix)"] = [t for t in idoft_flaky if t not in matched]
    order = sorted([g for g in groups if not g.startswith("(")], key=lambda g: (-len(groups[g]), g)) + \
        ["(single-category)", "(all matched)", "(IDoFT flaky, not in FlakyFix)"]

    models = {}
    for run in IDOFT_RUNS:
        p = run_probs(run, 42)
        if set(p) != scored:
            raise ValueError(f"{run}: a different test set from {IDOFT_RUNS[0]}")
        models[run] = {"seeds": [42], "per_seed": {"42": summarize(p, groups)}}
    for run in XFB:
        per = {str(s): summarize(p, groups) for s in (42, 43, 44) if (p := run_probs(run, s)) is not None}
        models[run] = {"seeds": [int(s) for s in per], "per_seed": per}
    for m in models.values():
        m["mean"] = {g: {k: float(np.mean([m["per_seed"][s][g][k] for s in m["per_seed"]]))
                         for k in ("raw", "platt", "platt_ge_half")} for g in order if groups[g]}

    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "mapping.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(sorted(rows, key=lambda r: r["test_id"]))
    data = {"flakyfix_rows": len(ff), "flakyfix_tests": int(ff[["class_name", "test_name"]].drop_duplicates().shape[0]),
            "match": how, "matched_idoft_rows": len(rows), "matched_not_scored": unscored, "groups": {g: len(groups[g]) for g in order},
            "small": [g for g in order if not g.startswith("(") and len(groups[g]) < SMALL], "models": models}
    (OUT / "fix_categories.json").write_text(json.dumps(data, indent=1))
    (OUT / "fix_categories.md").write_text(report(data, order))
    print((OUT / "fix_categories.md").read_text())


def report(d, order):
    L = ["# Detection confidence by FlakyFix fix category (IDoFT)", "",
         f"FlakyFix rows: {d['flakyfix_rows']} ({d['flakyfix_tests']} distinct class/method pairs). "
         f"Match: " + ", ".join(f"{k} {v}" for k, v in sorted(d["match"].items())) +
         f". Matched IDoFT flaky rows in the runs' scored set: {d['matched_idoft_rows']} "
         f"({len(d['matched_not_scored'])} more matched rows are outside it). Categories with fewer than {SMALL} tests are "
         "marked †. A test with several fix categories counts in each.", ""]
    for title, runs, note in [("IDoFT detection runs (seed 42)", IDOFT_RUNS, ""),
                              ("`_xfb` runs (mean over seeds)", XFB, " Seeds per model: " + ", ".join(
                                  f"{r} {d['models'][r]['seeds']}" for r in XFB) + ".")]:
        L += [f"## {title}", "", "Mean Platt P(flaky) / share with Platt P(flaky) ≥ 0.5; raw mean in the JSON." + note,
              "", "| Category | n | " + " | ".join(runs) + " |", "|---|---|" + "---|" * len(runs)]
        for g in order:
            n = d["groups"][g]
            if not n:
                continue
            mark = " †" if g in d["small"] else ""
            cells = [f"{d['models'][r]['mean'][g]['platt']:.3f} / {d['models'][r]['mean'][g]['platt_ge_half']:.2f}"
                     for r in runs]
            L.append(f"| {g}{mark} | {n} | " + " | ".join(cells) + " |")
        L.append("")
    return "\n".join(L)


if __name__ == "__main__":
    main()
