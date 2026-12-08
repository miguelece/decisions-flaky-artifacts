"""Write-up A33: where FlakyFix's fix-category labels come from, and the category mix of the tests E9 scored against
the ones it could not (the working notes).

Label origin (read, nothing in the package run):
* the package's ReadMe.md describes an "Automated tool for labelling dataset with flaky test fix categories";
* `Code/Automated_labelling_tool.py:43-116` assigns labels by keyword and regular-expression rules over the diff
  between a test's flaky and fixed versions, `misc` when no rule fires (a test can get several);
* the paper (Fatima, Hemmati, Briand, arXiv:2307.00012v4, Section II-A and III-D1): two researchers labelled 100
  random tests by hand (Cohen's kappa 0.65, disagreements resolved by discussion), the heuristics labelled the other
  462, and on a separate random 200 tests the tool agreed with manual labels on 98.5% (3 tests got extra categories
  besides the right one). Neither the paper nor the package says which of the 562 released labels are the hand ones.
Categories: the paper's Table II names 13, Miscellaneous included; the tool's rules can also emit `sleep` (and
`no_change`), which the table does not name. The labels this script finds are counted against both lists.

Matched against not matched: every one of FlakyFix's 562 rows (`Results/IdoFT_dataset_filtered.csv`) is classed with
E9's own rule (`fix_categories.py::mapping`): matched to a test E9 scored, matched only to IDoFT rows outside the
scored set, or without an IDoFT flaky row. Per category: rows and share in "scored" against the rest, Fisher's exact
test, Holm over the categories. A row counts once per category it carries. The script stops unless its classes
reproduce E9's saved match counts and its scored tests are exactly `results/fix_categories/mapping.csv`'s.

    python scripts/flakyfix_labels.py      # -> results/flakyfix_labels/a33.{json,md}
"""
import csv
import importlib.util
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd
from scipy.stats import fisher_exact

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

OUT = ROOT / "results" / "flakyfix_labels"
E9_OUT = ROOT / "results" / "fix_categories"
TOOL = "Code/Automated_labelling_tool.py"
ALPHA = 0.05
# The paper's Table II (arXiv:2307.00012v4), in the label spelling the package uses.
PAPER_CATEGORIES = ("change_assertion", "change_condition", "reset_variable", "reorder_data", "change_data_structure",
                    "handle_exceptions", "misc", "change_data_format", "reorder_parameters", "call_static_method",
                    "string_matching", "change_timezone", "set_timeout")
GROUPS = ("scored", "outside the scored set", "no IDoFT flaky row")


def _module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def tool_categories(source):
    """Every label the labeller's rules can emit, read from its source text (`label += '<name>'`, and the fallback).
    Comments are dropped first: line 88 holds a commented-out `expand_select`."""
    code = "\n".join(line.split("#")[0] for line in source.splitlines())
    names = set(re.findall(r"label \+= '([a-z_]+)'", code))
    names |= set(re.findall(r"label = '([a-z_]+)'", code))
    return sorted(names)


def classify(ff, flaky, snap, categories):
    """E9's rule per FlakyFix row: [(class, method, categories, kind, [test_id hits])]."""
    out = []
    for c, m, labels in zip(ff["class_name"], ff["test_name"], ff["Auto_labels"]):
        cands, projects = flaky.get((c, m), []), snap.get((c, m), set())
        hit = [(p, t) for p, t in cands if p in projects]
        kind = "project"
        if not hit and cands and len({p for p, _ in cands}) == 1:
            hit, kind = cands, "name only"
        if not hit:
            kind = "no IDoFT flaky row" if not cands else "project disagrees"
        out.append((c, m, categories(labels), kind, [t for _, t in hit]))
    return out


def group_of(row, scored):
    _, _, _, kind, hits = row
    if any(t in scored for t in hits):
        return "scored"
    return "outside the scored set" if hits else "no IDoFT flaky row"


def holm(ps):
    """Holm-adjusted p-values in the input order."""
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, running = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(ps) - rank) * ps[i]))
        adj[i] = running
    return adj


def category_table(rows, groups):
    """Per category: rows carrying it among the scored rows and among the rest, shares, Fisher's p, Holm."""
    scored = [r for r, g in zip(rows, groups) if g == "scored"]
    rest = [r for r, g in zip(rows, groups) if g != "scored"]
    cats = sorted({c for r in rows for c in r[2]})
    out = []
    for c in cats:
        a, b = sum(c in r[2] for r in scored), sum(c in r[2] for r in rest)
        _, p = fisher_exact([[a, len(scored) - a], [b, len(rest) - b]])
        out.append({"category": c, "scored": a, "scored_share": a / len(scored), "rest": b,
                    "rest_share": b / len(rest), "diff": a / len(scored) - b / len(rest), "p": float(p)})
    for r, q in zip(out, holm([r["p"] for r in out])):
        r["p_holm"] = q
    return sorted(out, key=lambda r: (-(r["scored"] + r["rest"]), r["category"]))


def check_e9(rows, groups, e9, mapping_ids):
    """Mismatches against E9's saved match counts, its scored tests and its tests outside the scored set."""
    bad = []
    how = Counter(r[3] for r in rows)
    if dict(how) != e9["match"]:
        bad.append(("match counts", dict(how), e9["match"]))
    scored_ids = {t for r, g in zip(rows, groups) if g == "scored" for t in r[4] if t in mapping_ids}
    if scored_ids != mapping_ids:
        bad.append(("scored tests", len(scored_ids), len(mapping_ids)))
    outside = sorted({t for r in rows for t in r[4] if t not in mapping_ids})
    if outside != sorted(e9["matched_not_scored"]):
        bad.append(("outside the scored set", len(outside), len(e9["matched_not_scored"])))
    return bad


def main(out=OUT):
    E9 = _module("fix_categories")
    from src.data.datasets import load_idoft
    from src.data.folds import project_key
    ff = pd.read_csv(E9.LABELS)
    flaky = defaultdict(list)
    for r in load_idoft():
        if r["label_binary"] == 1:
            flaky[(r["class_name"], r["method_name"])].append((project_key(r["project"]), r["test_id"]))
    rows = classify(ff, flaky, E9.snapshot_projects(), E9.categories)
    with open(E9_OUT / "mapping.csv", encoding="utf-8", newline="") as f:
        mapping_ids = {r["test_id"] for r in csv.DictReader(f)}
    groups = [group_of(r, mapping_ids) for r in rows]
    e9 = json.loads((E9_OUT / "e9.json").read_text(encoding="utf-8"))
    bad = check_e9(rows, groups, e9, mapping_ids)
    if bad:
        raise SystemExit(f"A33: E9's mapping is not reproduced: {bad}")
    tool = tool_categories((E9.FF / TOOL).read_text(encoding="utf-8"))
    found = Counter(c for r in rows for c in r[2])
    found_scored = Counter(c for r, g in zip(rows, groups) if g == "scored" for c in r[2])
    result = {
        "rows": len(rows), "distinct_tests": int(ff[["class_name", "test_name"]].drop_duplicates().shape[0]),
        "groups": dict(Counter(groups)), "scored_tests": len(mapping_ids),
        "outside_scored_tests": len(e9["matched_not_scored"]), "match": dict(Counter(r[3] for r in rows)),
        "paper_categories": list(PAPER_CATEGORIES), "tool_categories": tool,
        "labels_found": dict(sorted(found.items())), "labels_found_scored": dict(sorted(found_scored.items())),
        "found_not_in_paper": sorted(set(found) - set(PAPER_CATEGORIES)),
        "paper_not_found": sorted(set(PAPER_CATEGORIES) - set(found)),
        "tool_not_in_paper": sorted(set(tool) - set(PAPER_CATEGORIES)),
        "multi_label_rows": {g: sum(len(r[2]) > 1 for r, gg in zip(rows, groups) if gg == g) for g in GROUPS},
        "table": category_table(rows, groups), "alpha": ALPHA,
    }
    out.mkdir(parents=True, exist_ok=True)
    (out / "flakyfix_labels.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    (out / "flakyfix_labels.md").write_text(render(result), encoding="utf-8")
    return result


ORIGIN = (
    "FlakyFix's fix categories were assigned in two ways (paper, arXiv:2307.00012v4, Sections II-A and III-D1). Two "
    "researchers labelled 100 randomly chosen tests by hand (Cohen's kappa 0.65 before resolving disagreements). Keyword "
    "and regular-expression rules over the diff between each flaky test and its fixed version labelled the other 462 "
    "(`Code/Automated_labelling_tool.py:43-116`; a test with no matching rule is `misc`, and a test can get several "
    "categories). On a separate random sample of 200 tests the rules agreed with manual labels on 98.5%; the 3 "
    "disagreements carried the right category among extra ones. The released file's labels sit in one column, "
    "`Auto_labels`, and neither the paper nor the package says which of them are the hand labels.")


def render(r):
    g = r["groups"]
    L = ["# A33: FlakyFix's fix-category labels: where they come from, and the matched tests' mix", "",
         "## Label origin", "", ORIGIN, "",
         f"**14 vs 13.** The paper's Table II names 13 categories, Miscellaneous (`misc`) included. The labeller's rules "
         f"can emit {len(r['tool_categories'])} labels: "
         + ("all 13" if not set(r["paper_categories"]) - set(r["tool_categories"]) else
            "the 13 except " + ", ".join(sorted(set(r["paper_categories"]) - set(r["tool_categories"]))))
         + f", plus {', '.join(f'`{c}`' for c in r['tool_not_in_paper'])}. The released file carries {len(r['labels_found'])} "
         f"labels; not in the paper's table: {', '.join(f'`{c}`' for c in r['found_not_in_paper']) or 'none'}"
         + (f"; in the table but never used: {', '.join(f'`{c}`' for c in r['paper_not_found'])}" if r["paper_not_found"] else "")
         + f". Among the tests E9 scored: {len(r['labels_found_scored'])} labels.", "",
         "**Proposed wording for E9 (approved):** \"fix categories as labelled by FlakyFix's automatic labeller "
         "(keyword rules over the fix diff; 100 of the 562 tests were labelled by hand, and the rules agreed with "
         "manual labels on 98.5% of a separate 200-test sample)\".", "",
         "## Matched and not matched", "",
         f"FlakyFix's {r['rows']} rows ({r['distinct_tests']} distinct class and method pairs), classed with E9's rule: "
         f"{g.get('scored', 0)} match one of the {r['scored_tests']} tests E9 scored; {g.get('outside the scored set', 0)} "
         f"match only IDoFT rows outside the scored set ({r['outside_scored_tests']} tests); "
         f"{g.get('no IDoFT flaky row', 0)} have no IDoFT flaky row. \"Not scored\" below is the last two together "
         f"({r['rows'] - g.get('scored', 0)} rows). E9's 438 scored tests come from {g.get('scored', 0)} rows because "
         "a row whose test appears at several versions maps to each of them. Rows with more than one category: "
         + ", ".join(f"{k} {v}" for k, v in r["multi_label_rows"].items()) + ".", "",
         "| Category | Scored rows (n, share) | Not scored (n, share) | Difference | Fisher p | Holm p |",
         "|---|---|---|---|---|---|"]
    for t in r["table"]:
        L.append(f"| `{t['category']}` | {t['scored']} ({t['scored_share']:.1%}) | {t['rest']} ({t['rest_share']:.1%}) | "
                 f"{t['diff']:+.1%} | {t['p']:.3f} | {t['p_holm']:.3f} |")
    sig = [t["category"] for t in r["table"] if t["p_holm"] < r["alpha"]]
    L += ["", f"A row counts once per category it carries. Categories whose share differs after Holm (p < {r['alpha']}): "
          + (", ".join(f"`{c}`" for c in sig) if sig else "none") + ".", ""]
    return "\n".join(L)


if __name__ == "__main__":
    main()
