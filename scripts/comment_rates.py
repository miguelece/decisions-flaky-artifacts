"""Comment rates by class on raw code (comments exist only there).

IDoFT: share of tests with any comment, a line comment, a (non-Javadoc) block comment and a Javadoc
comment, by class, over all 3,813 tests and within the fixed-twin pairs (`idoft_twins`, project_key
basis: 571 pairs), plus how each pair changes between the flaky test and its fix. Also on the 3,693 tests
the frozen folds keep, for reference. FlakeBench: the same rates by class and by category, over all
8,574 rows and the 8,542 non-empty ones, labelled as a confound only:
the Javadoc comparison does not run on FlakeBench. Rates carry 95% project-cluster intervals (1,000 resamples).

Comments are found by `src/data/java.py::find_comments`, the scanner `strip_comments` uses. The
comments-kept model input is `model_input(record, keep_comments=True)`.

    python scripts/comment_rates.py
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data.datasets import load_flakebench, load_idoft
from src.data.folds import idoft_twins, load_folds, project_key
from src.data.inputs import model_input
from src.data.java import find_comments
from src.eval.bootstrap import cluster_bootstrap

KINDS = ("any", "line", "block", "javadoc")
OUT = ROOT / "results" / "comment_rates"


def flags(src):
    kinds = {k for k, _, _ in find_comments(src)}
    return {"any": bool(kinds), "line": "line" in kinds, "block": "block" in kinds, "javadoc": "javadoc" in kinds}


def rates(records, label):
    """One row per kind: rate with a project-cluster interval."""
    f = {k: np.array([flags(r["raw_code"])[k] for r in records], float) for k in KINDS}
    groups = np.array([project_key(r["project"]) for r in records])
    row = {"set": label, "tests": len(records), "projects": len(set(groups))}
    for k in KINDS:
        b = cluster_bootstrap(lambda idx, v=f[k]: float(v[idx].mean()), groups)
        row[k] = float(f[k].mean())
        row[f"{k}_n"] = int(f[k].sum())
        row[f"{k}_ci"] = [b["lo"], b["hi"]]
    return row


def by_class(records, dataset, subset):
    rows = []
    for label, name in ((1, "flaky"), (0, "non-flaky")):
        rows.append({"dataset": dataset, "subset": subset, "class": name,
                     **rates([r for r in records if r["label_binary"] == label], name)})
    return rows


def twin_pairs(records):
    by_id = {r["test_id"]: r for r in records}
    pairs = idoft_twins(records)
    out = {"pairs": len(pairs)}
    for k in KINDS:
        a = np.array([flags(by_id[f]["raw_code"])[k] for f, _ in pairs])
        b = np.array([flags(by_id[n]["raw_code"])[k] for _, n in pairs])
        out[k] = {"flaky": float(a.mean()), "fixed": float(b.mean()), "both": int((a & b).sum()),
                  "flaky_only": int((a & ~b).sum()), "fixed_only": int((~a & b).sum()),
                  "neither": int((~a & ~b).sum())}
    same_code = sum(by_id[f]["raw_code"] == by_id[n]["raw_code"] for f, n in pairs)
    same_comments = sum([by_id[f]["raw_code"][s:e] for _, s, e in find_comments(by_id[f]["raw_code"])] ==
                        [by_id[n]["raw_code"][s:e] for _, s, e in find_comments(by_id[n]["raw_code"])]
                        for f, n in pairs)
    out["identical_raw_code"] = int(same_code)
    out["identical_comment_texts"] = int(same_comments)
    return out


def main():
    idoft = load_idoft()
    fb = load_flakebench()
    kept_ids = set(load_folds("idoft")["fold_of"])
    fb_nonempty = [r for r in fb if model_input(r)]

    rows = by_class(idoft, "idoft", "all 3,813")
    rows += by_class([r for r in idoft if r["test_id"] in kept_ids], "idoft", "fold files (3,693 kept)")
    rows += by_class(fb, "flakebench (confound only)", "all 8,574")
    rows += by_class(fb_nonempty, "flakebench (confound only)", "8,542 non-empty")
    fb_cat = []
    for cat in sorted({r["category"] for r in fb_nonempty}):
        sub = [r for r in fb_nonempty if r["category"] == cat]
        fb_cat.append({"category": cat, **rates(sub, cat)})
    twins = twin_pairs(idoft)

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "comment_rates.json").write_text(json.dumps(
        {"by_class": rows, "flakebench_by_category": fb_cat, "idoft_twins": twins,
         "definition": "raw_code; find_comments kinds; block excludes Javadoc; any = at least one comment"},
        indent=1) + "\n", encoding="utf-8")
    with open(OUT / "comment_rates.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["dataset", "subset", "class", "tests", "projects"] +
                   [f"{k}{s}" for k in KINDS for s in ("", "_lo", "_hi")])
        for r in rows:
            w.writerow([r["dataset"], r["subset"], r["class"], r["tests"], r["projects"]] +
                       [f"{v:.4f}" for k in KINDS for v in (r[k], *r[f"{k}_ci"])])

    for r in rows:
        print(f"{r['dataset'][:10]:10} {r['subset'][:24]:24} {r['class']:9} {r['tests']:5} " +
              " ".join(f"{k} {r[k]:.3f} [{r[k + '_ci'][0]:.3f},{r[k + '_ci'][1]:.3f}]" for k in KINDS))
    for c in fb_cat:
        print(f"FB {c['category']:28} {c['tests']:5} any {c['any']:.3f}")
    print(json.dumps(twins, indent=1))


if __name__ == "__main__":
    main()
