"""Fresh project-disjoint folds, the groups that must share a fold, and the frozen fold files.

IDoFT's non-flaky tests are mostly fixed versions of flaky tests (one of IDoFT's two label shortcuts,
with the `[non_flaky]` name suffix). A twin is the non-flaky row whose (project, test_case_name without
`[non_flaky]`) equals a flaky row's. With the project name compared exactly there are 569. IDoFT files
one repository under both `Struts` and `struts`; compared case-insensitively there are 571, and the 2
extra twins are `struts` rows.

Fold building (`build_folds`):
  1. Drop tests whose model input is empty.
  2. ADR 0003 on model input text: a same-label group keeps its smallest `test_id`; a conflicting-label
     group keeps every row.
  3. Projects are keyed by `project_key` and linked (union-find) when they still share an identical
     model input after step 2, so the conflicting-label groups land in one fold. After step 2 nothing
     else is shared across projects.
  4. Linked project clusters go to 4 test folds, balancing test count and flaky count together
     (deterministic greedy, then seeded local moves). Fold flaky shares must be similar: pooled
     out-of-fold metrics otherwise rank whole folds.
  5. Per test fold, a project-disjoint validation set from the other three folds' clusters: about
     VAL_SHARE of the training tests, flaky share within `tolerance` of the test fold's (seeded search).
"""
import hashlib
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

NON_FLAKY_SUFFIX = "[non_flaky]"
N_FOLDS = 4
VAL_SHARE = 0.20                 # as FlakyLens (`Bert_train_per_project.py:304`)
TOLERANCE = {"flakebench": 0.01, "idoft": 0.03}   # validation flaky share vs test fold's
SEED = 20261013
FOLDS_DIR = Path("data/processed/folds")


def project_key(project):
    """Projects that differ only in letter case are one project (IDoFT `Struts` / `struts`)."""
    return project.lower()


def idoft_twins(records):
    """[(flaky test_id, fixed test_id)] for IDoFT's fixed twins."""
    flaky = {(project_key(r["project"]), r["test_name"]): r["test_id"] for r in records if r["label_binary"] == 1}
    pairs = []
    for r in records:
        key = (project_key(r["project"]), r["test_name"].removesuffix(NON_FLAKY_SUFFIX))
        if r["label_binary"] == 0 and key in flaky:
            pairs.append((flaky[key], r["test_id"]))
    return pairs


def split_groups(groups, fold_of):
    """The groups (iterables of test_ids) whose members are not all in one fold."""
    return [g for g in groups if len({fold_of[t] for t in g}) > 1]


# ---------------------------------------------------------------- steps 1-3

def deduplicate(records, texts, label="label_binary"):
    """ADR 0003 on `texts` (test_id -> model input). Returns (kept records, {dropped: kept}, conflicting
    groups as sorted test_id lists). `label` is the record field compared (ReproFlake: `category`)."""
    groups = defaultdict(list)
    for r in records:
        groups[texts[r["test_id"]]].append(r)
    kept, dropped, conflicting = [], {}, []
    for g in groups.values():
        g = sorted(g, key=lambda r: r["test_id"])
        if len({r[label] for r in g}) > 1:
            kept.extend(g)
            conflicting.append([r["test_id"] for r in g])
        else:
            kept.append(g[0])
            dropped.update({r["test_id"]: g[0]["test_id"] for r in g[1:]})
    return sorted(kept, key=lambda r: r["test_id"]), dropped, sorted(conflicting)


def project_clusters(records, texts):
    """{project_key: cluster name} linking projects that share an identical model input."""
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    by_text = defaultdict(set)
    for r in records:
        p = project_key(r["project"])
        find(p)
        by_text[texts[r["test_id"]]].add(p)
    for ps in by_text.values():
        ps = sorted(ps)
        for q in ps[1:]:
            a, b = find(ps[0]), find(q)
            if a != b:
                parent[max(a, b)] = min(a, b)
    members = defaultdict(list)
    for p in parent:
        members[find(p)].append(p)
    return {p: "+".join(sorted(ms)) for ms in members.values() for p in ms}


# ---------------------------------------------------------------- steps 4-5

def _cost(n, f, n_target, f_target):
    return float(np.sum((n / n_target - 1) ** 2) + np.sum((f / f_target - 1) ** 2))


def assign_test_folds(sizes, seed=SEED, n_folds=N_FOLDS, iterations=20000):
    """{cluster: fold 1..n_folds} balancing tests and flaky tests per fold. `sizes`: {cluster: (n, flaky)}."""
    names = sorted(sizes, key=lambda c: (-sizes[c][1], -sizes[c][0], c))
    n_t = sum(s[0] for s in sizes.values()) / n_folds
    f_t = max(sum(s[1] for s in sizes.values()) / n_folds, 1e-9)
    n, f = np.zeros(n_folds), np.zeros(n_folds)
    fold = {}
    for c in names:
        best = min(range(n_folds), key=lambda k: (_cost(n + np.eye(n_folds)[k] * sizes[c][0],
                                                        f + np.eye(n_folds)[k] * sizes[c][1], n_t, f_t), k))
        fold[c] = best
        n[best] += sizes[c][0]
        f[best] += sizes[c][1]
    rng = np.random.default_rng(seed)
    cost = _cost(n, f, n_t, f_t)
    for _ in range(iterations):
        c = names[rng.integers(len(names))]
        k = int(rng.integers(n_folds))
        if k == fold[c]:
            continue
        n2, f2 = n.copy(), f.copy()
        n2[fold[c]] -= sizes[c][0]; f2[fold[c]] -= sizes[c][1]
        n2[k] += sizes[c][0]; f2[k] += sizes[c][1]
        c2 = _cost(n2, f2, n_t, f_t)
        if c2 < cost:
            fold[c], n, f, cost = k, n2, f2, c2
    return {c: k + 1 for c, k in fold.items()}


def choose_validation(sizes, candidates, target_share, tolerance, seed=SEED, trials=20000, val_share=VAL_SHARE):
    """A subset of `candidates` (clusters) with about `val_share` of their tests and a flaky share as close
    to `target_share` as the search finds. Returns (clusters, share, size fraction, within tolerance)."""
    cands = sorted(candidates)
    total = sum(sizes[c][0] for c in cands)
    goal = val_share * total
    rng = np.random.default_rng(seed)
    best, best_key = None, None
    for _ in range(trials):
        order = rng.permutation(len(cands))
        chosen, n, f = [], 0, 0
        for i in order:
            c = cands[i]
            if n + sizes[c][0] > 1.15 * goal:
                continue
            chosen.append(c); n += sizes[c][0]; f += sizes[c][1]
            if n >= 0.95 * goal:
                break
        if n < 0.85 * goal:
            continue
        share = f / n
        key = (abs(share - target_share) > tolerance, abs(n / total - val_share), abs(share - target_share))
        if best_key is None or key < best_key:
            best, best_key = (sorted(chosen), share, n / total), key
            if not key[0] and key[1] < 0.01:
                break
    return (*best, not best_key[0])


def build_folds(records, texts, dataset, seed=SEED, pilot_test_projects=()):
    """The fold file content for one dataset. `texts`: test_id -> model input (str)."""
    nonempty = [r for r in records if texts[r["test_id"]]]
    excluded_empty = sorted(r["test_id"] for r in records if not texts[r["test_id"]])
    kept, dropped, conflicting = deduplicate(nonempty, texts)
    cluster_of = project_clusters(kept, texts)
    sizes = defaultdict(lambda: [0, 0])
    for r in kept:
        s = sizes[cluster_of[project_key(r["project"])]]
        s[0] += 1
        s[1] += r["label_binary"]
    sizes = {c: tuple(v) for c, v in sizes.items()}
    test_fold = assign_test_folds(sizes, seed)
    fold_of = {r["test_id"]: test_fold[cluster_of[project_key(r["project"])]] for r in kept}

    label = {r["test_id"]: r["label_binary"] for r in kept}
    project_of = {r["test_id"]: project_key(r["project"]) for r in kept}
    validation, splits = {}, []
    for k in range(1, N_FOLDS + 1):
        test_ids = [t for t, f in fold_of.items() if f == k]
        share_test = float(np.mean([label[t] for t in test_ids]))
        train_clusters = [c for c, f in test_fold.items() if f != k]
        chosen, share_val, frac, ok = choose_validation(sizes, train_clusters, share_test, TOLERANCE[dataset],
                                                        seed + k)
        chosen = set(chosen)
        val_ids = sorted(t for t in fold_of if fold_of[t] != k and cluster_of[project_of[t]] in chosen)
        val_set = set(val_ids)
        train_ids = [t for t in fold_of if fold_of[t] != k and t not in val_set]
        validation[str(k)] = val_ids
        splits.append({
            "fold": k, "test": len(test_ids), "val": len(val_ids), "train": len(train_ids),
            "test_flaky": sum(label[t] for t in test_ids), "val_flaky": sum(label[t] for t in val_ids),
            "train_flaky": sum(label[t] for t in train_ids),
            "test_share": share_test, "val_share": float(np.mean([label[t] for t in val_ids])),
            "train_share": float(np.mean([label[t] for t in train_ids])),
            "val_fraction_of_training": frac, "val_within_tolerance": bool(ok),
            "test_projects": sorted({project_of[t] for t in test_ids}),
            "pilot_test_projects": sorted({project_key(p) for p in pilot_test_projects}
                                          & {project_of[t] for t in test_ids}),
        })
    return {
        "dataset": dataset, "seed": seed, "n_folds": N_FOLDS, "val_share": VAL_SHARE,
        "tolerance": TOLERANCE[dataset],
        "rules": ["model input = src/data/inputs.py::model_input (ADR 0001, 0004)",
                  "empty model input excluded",
                  "ADR 0003 on model input text (amended 2026-10-13): same-label groups keep the smallest test_id; "
                  "conflicting-label groups keep every row, in one fold",
                  "projects keyed by project_key and linked when they share an identical model input",
                  "test folds balance test count and flaky count; validation is project-disjoint from train and test"],
        "development_note": "The pilot fold is development-only. Its test projects stay in "
                            "headline folds; `pilot_test_projects` lists where they landed.",
        "counts": {"records": len(records), "excluded_empty": len(excluded_empty), "dropped_duplicates": len(dropped),
                   "kept": len(kept), "kept_flaky": sum(label.values()), "conflicting_groups": len(conflicting),
                   "conflicting_rows": sum(map(len, conflicting)), "projects": len(cluster_of),
                   "clusters": len(sizes)},
        "excluded_empty": excluded_empty,
        "dropped_duplicates": dict(sorted(dropped.items())),
        "conflicting_groups": conflicting,
        "clusters": {c: sorted(p for p, cc in cluster_of.items() if cc == c) for c in sorted(sizes) if "+" in c},
        "splits": splits,
        "fold_of": dict(sorted(fold_of.items())),
        "validation": validation,
    }


# ---------------------------------------------------------------- category folds (ReproFlake)

def _category_cost(counts, targets):
    """Squared relative deviation of every fold's test count and per-category counts from their targets.
    `counts`: (folds, 1 + categories); `targets`: (1 + categories,), zero targets ignored."""
    t = np.where(targets > 0, targets, 1.0)
    return float(np.sum(((counts / t - 1) ** 2)[:, targets > 0]))


def assign_category_folds(sizes, seed=SEED, n_folds=N_FOLDS, iterations=20000):
    """{cluster: fold 1..n_folds} balancing tests and each category per fold. `sizes`: {cluster: [n, c1, c2, ...]}
    (category counts). Same procedure as `assign_test_folds`: deterministic greedy, largest clusters first, then
    seeded single-cluster moves that lower the cost."""
    names = sorted(sizes, key=lambda c: (-sizes[c][0], c))
    vec = {c: np.asarray(sizes[c], float) for c in names}
    targets = sum(vec.values()) / n_folds
    counts = np.zeros((n_folds, len(targets)))
    fold = {}
    for c in names:
        best = min(range(n_folds), key=lambda k: (_category_cost(counts + np.outer(np.eye(n_folds)[k], vec[c]),
                                                                 targets), k))
        fold[c] = best
        counts[best] += vec[c]
    rng = np.random.default_rng(seed)
    cost = _category_cost(counts, targets)
    for _ in range(iterations):
        c = names[rng.integers(len(names))]
        k = int(rng.integers(n_folds))
        if k == fold[c]:
            continue
        c2 = counts.copy()
        c2[fold[c]] -= vec[c]
        c2[k] += vec[c]
        new = _category_cost(c2, targets)
        if new < cost:
            fold[c], counts, cost = k, c2, new
    return {c: k + 1 for c, k in fold.items()}


def choose_category_validation(sizes, candidates, seed=SEED, trials=20000, val_share=VAL_SHARE, max_category_share=0.5):
    """A subset of `candidates` (clusters) with about `val_share` of their tests whose category mix is as close as
    the search finds to the candidates' own mix (total variation distance). A cluster holding more than
    `max_category_share` of the candidates' tests of any category stays in training, so validation never takes
    most of a category away from training. Returns (clusters, distance, size fraction)."""
    cands = sorted(candidates)
    vec = {c: np.asarray(sizes[c], float) for c in cands}
    pool = sum(vec.values())
    dist = pool[1:] / pool[0]
    allowed = [c for c in cands if not np.any((pool[1:] > 0) & (vec[c][1:] > max_category_share * pool[1:]))]
    goal = val_share * pool[0]
    rng = np.random.default_rng(seed)
    best, best_key = None, None
    for _ in range(trials):
        chosen, n = [], np.zeros_like(pool)
        for i in rng.permutation(len(allowed)):
            c = allowed[i]
            if n[0] + vec[c][0] > 1.15 * goal:
                continue
            chosen.append(c); n = n + vec[c]
            if n[0] >= 0.95 * goal:
                break
        if n[0] < 0.85 * goal:
            continue
        tv = 0.5 * float(np.abs(n[1:] / n[0] - dist).sum())
        key = (tv, abs(n[0] / pool[0] - val_share))
        if best_key is None or key < best_key:
            best, best_key = (sorted(chosen), tv, float(n[0] / pool[0])), key
    return best


# ---------------------------------------------------------------- frozen files

def write_frozen(content, dataset, folds_dir=FOLDS_DIR, force=False):
    """Write `<dataset>.json` and `<dataset>.json.sha256`. Refuses to overwrite a frozen file."""
    folds_dir = Path(folds_dir)
    path = folds_dir / f"{dataset}.json"
    if path.exists() and not force:
        raise FileExistsError(f"{path} is frozen; later tasks read it, never regenerate it")
    folds_dir.mkdir(parents=True, exist_ok=True)
    data = (json.dumps(content, indent=1, ensure_ascii=False) + "\n").encode("utf-8")
    path.write_bytes(data)
    digest = hashlib.sha256(data).hexdigest()
    (folds_dir / f"{dataset}.json.sha256").write_text(f"{digest}  {dataset}.json\n", encoding="utf-8")
    return digest


def load_folds(dataset, folds_dir=FOLDS_DIR):
    """Read a frozen fold file after checking its SHA-256."""
    path = Path(folds_dir) / f"{dataset}.json"
    data = path.read_bytes()
    expected = (Path(folds_dir) / f"{dataset}.json.sha256").read_text(encoding="utf-8").split()[0]
    actual = hashlib.sha256(data).hexdigest()
    if actual != expected:
        raise ValueError(f"{path}: SHA-256 {actual} does not match the frozen {expected}")
    return json.loads(data)
