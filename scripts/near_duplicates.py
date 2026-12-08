"""Write-up A20 [L9]: near-duplicate tests across folds, and one project for IDoFT's `Struts` / `struts`.

Near duplicates: two scored tests (the frozen folds' `fold_of`) of one dataset whose model-input token sets
(`src/data/java.py::tokenize` of `model_input`) have Jaccard similarity of at least 0.9. Pairs are counted per dataset
and fold pair. A pair in two different folds means that, with either fold as the test fold, the other test is in that
fold's training or validation data; every such pair is listed (`pairs.csv`) with both tests' projects and labels and,
for each of the two test folds, the split the other test is in. Pairs inside one fold never cross training and test and
are counted for context only. Counts at 0.8 and at 1.0 (identical token sets) are reported beside the 0.9 ones.

Identical model inputs were removed before the folds were built (ADR 0003), except conflicting-label groups, which
share a fold. So a pair across folds at Jaccard 1.0 holds the same tokens in another order or number.

Projects: every set of `project` values equal up to letter case, with the folds and validation sets its tests are in
and the bootstrap groups the shared panels give it (`F6.detection_panel`, and the group builders in `GROUP_BUILDERS`,
each checked to still key projects by `project_key`).

    python scripts/near_duplicates.py      # -> results/near_duplicates/{pairs.csv,near_duplicates.json,near_duplicates.md}
"""
import csv
import importlib.util
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.sparse import csr_matrix

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data.folds import load_folds, project_key
from src.data.inputs import model_input
from src.data.java import tokenize
from src.pipeline import LOADERS

OUT = ROOT / "results" / "near_duplicates"
THRESHOLD = 0.9
CONTEXT = (0.8, 1.0)
BLOCK = 1024
DATASETS = {"flakebench": "FlakeBench", "idoft": "IDoFT", "reproflake": "ReproFlake"}
# Where scored rows get their bootstrap groups: (file, line, text the line must contain).
GROUP_BUILDERS = [
    ("src/pipeline.py", 368, 'groups = np.array([project_key(r["project"]) for r in test_rows])'),
    ("scripts/usefulness.py", 203, 'np.array([project_key(recs[t]["project"]) for t in ids])'),
    ("scripts/per_category.py", 130, '[project_key(by_id[t]["project"]) for t in ids]'),
    ("scripts/category_transfer_score.py", 100, 'self.project = {t: project_key(recs[t]["project"]) for t in self.fold}'),
    ("scripts/two_level.py", 742, 'groups = np.array([context_score.project_key(by_id[t]["project"]) for t in order])'),
    ("scripts/context_score.py", 574, 'groups = np.array([project_key(by_id[t]["project"]) for t in order])'),
]


def _module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- near duplicates

def token_sets(texts):
    return [frozenset(tokenize(t)) for t in texts]


def similar_pairs(sets, threshold, block=BLOCK):
    """[(i, j, jaccard)] with i < j and token-set Jaccard >= threshold. Blocked sparse products: no n x n matrix."""
    vocab, rows, cols = {}, [], []
    for i, s in enumerate(sets):
        for tok in s:
            rows.append(i)
            cols.append(vocab.setdefault(tok, len(vocab)))
    X = csr_matrix((np.ones(len(rows), np.int32), (rows, cols)), shape=(len(sets), max(len(vocab), 1)))
    size = np.asarray(X.sum(axis=1)).ravel()
    XT = X.T.tocsc()
    out = []
    for start in range(0, len(sets), block):
        inter = (X[start:start + block] @ XT).toarray()
        union = size[start:start + block, None] + size[None, :] - inter
        with np.errstate(invalid="ignore", divide="ignore"):
            jac = np.where(union > 0, inter / union, 0.0)
        for a, j in zip(*np.nonzero(jac >= threshold)):
            i = start + a
            if i < j:
                out.append((int(i), int(j), float(jac[a, j])))
    return out


def label_of(record):
    if record["dataset"] == "reproflake":
        return record["category"]
    if not record["label_binary"]:
        return "non-flaky"
    return "flaky" + (f" ({record['category']})" if record["dataset"] == "flakebench" else "")


def fold_pair(fa, fb):
    a, b = sorted((int(fa), int(fb)))
    return f"{a}-{b}"


def dataset_pairs(ds):
    """(scored ids, pairs at >= min threshold with the records' fields, folds)."""
    folds = load_folds(ds)
    recs = {r["test_id"]: r for r in LOADERS[ds]()}
    ids = sorted(folds["fold_of"])
    sets = token_sets([str(model_input(recs[t])) for t in ids])
    val = {k: set(v) for k, v in folds["validation"].items()}
    rows = []
    for i, j, jac in similar_pairs(sets, min(CONTEXT + (THRESHOLD,))):
        a, b = ids[i], ids[j]
        fa, fb = folds["fold_of"][a], folds["fold_of"][b]
        ra, rb = recs[a], recs[b]
        rows.append({
            "dataset": ds, "test_a": a, "test_b": b, "jaccard": round(jac, 4),
            "tokens_a": len(sets[i]), "tokens_b": len(sets[j]),
            "fold_a": fa, "fold_b": fb, "fold_pair": fold_pair(fa, fb), "across_folds": fa != fb,
            "project_a": ra["project"], "project_b": rb["project"],
            "same_project": project_key(ra["project"]) == project_key(rb["project"]),
            "label_a": label_of(ra), "label_b": label_of(rb),
            "same_binary_label": ra["label_binary"] == rb["label_binary"],
            "same_label": label_of(ra) == label_of(rb),
            "b_when_a_tested": "test" if fa == fb else ("val" if b in val[str(fa)] else "train"),
            "a_when_b_tested": "test" if fa == fb else ("val" if a in val[str(fb)] else "train"),
        })
    return ids, rows, folds


def counts(ids, rows, folds):
    """Pair counts by threshold and fold pair, and the shape of the cross-fold pairs at THRESHOLD."""
    by_fold = Counter(folds["fold_of"][t] for t in ids)
    pairs_possible = {}
    for a in range(1, 5):
        for b in range(a, 5):
            n = by_fold[a] * (by_fold[a] - 1) // 2 if a == b else by_fold[a] * by_fold[b]
            pairs_possible[f"{a}-{b}"] = n
    table = {}
    for thr in sorted(set(CONTEXT + (THRESHOLD,))):
        c = Counter(r["fold_pair"] for r in rows if r["jaccard"] >= thr - 1e-12)
        table[f"{thr:g}"] = {k: c.get(k, 0) for k in pairs_possible}
    return {
        "tests": len(ids), "tests_per_fold": {str(k): by_fold[k] for k in range(1, 5)},
        "pairs_possible": pairs_possible, "pairs": table,
        "across": across(rows, THRESHOLD),
        "across_context": {f"{thr:g}": across(rows, thr, detail=False) for thr in CONTEXT},
    }


def across(rows, thr, detail=True):
    """The pairs across folds at Jaccard >= thr: how many, over how many tests, and their labels."""
    cross = [r for r in rows if r["across_folds"] and r["jaccard"] >= thr - 1e-12]
    per_test = Counter(t for r in cross for t in (r["test_a"], r["test_b"]))
    out = {
        "pairs": len(cross), "tests": len(per_test),
        "same_binary_label": sum(r["same_binary_label"] for r in cross),
        "same_label": sum(r["same_label"] for r in cross),
        "flaky_flaky": sum(r["label_a"] != "non-flaky" and r["label_b"] != "non-flaky" for r in cross),
        "non_flaky_non_flaky": sum(r["label_a"] == "non-flaky" and r["label_b"] == "non-flaky" for r in cross),
    }
    if not detail:
        return out
    where = {t: (r["project_a"], r["fold_a"], r["tokens_a"]) if t == r["test_a"] else (r["project_b"], r["fold_b"],
                                                                                      r["tokens_b"])
             for r in cross for t in (r["test_a"], r["test_b"])}
    return {**out,
            "identical_token_set": sum(r["jaccard"] >= 1 - 1e-12 for r in cross),
            "roles": dict(Counter(f"{r['b_when_a_tested']}/{r['a_when_b_tested']}" for r in cross)),
            "project_pairs": dict(Counter(" / ".join(sorted((r["project_a"], r["project_b"]))) for r in cross)
                                  .most_common()),
            "hubs": [{"test_id": t, "pairs": n, "project": where[t][0], "fold": where[t][1], "tokens": where[t][2]}
                     for t, n in per_test.most_common(3) if n > 1]}


# ---------------------------------------------------------------- one project per letter case

def case_sets(records):
    """{project_key: sorted spellings} for keys spelled more than one way."""
    spell = defaultdict(set)
    for r in records:
        spell[project_key(r["project"])].add(r["project"])
    return {k: sorted(v) for k, v in sorted(spell.items()) if len(v) > 1}


def project_check(ds, F6):
    """For each project spelled more than one way: tests per spelling, its folds, whether every validation set takes
    all or none of it, and the number of bootstrap groups `F6.detection_panel` gives it."""
    recs = LOADERS[ds]()
    folds = load_folds(ds)
    fold_of = folds["fold_of"]
    sets = case_sets(recs)
    out = {}
    if not sets:
        return out
    ids, _, groups, _ = F6.detection_panel(ds)
    position = {t: i for i, t in enumerate(ids)}
    for key, spellings in sets.items():
        scored = [r["test_id"] for r in recs if project_key(r["project"]) == key and r["test_id"] in fold_of]
        in_folds = sorted({fold_of[t] for t in scored})
        val_whole = all(len({t in set(v) for t in scored if fold_of[t] != int(k)}) <= 1
                        for k, v in folds["validation"].items())
        out[key] = {
            "spellings": {s: sum(r["project"] == s for r in recs) for s in spellings},
            "scored_per_spelling": {s: sum(r["project"] == s and r["test_id"] in fold_of for r in recs)
                                    for s in spellings},
            "folds": in_folds, "one_fold": len(in_folds) == 1, "validation_whole": val_whole,
            "bootstrap_groups": sorted({str(groups[position[t]]) for t in scored}),
        }
    return out


def builders_hold():
    return [{"file": f, "line": n, "holds": text in (ROOT / f).read_text(encoding="utf-8").splitlines()[n - 1]}
            for f, n, text in GROUP_BUILDERS]


# ---------------------------------------------------------------- report

def report(result):
    L = ["# A20: near-duplicate tests across folds", "",
         f"Two scored tests are near duplicates when their model-input token sets have Jaccard similarity of at least "
         f"{THRESHOLD} (`src/data/java.py::tokenize` of `model_input`). A pair in two folds puts one test in the other's "
         "training or validation data whenever either fold is the test fold. Counts at 0.8 and at 1.0 (identical token "
         "sets) are shown for context. Identical model inputs were already removed before the folds were built "
         "(ADR 0003), except conflicting-label groups, which share a fold.", ""]
    L += ["## Counts per dataset", "",
          f"| Dataset | Tests | Pairs across folds, J ≥ 0.8 | J ≥ {THRESHOLD} | J = 1.0 | Tests in a pair across folds "
          f"(J ≥ {THRESHOLD}) | Pairs inside one fold, J ≥ {THRESHOLD} |",
          "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for ds, name in DATASETS.items():
        d = result["datasets"][ds]
        across = {thr: sum(v for k, v in d["pairs"][thr].items() if k[0] != k[2]) for thr in d["pairs"]}
        within = sum(v for k, v in d["pairs"][f"{THRESHOLD:g}"].items() if k[0] == k[2])
        L.append(f"| {name} | {d['tests']:,} | {across['0.8']:,} | {across[f'{THRESHOLD:g}']:,} | {across['1']:,} | "
                 f"{d['across']['tests']:,} | {within:,} |")
    L += ["", f"## Pairs per fold pair (J ≥ {THRESHOLD})", "",
          "Diagonal cells (`k-k`) are pairs inside one fold, for context.", ""]
    keys = list(result["datasets"]["flakebench"]["pairs_possible"])
    L += ["| Dataset | " + " | ".join(keys) + " |", "| --- | " + " | ".join("---:" for _ in keys) + " |"]
    for ds, name in DATASETS.items():
        row = result["datasets"][ds]["pairs"][f"{THRESHOLD:g}"]
        L.append(f"| {name} | " + " | ".join(f"{row[k]:,}" for k in keys) + " |")
    L += ["", f"## The pairs across folds (J ≥ {THRESHOLD})", ""]
    for ds, name in DATASETS.items():
        a = result["datasets"][ds]["across"]
        if not a["pairs"]:
            L += [f"- **{name}:** none.", ""]
            continue
        label_note = (f"{a['same_label']} carry the same category" if ds == "reproflake" else
                      f"{a['same_binary_label']} share the binary label ({a['flaky_flaky']} flaky–flaky, "
                      f"{a['non_flaky_non_flaky']} non-flaky–non-flaky)"
                      + (f"; {a['same_label']} have the same label including the cause" if ds == "flakebench" else ""))
        roles = ", ".join(f"{k} {v}" for k, v in sorted(a["roles"].items()))
        hubs = "; ".join(f"`{h['test_id']}` ({h['project']}, fold {h['fold']}, {h['tokens']} distinct tokens) is in "
                         f"{h['pairs']}" for h in a["hubs"])
        L += [f"- **{name}:** {a['pairs']} pairs over {a['tests']} tests; {label_note}; {a['identical_token_set']} have "
              f"identical token sets. Split of the other test when each fold is tested (b/a): {roles}."
              + (f" Tests in more than one pair: {hubs}." if hubs else ""), ""]
        top = list(a["project_pairs"].items())[:15]
        L += ["  | Projects | Pairs |", "  | --- | ---: |"] + [f"  | {k} | {v} |" for k, v in top]
        if len(a["project_pairs"]) > len(top):
            L.append(f"  | … {len(a['project_pairs']) - len(top)} more project pairs | |")
        L.append("")
    L += ["Every pair is listed in `pairs.csv` (`across_folds` true), with both test ids, projects, labels, folds and "
          "token counts.", "",
          "For context, the pairs across folds at J ≥ 0.8, by label:", "",
          "| Dataset | Pairs | Same binary label | Flaky–flaky | Non-flaky–non-flaky | Same label (category or cause) |",
          "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for ds, name in DATASETS.items():
        c = result["datasets"][ds]["across_context"]["0.8"]
        L.append(f"| {name} | {c['pairs']:,} | {c['same_binary_label']:,} | {c['flaky_flaky']:,} | "
                 f"{c['non_flaky_non_flaky']:,} | {c['same_label']:,} |")
    L.append("")
    L += ["## One project per letter case", ""]
    for ds, name in DATASETS.items():
        pc = result["projects"][ds]
        if not pc:
            L.append(f"- **{name}:** no project is spelled two ways.")
            continue
        for key, c in pc.items():
            spell = ", ".join(f"`{s}` {n} ({c['scored_per_spelling'][s]} scored)" for s, n in c["spellings"].items())
            L.append(f"- **{name}, `{key}`:** {spell}. Scored tests in fold(s) {c['folds']}"
                     f"{' (one fold)' if c['one_fold'] else ' (SPLIT)'}; every validation set takes "
                     f"{'all or none' if c['validation_whole'] else 'PART'} of it; bootstrap groups in the shared "
                     f"detection panel: {c['bootstrap_groups']}.")
    held = all(b["holds"] for b in result["group_builders"])
    L += ["", "The fold builder keys projects by `src/data/folds.py::project_key` (lower case). The bootstrap group "
          "builders do too: " + ", ".join(f"`{b['file']}:{b['line']}`" for b in result["group_builders"])
          + (" (each line checked)." if held else " (a line no longer holds: CHECK)."), ""]
    return "\n".join(L)


def write(result, out=OUT):
    out.mkdir(parents=True, exist_ok=True)
    rows = [r for ds in DATASETS for r in result["pairs"][ds] if r["jaccard"] >= THRESHOLD - 1e-12]
    with open(out / "pairs.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]) if rows else ["dataset"])
        w.writeheader()
        w.writerows(rows)
    shared = {k: v for k, v in result.items() if k != "pairs"}
    (out / "near_duplicates.json").write_text(json.dumps(shared, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (out / "near_duplicates.md").write_text(report(result) + "\n", encoding="utf-8")


def main(out=OUT):
    F6 = _module("usefulness")
    result = {"threshold": THRESHOLD, "context_thresholds": list(CONTEXT), "datasets": {}, "pairs": {},
              "projects": {}, "group_builders": builders_hold()}
    for ds in DATASETS:
        ids, rows, folds = dataset_pairs(ds)
        result["datasets"][ds] = counts(ids, rows, folds)
        result["pairs"][ds] = rows
        result["projects"][ds] = project_check(ds, F6)
        a = result["datasets"][ds]["across"]
        print(f"{ds}: {len(ids)} tests, {a['pairs']} pairs across folds at J >= {THRESHOLD} ({a['tests']} tests)",
              flush=True)
    write(result, out)
    return result


if __name__ == "__main__":
    main()
