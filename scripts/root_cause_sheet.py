"""The first step of the root-cause analysis: a blind labelling sheet (project decision, 2026-11-01).

A fresh sample of 60 IDoFT flaky tests from the frozen folds, probability-proportional to project size, for a blind
hand label "cue visible / nothing visible" from the model input alone.
  Pool: IDoFT flaky tests in the frozen folds, minus
    - the 74 tests already read by hand for the worked examples (`already_read.txt`; 17 of them are IDoFT tests), and
    - the worked examples' exclusions (`scripts/examples.py::excluded`): tests whose own name `model_input` could not
      remove, and tests whose model input also appears with the other label in some dataset.
  Draw: systematic PPS over projects (sorted by name, one random start, step = pool size / 60); a project hit h times
  gives h tests drawn uniformly within it. Each test's inclusion probability is 60 / pool size (self-weighting), and
  the sample's project mix follows the pool's.
  Sheet: test id, the model input as the models read it (canonical layout, comments removed, the test's own name
  replaced by `testMethod`; not cut to 30 lines), and an empty `label` column. Rows in a random order; no cue
  pattern output, labels, categories, projects or scores. `sheet.md` is the same sheet for reading.
The second step (`root_cause.py`: agreement with `CUES`, Cohen's kappa, and the confidence comparison) uses this
script's pool. The sheet and its sample are not shipped.
    python scripts/root_cause_sheet.py         # -> results/root_cause/{sheet.csv,sheet.md,sample.json}
"""
import csv
import importlib.util
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data.folds import load_folds
from src.data.inputs import model_input
from src.pipeline import LOADERS

OUT = ROOT / "results" / "root_cause"
SEED = 20261102
N = 60
LABELS = ("cue visible", "nothing visible")
COLUMNS = ("test_id", "code", "label")


def _module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def already_read(path=OUT / "already_read.txt"):
    return {line.split("\t")[0] for line in path.read_text(encoding="utf-8").splitlines() if line and line[0] != "#"}


def pool(examples, read):
    """(recs {test_id: record} of the eligible tests, {reason: count} left out)."""
    keep = set(load_folds("idoft")["fold_of"])
    fb = {r["test_id"]: r for r in LOADERS["flakebench"]()}
    idoft = {r["test_id"]: r for r in LOADERS["idoft"]()}
    rf = {r["test_id"]: r for r in LOADERS["reproflake"]()}
    out = examples.excluded({"flakebench": fb, "idoft": idoft, "reproflake": rf},
                            {"flakebench": {t: r["label_binary"] for t, r in fb.items()},
                             "idoft": {t: r["label_binary"] for t, r in idoft.items()},
                             "reproflake": {t: r["category"] for t, r in rf.items()}})
    flaky = sorted(t for t, r in idoft.items() if t in keep and int(r["label_binary"]) == 1)
    left = Counter({"already read": 0, "name not removed": 0, "code also appears with the other label": 0})
    recs = {}
    for t in flaky:
        if t in read:
            left["already read"] += 1
        elif t in out:
            left[out[t]] += 1
        else:
            recs[t] = idoft[t]
    return recs, {"flaky in the frozen folds": len(flaky), **dict(left), "eligible": len(recs)}


def pps_draw(project_of, n, rng):
    """`n` test ids by systematic PPS over projects (sorted by name), then uniformly within each project hit."""
    by = defaultdict(list)
    for t in sorted(project_of):
        by[project_of[t]].append(t)
    projects = sorted(by)
    total = sum(len(by[p]) for p in projects)
    step = total / n
    points = rng.uniform(0, step) + step * np.arange(n)
    edges = np.cumsum([len(by[p]) for p in projects])
    hits = Counter(projects[i] for i in np.searchsorted(edges, points, side="right"))
    ids = []
    for p in projects:
        if hits[p]:
            ids += [by[p][i] for i in rng.choice(len(by[p]), hits[p], replace=False)]
    return sorted(ids), dict(hits)


def write_sheet(rows, out):
    with open(out / "sheet.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(COLUMNS)
        w.writerows([r["test_id"], r["code"], ""] for r in rows)
    L = ["# Root-cause labelling sheet", "",
         f"{len(rows)} IDoFT flaky tests. For each, read the code and write one label in `sheet.csv`'s `label` column: "
         f"\"{LABELS[0]}\" when something in this code could make the test flaky, \"{LABELS[1]}\" when nothing in it "
         "does (the cause would have to be elsewhere). The code is what the models read: canonical layout, comments "
         "removed, the test's own name replaced by `testMethod`. Rows are in a random order.", ""]
    for i, r in enumerate(rows, 1):
        L += [f"## {i}. {r['test_id']}", "", "```java", r["code"], "```", ""]
    (out / "sheet.md").write_text("\n".join(L), encoding="utf-8")


def main(out=OUT):
    examples = _module("examples")
    recs, counts = pool(examples, already_read(out / "already_read.txt"))
    rng = np.random.default_rng(SEED)
    ids, hits = pps_draw({t: r["project"] for t, r in recs.items()}, N, rng)
    order = [ids[i] for i in rng.permutation(len(ids))]
    rows = [{"test_id": t, "code": str(model_input(recs[t]))} for t in order]
    fold_of = load_folds("idoft")["fold_of"]
    sample = {"seed": SEED, "n": N, "pool": counts, "inclusion_probability": N / counts["eligible"],
              "projects_in_pool": len({r["project"] for r in recs.values()}), "projects_hit": hits,
              "tests": [{"test_id": t, "project": recs[t]["project"], "fold": int(fold_of[t])} for t in ids],
              "labels": list(LABELS)}
    out.mkdir(parents=True, exist_ok=True)
    write_sheet(rows, out)
    (out / "sample.json").write_text(json.dumps(sample, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(counts), f"{len(hits)} projects hit, max {max(hits.values())}")


if __name__ == "__main__":
    main()
