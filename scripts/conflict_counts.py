"""Follow-up, local counts L1-L4 (the project decisions of 2026-11-24). CPU only, from the
datasets, the frozen folds and saved outputs; no model score is read.

L1  FlakeBench's doubtful sets on the scored (frozen-fold) tests, as A25 builds them (`label_noise.noise_sets`):
    `idoft_flaky` (126: non-flaky here, flaky in IDoFT), `both_label` (47 pairs, 94 tests: the same model input with
    both labels), `reproflake` (65: the same model input as a frozen ReproFlake test). Their exact overlaps, the union
    (189) and its flaky tests. The 15 "flaky in ReproFlake, non-flaky in FlakeBench" as F1 counts them (ReproFlake
    tests, all rows, whose every FlakeBench copy is non-flaky), the FlakeBench tests behind them on the scored set,
    and how many of those are among the 126.
L2  Tests and flaky tests left on the scored FlakeBench set under three options: (a) drop the 47 pairs; (b) drop every
    conflicting test (the pairs, the 126 and the 15's FlakeBench tests); (c) "flaky wins": each pair merged into one
    flaky test, the 126 and the 15's tests relabelled flaky. IDoFT's scored set after dropping its 44 identical-code
    pairs (F1's both-label pairs) and its scored flaky tests with an empty method body, and their overlap.
L3  Category counts in each training portion (test fold and validation set excluded, as A16 and F4 count them) and
    each validation set, FlakeBench (flaky tests, five categories) and ReproFlake (four-way); categories missing from
    a validation set.
L4  The cue list's stated origin: what `scripts/examples.py` says about where its six categories come from, and
    the pattern table (`docs/cues.md`, frozen at `cues-v1`).

The script stops unless every set has its published size (A25's docstring and the plan; F1's counts in
the unpublished problem counts) and the L3 counts equal A16's and F4's saved ones.

    python scripts/conflict_counts.py      # -> results/label_conflicts/l1_l4.{json,md}
"""
import importlib.util
import json
import re
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data.datasets import load_flakebench, load_idoft, load_reproflake
from src.data.folds import load_folds
from src.data.inputs import model_input

OUT = ROOT / "results" / "label_conflicts"
F1_COUNTS = ROOT / "results" / "unpublished" / "problem_counts.json"
A16_JSON = ROOT / "results" / "category_baselines" / "category_baselines.json"
F4_JSON = ROOT / "results" / "per_category" / "per_category.json"
CUES_DOC = ROOT / "docs" / "cues.md"
F5 = "scripts/examples.py"
# Published sizes the sets must have (A25's docstring; the plan §3; F1's counts)
EXPECT = {"idoft_flaky": 126, "both_label": 94, "both_label_pairs": 47, "reproflake": 65, "union": 189,
          "rf15": 15, "idoft_pairs": 44, "idoft_empty_flaky_scored": 4}
SETS = ("idoft_flaky", "both_label", "reproflake")
CITATION = re.compile(r"et al\.|doi\.org|arxiv|\b(ICSE|FSE|ISSTA|ASE|ICST|MSR|TOSEM|TSE)\b|\[[A-Z][A-Za-z]+\d{2,4}\]",
                      re.I)                          # a paper or venue reference; `parents[1]` is not one
BARRED = ("issue", "T4", "A22",
          "review", "Review", "P6", "lesson", "Lesson", "pass_")


def _module(name):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- L1, L2 (pure functions on ids and labels)

def overlaps(sets):
    """Exact Venn regions of the named sets: {"a only": n, "a & b only": n, ..., "all": n}."""
    names = list(sets)
    every = set().union(*sets.values())
    out = {}
    for t in every:
        inside = tuple(n for n in names if t in sets[n])
        key = "all" if len(inside) == len(names) else (" & ".join(inside) + " only")
        out[key] = out.get(key, 0) + 1
    return dict(sorted(out.items()))


def pairwise(sets):
    return {f"{a} & {b}": len(sets[a] & sets[b]) for a, b in combinations(sets, 2)}


def options(labels, pairs, relabel):
    """L2 on {test: 0/1}: (a) drop the pairs; (b) drop pairs and `relabel`; (c) merge each pair into one flaky test
    and relabel `relabel` flaky. `pairs` is a list of test-id groups with both labels."""
    in_pair = {t for g in pairs for t in g}
    n, k = len(labels), sum(labels.values())
    a = {t: v for t, v in labels.items() if t not in in_pair}
    b = {t: v for t, v in a.items() if t not in relabel}
    c = dict(labels)
    for g in pairs:
        keep = sorted(g)[0]
        for t in g:
            c.pop(t)
        c[keep] = 1
    for t in relabel:
        if t in c:
            c[t] = 1
    tally = lambda d: {"tests": len(d), "flaky": int(sum(d.values())), "removed": n - len(d),
                       "flaky_change": int(sum(d.values())) - k}
    return {"all": {"tests": n, "flaky": int(k)}, "drop_pairs": tally(a), "drop_conflicts": tally(b),
            "flaky_wins": tally(c)}


def both_label_pairs(records, texts):
    """Groups of test ids with the same non-empty text and both labels (F1's rule)."""
    g = defaultdict(list)
    for r in records:
        if texts[r["test_id"]]:
            g[texts[r["test_id"]]].append(r["test_id"])
    lab = {r["test_id"]: int(r["label_binary"]) for r in records}
    return sorted(sorted(v) for v in g.values() if len({lab[t] for t in v}) == 2)


def rf_nonflaky_fb(rf, fb, texts):
    """F1's 15: ReproFlake tests (all rows) whose every FlakeBench copy is non-flaky; and the FlakeBench test ids
    behind them."""
    index = defaultdict(list)
    for r in fb:
        if texts[r["test_id"]]:
            index[texts[r["test_id"]]].append(r)
    rf_ids, fb_ids = [], set()
    for r in rf:
        copies = index.get(texts[r["test_id"]], []) if texts[r["test_id"]] else []
        if copies and {int(c["label_binary"]) for c in copies} == {0}:
            rf_ids.append(r["test_id"])
            fb_ids |= {c["test_id"] for c in copies}
    return sorted(rf_ids), fb_ids


def l1_l2(A25, F1):
    fb, idoft, rf = load_flakebench(), load_idoft(), load_reproflake()
    texts = {r["test_id"]: str(model_input(r)) for r in fb + idoft + rf}
    scored = set(load_folds("flakebench")["fold_of"])
    lab = {r["test_id"]: int(r["label_binary"]) for r in fb if r["test_id"] in scored}
    sets = A25.noise_sets()
    union = set().union(*sets.values())
    pairs = [g for g in both_label_pairs([r for r in fb if r["test_id"] in scored], texts)]
    rf15, rf15_fb = rf_nonflaky_fb(rf, fb, texts)
    rf15_scored = rf15_fb & scored
    conflicts = sets["idoft_flaky"] | rf15_scored
    l1 = {"sizes": {s: len(v) for s, v in sets.items()}, "both_label_pairs": len(pairs),
          "pairwise": pairwise(sets), "regions": overlaps(sets), "union": len(union),
          "union_flaky": sum(lab[t] for t in union), "union_nonflaky": sum(1 - lab[t] for t in union),
          "flaky_by_set": {s: sum(lab[t] for t in v) for s, v in sets.items()},
          "rf15": {"reproflake_tests": len(rf15), "flakebench_tests_all_rows": len(rf15_fb),
                   "flakebench_tests_scored": len(rf15_scored),
                   "scored_in_reproflake_set": len(rf15_scored & sets["reproflake"]),
                   "scored_nonflaky_in_reproflake_set": sum(1 - lab[t] for t in sets["reproflake"]),
                   "among_the_126": len(rf15_scored & sets["idoft_flaky"]),
                   "in_both_label_pairs": len(rf15_scored & sets["both_label"])}}
    fb_opts = options(lab, pairs, conflicts)
    fb_opts["relabelled_or_dropped"] = {"idoft_flaky_or_rf15": len(conflicts),
                                        "of_them_in_pairs": len(conflicts & sets["both_label"])}

    idoft_scored = set(load_folds("idoft")["fold_of"])
    ilab = {r["test_id"]: int(r["label_binary"]) for r in idoft if r["test_id"] in idoft_scored}
    ipairs = both_label_pairs(idoft, texts)
    in_ipair = {t for g in ipairs for t in g}
    empty_flaky = {r["test_id"] for r in idoft if r["label_binary"] and F1.body(r["raw_code"])[1]}
    pair_scored, empty_scored = in_ipair & idoft_scored, empty_flaky & idoft_scored
    left = {t: v for t, v in ilab.items() if t not in pair_scored | empty_scored}
    idoft_out = {"scored": {"tests": len(ilab), "flaky": sum(ilab.values())},
                 "pairs_all_rows": len(ipairs), "pair_tests_all_rows": len(in_ipair),
                 "pair_tests_scored": len(pair_scored), "pair_tests_scored_flaky": sum(ilab[t] for t in pair_scored),
                 "empty_body_flaky_all_rows": len(empty_flaky), "empty_body_flaky_scored": len(empty_scored),
                 "overlap": len(pair_scored & empty_scored),
                 "after": {"tests": len(left), "flaky": sum(left.values())}}
    return l1, {"flakebench": fb_opts, "idoft": idoft_out}, sets, pairs


# ---------------------------------------------------------------- L3

def l3(F4, T7):
    out = {}
    fbp, _, _ = F4.flakebench_panel()
    rfp, _ = F4.reproflake_panel(T7)
    for panel in (fbp, rfp):
        cats = [panel.labels[c] for c in panel.cats]
        folds = sorted(panel.train_counts)
        tr = {str(k): dict(zip(cats, map(int, panel.train_counts[k]))) for k in folds}
        va = {str(k): dict(zip(cats, map(int, panel.val_counts[k]))) for k in folds}
        missing = {str(k): [c for c in cats if va[str(k)][c] == 0] for k in folds}
        out[panel.name] = {"categories": cats, "train": tr, "validation": va, "missing_from_validation": missing,
                           "missing_from_training": {str(k): [c for c in cats if tr[str(k)][c] == 0] for k in folds}}
    return out


# ---------------------------------------------------------------- L4

def l4(f5_source, cues_doc):
    """The cue list's stated origin, read from the script and the doc, and the doc's pattern table. The script's own
    comment on the list is not quoted (it names an internal task); what it says is in `origin`."""
    head = f5_source[:f5_source.index("def cues(")]
    table = [ln for ln in cues_doc.splitlines() if ln.startswith("| ")]
    cites_paper = bool(re.search(CITATION, head))
    notes = [ln for ln in head.splitlines() if "CUES = [" in ln and "#" in ln]
    return {"comment_on_origin": bool(notes) and "hand read of 74 tests" in notes[0],
            "cites_a_published_source": cites_paper,
            "origin": ["the six categories are the ones the plan lists for the worked examples "
                       "(the working notes)",
                       "the patterns were broadened after a hand read of 74 tests (the working notes)",
                       "the list is frozen at tag cues-v1 (commit 5735451) and listed as a choice made after seeing "
                       "data (A21 row 10; docs/cues.md)"],
            "table": table}


# ---------------------------------------------------------------- checks, render, main

def checks(l1, l2, l3_out, f1_counts, a16, f4):
    bad = []
    got = {**l1["sizes"], "both_label_pairs": l1["both_label_pairs"], "union": l1["union"],
           "rf15": l1["rf15"]["reproflake_tests"], "idoft_pairs": l2["idoft"]["pairs_all_rows"],
           "idoft_empty_flaky_scored": l2["idoft"]["empty_body_flaky_scored"]}
    bad += [f"{k}: {got[k]} != {v}" for k, v in EXPECT.items() if got[k] != v]
    c = f1_counts["counts"]
    for k, mine in (("B.both_label_pairs", l1["both_label_pairs"]), ("B.reproflake_flaky_fb_nonflaky",
                    l1["rf15"]["reproflake_tests"]), ("C.both_label_pairs", l2["idoft"]["pairs_all_rows"]),
                    ("C.empty_body_flaky", l2["idoft"]["empty_body_flaky_all_rows"])):
        if c[k] != mine:
            bad.append(f"F1 {k}: {c[k]} != {mine}")
    fb = l3_out["FlakeBench"]
    for k, n in a16["train_flaky_per_fold"].items():
        if sum(fb["train"][k].values()) != n:
            bad.append(f"A16 fold {k}: {n} != {sum(fb['train'][k].values())}")
    for name, key in (("FlakeBench", "FlakeBench"), ("ReproFlake", "ReproFlake")):
        facts = f4["datasets"][key]["facts"]
        for cat, f in facts.items():
            if cat not in l3_out[name]["categories"]:
                continue
            for k in l3_out[name]["train"]:
                if f["train_per_fold"][k] != l3_out[name]["train"][k][cat] or \
                        f["val_per_fold"][k] != l3_out[name]["validation"][k][cat]:
                    bad.append(f"F4 {name} {cat} fold {k}")
    if l2["flakebench"]["drop_pairs"]["flaky_change"] != -l1["both_label_pairs"]:
        bad.append("each pair holds exactly one flaky test")
    return bad


def render(r):
    l1, l2, l3_out, l4_out = r["l1"], r["l2"], r["l3"], r["l4"]
    fb, idf = l2["flakebench"], l2["idoft"]
    L = ["# Follow-up: counts L1-L4", "",
         "Generated by `python scripts/conflict_counts.py` from the datasets, the frozen folds and saved outputs "
         "(the project decisions of 2026-11-24). Scored = the tests in the frozen folds.", "",
         "## L1. FlakeBench's doubtful sets (scored tests)", "",
         "| Set | Tests | Flaky |", "|---|---|---|"]
    names = {"idoft_flaky": "non-flaky here, flaky in IDoFT", "both_label": "same code with both labels (47 pairs)",
             "reproflake": "same code as a ReproFlake test"}
    for s in SETS:
        L.append(f"| {names[s]} | {l1['sizes'][s]} | {l1['flaky_by_set'][s]} |")
    short = {"idoft_flaky": "IDoFT-flaky", "both_label": "both-label", "reproflake": "ReproFlake"}
    pretty = lambda k: " & ".join(short.get(p, p) for p in k.split(" & "))
    L += [f"| union | {l1['union']} | {l1['union_flaky']} |", "",
          "Pairwise overlaps: " + "; ".join(f"{pretty(k)} {v}" for k, v in l1["pairwise"].items()) + ".", "",
          "Exact regions: " + "; ".join(f"{pretty(k.removesuffix(' only'))}{' only' if k.endswith(' only') else ''} {v}"
                                        for k, v in l1["regions"].items()) + ".", ""]
    q = l1["rf15"]
    L += [f"**The 15.** {q['reproflake_tests']} ReproFlake tests (all rows) have only non-flaky FlakeBench copies; "
          f"behind them are {q['flakebench_tests_all_rows']} FlakeBench tests, {q['flakebench_tests_scored']} of them "
          f"scored. On the scored set, {q['scored_in_reproflake_set']} of those are in the ReproFlake set (which "
          f"holds {q['scored_nonflaky_in_reproflake_set']} non-flaky tests in all, as it matches only frozen "
          f"ReproFlake tests); {q['among_the_126']} are among the 126 and {q['in_both_label_pairs']} in a both-label "
          "pair.", "",
          "## L2. What is left under each option", "",
          "| FlakeBench option | Tests | Flaky | Removed | Flaky change |", "|---|---|---|---|---|",
          f"| all scored tests | {fb['all']['tests']} | {fb['all']['flaky']} | 0 | 0 |"]
    for k, label in (("drop_pairs", "drop the 47 pairs"), ("drop_conflicts", "drop every conflicting test"),
                     ("flaky_wins", "flaky wins (pairs merged as flaky; the 126 and the 15 relabelled)")):
        o = fb[k]
        L.append(f"| {label} | {o['tests']} | {o['flaky']} | {o['removed']} | {o['flaky_change']:+d} |")
    rel = fb["relabelled_or_dropped"]
    L += ["", f"The 126 and the 15's scored tests together are {rel['idoft_flaky_or_rf15']} tests, "
              f"{rel['of_them_in_pairs']} of them also in a pair.", "",
          f"**IDoFT.** Scored: {idf['scored']['tests']} tests, {idf['scored']['flaky']} flaky. Its "
          f"{idf['pairs_all_rows']} identical-code pairs with both labels hold {idf['pair_tests_all_rows']} tests, "
          f"{idf['pair_tests_scored']} of them scored ({idf['pair_tests_scored_flaky']} flaky); "
          f"{idf['empty_body_flaky_scored']} scored flaky tests have an empty method body "
          f"({idf['empty_body_flaky_all_rows']} in all rows). Overlap between the two groups: {idf['overlap']}. "
          f"After dropping both: {idf['after']['tests']} tests, {idf['after']['flaky']} flaky.", "",
          "## L3. Category counts per fold (training portion; validation set)", ""]
    for name, d in l3_out.items():
        L += [f"**{name}.**", "", "| Category | " + " | ".join(f"fold {k} train / val" for k in d["train"]) + " |",
              "|---|" + "---|" * len(d["train"])]
        for c in d["categories"]:
            L.append(f"| {c} | " + " | ".join(f"{d['train'][k][c]} / {d['validation'][k][c]}" for k in d["train"]) + " |")
        miss = {k: v for k, v in d["missing_from_validation"].items() if v}
        L += ["", "Missing from a validation set: " + ("; ".join(f"fold {k}: {', '.join(v)}" for k, v in miss.items())
                                                       if miss else "none") + ".", ""]
    L += ["## L4. Where the cue list comes from", "",
          f"`{F5}` cites no published source for its categories"
          + ("." if not l4_out["cites_a_published_source"] else " (a citation-like string was found; read it).")
          + (" Its one comment on the list says it was broadened after a hand read of 74 tests."
             if l4_out["comment_on_origin"] else " It has no comment on where the list comes from."), ""]
    L += [f"- {o}." for o in l4_out["origin"]] + ["", "The pattern table (`docs/cues.md`):", ""] + l4_out["table"] + [""]
    return "\n".join(L)


def main(out=OUT):
    A25, F1, F4 = (_module(n) for n in ("label_noise", "f1_issues", "per_category"))
    T7 = _module("reproflake_scores")
    l1, l2, sets, pairs = l1_l2(A25, F1)
    l3_out = l3(F4, T7)
    l4_out = l4((ROOT / F5).read_text(encoding="utf-8"), CUES_DOC.read_text(encoding="utf-8"))
    bad = checks(l1, l2, l3_out, json.loads(F1_COUNTS.read_text(encoding="utf-8")),
                 json.loads(A16_JSON.read_text(encoding="utf-8")), json.loads(F4_JSON.read_text(encoding="utf-8")))
    if bad:
        raise SystemExit(f"L1-L4: checks failed: {bad}")
    r = {"l1": l1, "l2": l2, "l3": l3_out, "l4": l4_out}
    md, js = render(r), json.dumps(r, indent=1, ensure_ascii=False) + "\n"
    barred_found = [w for w in BARRED if w in md + js]
    if barred_found:
        raise SystemExit(f"L1-L4: barred words in the shared output: {barred_found}")
    out.mkdir(parents=True, exist_ok=True)
    (out / "conflict_counts.json").write_text(js, encoding="utf-8")
    (out / "conflict_counts.md").write_text(md, encoding="utf-8")
    return r


if __name__ == "__main__":
    main()
