"""Final-report C2, step 3: the frozen cue list against FlakeBench's own category labels (the working notes;
the list is `docs/cues.md`, frozen at tag cues-v1).

On FlakeBench's flaky tests in the frozen folds, each test is tagged by `scripts/examples.py::cues` on its model
input, exactly as F5 tags it. For each mapped pair (FlakeBench label <-> cue category):
  async wait <-> sleep or wait; time <-> clock or date; unordered collections <-> hash-based or unordered iteration;
  concurrency <-> threads,
precision (tagged tests that carry the label), recall (labelled tests that carry the tag), the label's share of flaky
tests (a random tag's precision) and precision minus that share, each with a project-clustered 95% interval (the
published draws: `project_resamples`, 1,000, seed 20261013, over the arm's tests). Also the share tagged "nothing
visible in the test" per FlakeBench category, and the full count table. Shared static state and network or file I/O
have no FlakeBench counterpart; test order dependency has no cue counterpart. A28's kappa against IDoFT's root-cause
split is quoted beside.

Two arms: the tests never read while the list was extended (primary: the plan's "labels the list never saw"), and all
flaky tests. The read tests are the 74 of `results/root_cause/already_read.txt`.

The script stops unless the list and the tagger at HEAD are byte-identical to tag cues-v1.

    python scripts/cue_validation.py       # -> results/cue_validation/c2.{json,md}
"""
import importlib.util
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

OUT = ROOT / "results" / "cue_validation"
TAG = "cues-v1"
F5_PATH = "scripts/examples.py"
READ = ROOT / "results" / "root_cause" / "already_read.txt"
A28 = ROOT / "results" / "root_cause" / "root_cause.json"
PAIRS = (("async wait", "sleep or wait"), ("time", "clock or date"),
         ("unordered collections", "hash-based or unordered iteration"), ("concurrency", "threads"))
UNMAPPED_CUES = ("shared static state", "network or file I/O")
UNMAPPED_LABELS = ("test order dependency",)
ARMS = (("unread", "Not read while the list was extended (primary)"), ("all", "All flaky tests"))


def _module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- the freeze

def frozen_part(source):
    """The list and the tagger: from `CUES = [` up to `def cue_line(`."""
    return source[source.index("CUES = ["):source.index("def cue_line(")]


def check_frozen(head_source=None, tagged_source=None):
    """{tag, commit} when the list and tagger at HEAD equal those at the tag; stops otherwise."""
    git = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    commit = git("rev-parse", f"{TAG}^{{commit}}").strip()
    head = head_source if head_source is not None else (ROOT / F5_PATH).read_text(encoding="utf-8")
    tagged = tagged_source if tagged_source is not None else git("show", f"{TAG}:{F5_PATH}")
    if frozen_part(head) != frozen_part(tagged):
        raise SystemExit(f"CUES or cues() differ from tag {TAG} ({commit[:7]}): a change needs a project decision")
    return {"tag": TAG, "commit": commit}


def read_ids(path=READ):
    return {line.split("\t")[0] for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.startswith("#")}


# ---------------------------------------------------------------- statistics

def tag_matrix(texts, cues_fn, names):
    """Boolean matrix: test x cue category (`names`, "nothing visible" last), from `cues_fn(text)`."""
    T = np.zeros((len(texts), len(names)), bool)
    col = {n: j for j, n in enumerate(names)}
    for i, t in enumerate(texts):
        for name, _ in cues_fn(t):
            T[i, col[name]] = True
    return T


def ratio(num, den, w):
    d = float(np.sum(w * den))
    return None if d <= 0 else float(np.sum(w * num)) / d


def stats(T, names, labels, w):
    """{key: value} for one weight vector: per pair precision, recall, label share, precision minus share and tag share;
    per FlakeBench category the share tagged nothing visible."""
    col = {n: j for j, n in enumerate(names)}
    ones = np.ones(len(labels), bool)
    out = {}
    for lab, cue in PAIRS:
        t, l = T[:, col[cue]], labels == lab
        p, s = ratio(t & l, t, w), ratio(l, ones, w)
        out[f"{cue}|precision"] = p
        out[f"{cue}|recall"] = ratio(t & l, l, w)
        out[f"{cue}|label_share"] = s
        out[f"{cue}|precision_minus_share"] = None if p is None or s is None else p - s
        out[f"{cue}|tag_share"] = ratio(t, ones, w)
    nothing = T[:, col[names[-1]]]
    for lab in sorted(set(labels)):
        out[f"nothing|{lab}"] = ratio(nothing & (labels == lab), labels == lab, w)
    return out


def interval(point, values):
    v = np.array([np.nan if x is None else x for x in values], float)
    kept = v[~np.isnan(v)]
    lo, hi = np.quantile(kept, [0.025, 0.975]) if len(kept) else (np.nan, np.nan)
    return {"point": point, "lo": float(lo), "hi": float(hi), "dropped": int(len(v) - len(kept))}


def bootstrap(T, names, labels, groups):
    from src.eval.bootstrap import project_resamples
    n = len(labels)
    point = stats(T, names, labels, np.ones(n))
    draws = {k: [] for k in point}
    for idx in project_resamples(groups):
        w = np.bincount(idx, minlength=n).astype(float)
        for k, v in stats(T, names, labels, w).items():
            draws[k].append(v)
    return {k: interval(point[k], draws[k]) for k in point}


def counts(T, names, labels):
    """{FlakeBench category: {cue category: tests}} and the totals."""
    out = {}
    for lab in sorted(set(labels)):
        m = labels == lab
        out[lab] = {"tests": int(m.sum()), **{n: int(T[m, j].sum()) for j, n in enumerate(names)}}
    return out


# ---------------------------------------------------------------- report

def _p(s, nd=2):
    return "n/a" if s["point"] is None else f"{s['point']:.{nd}f} [{s['lo']:.{nd}f}, {s['hi']:.{nd}f}]"


def _d(s, nd=2):
    return "n/a" if s["point"] is None else f"{s['point']:+.{nd}f} [{s['lo']:+.{nd}f}, {s['hi']:+.{nd}f}]"


def paragraph(res):
    a = res["arms"]["unread"]
    s = a["stats"]
    parts = [f"{cue} against {lab}: precision {s[cue + '|precision']['point']:.2f}, recall "
             f"{s[cue + '|recall']['point']:.2f}" for lab, cue in PAIRS]
    k = res["a28_kappa"]
    lift = [s[cue + "|precision_minus_share"] for _, cue in PAIRS]
    above = all(x["lo"] > 0 for x in lift)
    lift_txt = (f"; each precision is above its label's share of flaky tests, by {min(x['point'] for x in lift):+.2f} "
                f"to {max(x['point'] for x in lift):+.2f}" + (" (every 95% interval above zero)" if above else
                                                              " (not every 95% interval above zero)"))
    return ("Cues are a fixed, deterministic list of text patterns in six categories (sleep or wait, clock or date, "
            "hash-based or unordered iteration, shared static state, threads, and network or file I/O), run over exactly "
            "the code each model reads; a test that matches none is tagged \"nothing visible in the test\". The list "
            f"(docs/cues.md, frozen at tag {res['freeze']['tag']}) was extended after reading some examples, so it is a "
            f"choice made after seeing data. On the {a['n']} FlakeBench flaky tests not among those examples, it agrees "
            "with FlakeBench's own categories as follows: " + "; ".join(parts) + lift_txt +
            ". Against IDoFT's split of root causes "
            f"(in the test itself or in another test) its agreement is at chance (Cohen's kappa {k['point']:+.3f} "
            f"[{k['lo']:+.3f}, {k['hi']:+.3f}]). We therefore use cues only to describe test code, never as the cause of "
            "a test's flakiness or as a model's reason for its score.")


def render(res):
    L = ["# C2: the cue list against FlakeBench's category labels", "",
         f"`python scripts/cue_validation.py`. The list is `docs/cues.md`, frozen at tag `{res['freeze']['tag']}` "
         f"(commit `{res['freeze']['commit'][:7]}`); this run checked that the list and the tagger are unchanged. "
         "FlakeBench's flaky tests in the frozen folds, each tagged on its model input. Precision: the share of tests "
         "carrying the cue that carry the mapped label; recall: the share of tests carrying the label that carry the "
         "cue; label share: the label's share of the arm's flaky tests, which a tag assigned at random would reach as "
         "precision. Intervals: 95%, 1,000 project resamples (seed 20261013) over the arm's tests.", "",
         "The primary arm leaves out the flaky tests among the 74 examples read while the list was extended; the second "
         "arm is every flaky test.", ""]
    for arm, title in ARMS:
        a = res["arms"][arm]
        s = a["stats"]
        L += [f"## {title} (n = {a['n']}, {a['projects']} projects)", "",
              "| FlakeBench label | Cue category | Labelled | Tagged | Both | Precision [95% CI] | Recall [95% CI] | "
              "Label share | Precision minus label share |", "|---|---|---|---|---|---|---|---|---|"]
        for lab, cue in PAIRS:
            c = a["counts"][lab]
            tagged = sum(a["counts"][x][cue] for x in a["counts"])
            L.append(f"| {lab} | {cue} | {c['tests']} | {tagged} | {c[cue]} | {_p(s[cue + '|precision'])} | "
                     f"{_p(s[cue + '|recall'])} | {s[cue + '|label_share']['point']:.2f} | "
                     f"{_d(s[cue + '|precision_minus_share'])} |")
        L += ["", "Share tagged \"nothing visible in the test\", per FlakeBench category:", "",
              "| FlakeBench label | Tests | Nothing visible [95% CI] |", "|---|---|---|"]
        for lab in sorted(a["counts"]):
            L.append(f"| {lab} | {a['counts'][lab]['tests']} | {_p(s['nothing|' + lab])} |")
        L += ["", "Tests per FlakeBench category carrying each cue (a test can carry several):", "",
              "| FlakeBench label | Tests | " + " | ".join(res["names"]) + " |",
              "|---|---|" + "---|" * len(res["names"])]
        for lab in sorted(a["counts"]):
            c = a["counts"][lab]
            L.append(f"| {lab} | {c['tests']} | " + " | ".join(str(c[n]) for n in res["names"]) + " |")
        L.append("")
    k = res["a28_kappa"]
    L += ["## Beside it", "",
          f"- Unmapped cue categories (no FlakeBench counterpart): {', '.join(UNMAPPED_CUES)}. Unmapped FlakeBench "
          f"category (no cue counterpart): {', '.join(UNMAPPED_LABELS)}. Their counts are in the tables above.",
          f"- Agreement with IDoFT's root-cause split (A28, {res['a28_n']:,} IDoFT tests, \"nothing visible\" against "
          f"\"cause in another test\"): Cohen's kappa {k['point']:+.3f} [{k['lo']:+.3f}, {k['hi']:+.3f}].",
          f"- Flaky tests among the read examples: {res['n_read_flaky']} of {res['arms']['all']['n']}.", "",
          "## Paragraph for the final report's method section", "", res["paragraph"], ""]
    return "\n".join(L)


def main(out=OUT):
    freeze = check_frozen()
    F5 = _module("examples")
    from src.data.folds import load_folds, project_key
    from src.data.inputs import model_input
    from src.pipeline import LOADERS
    fold_of = load_folds("flakebench")["fold_of"]
    recs = [r for r in LOADERS["flakebench"]() if r["test_id"] in fold_of and r["label_binary"] == 1]
    recs.sort(key=lambda r: r["test_id"])
    names = [c for c, _ in F5.CUES] + [F5.NOTHING]
    T = tag_matrix([str(model_input(r)) for r in recs], F5.cues, names)
    labels = np.array([r["category"] for r in recs])
    groups = np.array([project_key(r["project"]) for r in recs])
    read = read_ids()
    unread = np.array([r["test_id"] not in read for r in recs])
    if len(read) != 74:
        raise SystemExit(f"{READ} lists {len(read)} tests, not 74")
    arms = {}
    for arm, m in (("unread", unread), ("all", np.ones(len(recs), bool))):
        arms[arm] = {"n": int(m.sum()), "projects": len(set(groups[m].tolist())),
                     "labels": dict(Counter(labels[m].tolist())), "counts": counts(T[m], names, labels[m]),
                     "stats": bootstrap(T[m], names, labels[m], groups[m])}
    a28 = json.loads(A28.read_text(encoding="utf-8"))["agreement"]
    res = {"freeze": freeze, "names": names, "pairs": PAIRS, "n_read_flaky": int((~unread).sum()),
           "arms": arms, "a28_kappa": a28["kappa"], "a28_n": a28["n"]}
    res["paragraph"] = paragraph(res)
    out.mkdir(parents=True, exist_ok=True)
    (out / "cue_validation.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    (out / "cue_validation.md").write_text(render(res), encoding="utf-8")
    return res


if __name__ == "__main__":
    r = main()
    print(r["paragraph"])
