"""ReproFlake validity checks before any model sees the data. Changes nothing in the data.

Over the 1,082 extracted tests (`data/processed/reproflake/tests.jsonl`, `scripts/reproflake_tests.py`), every text through `model_input`:

  dupes     Within-ReproFlake canonical duplicates (ADR 0003 with the category as label: identical model input
            and one category -> keep the lowest test_id; several categories -> keep all, flagged so the folds put the
            group in one fold). -> results/reproflake/checks/dupes.json
  overlap   ReproFlake tests whose model input equals an IDoFT or FlakeBench test's (by category, with the other
            dataset's label), tests whose (repository, class, method) matches one whatever the code, and the
            repositories shared with each. Repository keys as `scripts/overlap.py::repo_key`. Overlapping
            tests stay in (2026-10-20); the scoring runs a sensitivity without them. -> results/reproflake/checks/overlap.json
  source    Category by source (iDoFT / Jira), and repositories per category. -> results/reproflake/checks/source.json
  probes    Per category against the rest, on the deduplicated tests: whitespace-only (layout features on the raw
            extracted text), length-only and length + surface features (on model input). One multinomial logistic
            regression per probe, standardized, leave-one-project-out; one-vs-rest AUPRC per category from its
            class probability, against a null of 200 global label permutations refit the same way.
            -> results/reproflake/checks/probes.json
  diagnose  After the NIO whitespace rule fired: whitespace-only against a within-project label permutation,
            and layout + length against a null that permutes only the layout rows. -> results/reproflake/checks/diagnose.json
  lengths   Tokens per category and truncation at 512: CodeBERT (first 510 tokens) and Laya-512 (state tokens
            that fit after its question head, measured with the binary question). -> results/reproflake/checks/lengths.json
  report    -> results/reproflake/checks/checks.md

    python scripts/reproflake_checks.py dupes | overlap | source | probes | diagnose | lengths | report
"""
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
os.environ.setdefault("HF_HUB_OFFLINE", "1")

from src.data.datasets import load_flakebench, load_idoft, read_jsonl
from src.data.folds import deduplicate, project_key
from src.data.inputs import model_input
from src.features.boundary import boundary_features
from src.features.layout import layout_features
from src.features.length import length_features
from overlap import repo_key

TESTS = ROOT / "data/processed/reproflake/tests.jsonl"
OUT = ROOT / "results/reproflake/checks"
CATEGORIES = ("ID", "OD", "NIO", "TD")
SEED = 20261020
N_PERM = 200


def records():
    return read_jsonl(TESTS)


def texts_of(recs):
    return {r["test_id"]: str(model_input(r)) for r in recs}


def rf_repo_key(r):
    """`owner/name` -> `name`, lower case (IDoFT names projects by repository, FlakeBench `owner_repo`)."""
    return project_key(r["project"]).split("/", 1)[1]


def _write(name, obj):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(json.dumps(obj, indent=1, default=float) + "\n", encoding="utf-8")


def _load(name):
    return json.loads((OUT / name).read_text(encoding="utf-8"))


# ---------------------------------------------------------------- dupes

def dedup(recs, texts):
    return deduplicate(recs, texts, label="category")


def dupes():
    recs = records()
    texts = texts_of(recs)
    kept, dropped, conflicting = dedup(recs, texts)
    cat = {r["test_id"]: r["category"] for r in recs}
    proj = {r["test_id"]: r["project"] for r in recs}
    groups = defaultdict(list)
    for d, k in dropped.items():
        groups[k].append(d)
    out = {"tests": len(recs), "kept": len(kept), "dropped": len(dropped),
           "dropped_by_category": Counter(cat[d] for d in dropped),
           "kept_by_category": Counter(r["category"] for r in kept),
           "duplicate_groups": len(groups),
           "groups_spanning_projects": sum(len({proj[k], *(proj[d] for d in ds)}) > 1 for k, ds in groups.items()),
           "largest_groups": sorted(([k, len(ds) + 1, cat[k], proj[k]] for k, ds in groups.items()),
                                    key=lambda g: -g[1])[:10],
           "conflicting": [[(t, cat[t], proj[t]) for t in g] for g in conflicting]}
    _write("dupes.json", out)
    print(json.dumps({k: out[k] for k in ("tests", "kept", "dropped", "dropped_by_category", "kept_by_category",
                                         "duplicate_groups", "groups_spanning_projects")}),
          f"conflicting groups: {len(conflicting)}")


# ---------------------------------------------------------------- overlap

def overlap():
    recs = records()
    texts = texts_of(recs)
    out = {}
    for name, load in (("idoft", load_idoft), ("flakebench", load_flakebench)):
        other = [r for r in load() if r["raw_code"]]
        by_text = defaultdict(list)
        for r in other:
            by_text[str(model_input(r))].append(r)
        by_name = defaultdict(list)
        for r in other:
            by_name[repo_key(r), r["class_name"], r["method_name"]].append(r)
        repos_other = {repo_key(r) for r in other}
        text_hits, name_hits = [], []
        for r in recs:
            m = by_text.get(texts[r["test_id"]], [])
            if m:
                text_hits.append({"test_id": r["test_id"], "category": r["category"],
                                  "other_labels": sorted({str(o["label_binary"]) if name == "idoft" else o["category"]
                                                          for o in m}),
                                  "same_repository": any(repo_key(o) == rf_repo_key(r) for o in m)})
            cls = r["test_name"].split("#", 1)[0].rsplit(".", 1)[-1]
            if by_name.get((rf_repo_key(r), cls, r["method_name"])):
                name_hits.append(r["test_id"])
        shared = sorted({rf_repo_key(r) for r in recs} & repos_other)
        cat = {r["test_id"]: r["category"] for r in recs}
        out[name] = {
            "other_tests": len(other),
            "text_matches": len(text_hits), "text_matches_by_category": Counter(h["category"] for h in text_hits),
            "text_match_other_labels": Counter(tuple(h["other_labels"]) for h in text_hits),
            "text_matches_in_same_repository": sum(h["same_repository"] for h in text_hits),
            "name_matches": len(name_hits), "name_matches_by_category": Counter(cat[t] for t in name_hits),
            "either": len({h["test_id"] for h in text_hits} | set(name_hits)),
            "either_by_category": Counter(cat[t] for t in {h["test_id"] for h in text_hits} | set(name_hits)),
            "shared_repositories": len(shared), "shared_repository_names": shared,
            "tests_in_shared_repositories": Counter(r["category"] for r in recs if rf_repo_key(r) in set(shared)),
            "overlap_ids": sorted({h["test_id"] for h in text_hits} | set(name_hits))}
        out[name]["text_match_other_labels"] = {"/".join(k): v for k, v in out[name]["text_match_other_labels"].items()}
        print(name, json.dumps({k: v for k, v in out[name].items()
                                if k not in ("overlap_ids", "shared_repository_names")}), flush=True)
    _write("overlap.json", out)


# ---------------------------------------------------------------- source

def source():
    recs = records()
    tab = Counter((r["category"], r["source"]) for r in recs)
    repos = defaultdict(set)
    for r in recs:
        repos[r["category"]].add(r["project"])
    top = {c: Counter(r["project"] for r in recs if r["category"] == c).most_common(5) for c in CATEGORIES}
    cats_per_repo = Counter(len({r["category"] for r in recs if r["project"] == p}) for p in {r["project"] for r in recs})
    out = {"by_category_source": {c: {s: tab[c, s] for s in ("iDoFT", "Jira")} for c in CATEGORIES},
           "repositories_per_category": {c: len(repos[c]) for c in CATEGORIES},
           "top_repositories": top, "repositories_by_number_of_categories": dict(sorted(cats_per_repo.items())),
           "jira_repositories": sorted({r["project"] for r in recs if r["source"] == "Jira"})}
    _write("source.json", out)
    print(json.dumps(out, indent=1))


# ---------------------------------------------------------------- probes

def probe_matrix(probe, recs, texts):
    if probe == "whitespace-only":
        return np.array([layout_features(r["raw_code"]) for r in recs], float)
    rows = []
    for r in recs:
        t = texts[r["test_id"]]
        rows.append(length_features(t) if probe == "length-only" else length_features(t) + boundary_features(t))
    return np.array(rows, float)


def loo_project(X, y, groups, n_classes):
    """Out-of-project class probabilities: one standardized multinomial logistic regression per held-out
    project. A class absent from the training projects gets probability 0."""
    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import StandardScaler
    P = np.zeros((len(y), n_classes))
    for g in np.unique(groups):
        tr, te = groups != g, groups == g
        sc = StandardScaler().fit(X[tr])
        clf = LogisticRegression(max_iter=5000).fit(sc.transform(X[tr]), y[tr])
        P[np.ix_(te, clf.classes_)] = clf.predict_proba(sc.transform(X[te]))
    return P


def ovr_auprc(P, y, n_classes):
    from sklearn.metrics import average_precision_score
    return [float(average_precision_score(y == k, P[:, k])) if 0 < (y == k).sum() < len(y) else None
            for k in range(n_classes)]


def _null_draw(X, y, groups, seed):
    yp = np.random.default_rng(seed).permutation(y)
    return ovr_auprc(loo_project(X, yp, groups, len(CATEGORIES)), yp, len(CATEGORIES))


def probes(n_perm=N_PERM):
    from joblib import Parallel, delayed
    recs = records()
    texts = texts_of(recs)
    kept, _, _ = dedup(recs, texts)
    y = np.array([CATEGORIES.index(r["category"]) for r in kept])
    groups = np.array([project_key(r["project"]) for r in kept])
    out = {"n": len(kept), "projects": int(len(set(groups))), "base_rates": {c: float((y == k).mean())
                                                                          for k, c in enumerate(CATEGORIES)},
           "fit": "standardized multinomial logistic regression; leave-one-project-out; one-vs-rest AUPRC",
           "null": f"{n_perm} global label permutations, refit", "probes": {}}
    for probe in ("whitespace-only", "length-only", "length+boundary"):
        X = probe_matrix(probe, kept, texts)
        a = ovr_auprc(loo_project(X, y, groups, len(CATEGORIES)), y, len(CATEGORIES))
        null = np.array(Parallel(n_jobs=-1)(delayed(_null_draw)(X, y, groups, SEED + i) for i in range(n_perm)),
                        float)
        out["probes"][probe] = {c: {"auprc": a[k], "base_rate": out["base_rates"][c],
                                    "null_mean": float(np.nanmean(null[:, k])),
                                    "null_p95": float(np.nanquantile(null[:, k], 0.95)),
                                    "p_value": float((1 + (null[:, k] >= a[k]).sum()) / (1 + n_perm)),
                                    "above_null_p95": bool(a[k] > np.nanquantile(null[:, k], 0.95))}
                                for k, c in enumerate(CATEGORIES)}
        print(probe, json.dumps(out["probes"][probe]), flush=True)
    _write("probes.json", out)


def within_project_permutation(y, groups, rng):
    yp = y.copy()
    for g in np.unique(groups):
        idx = np.nonzero(groups == g)[0]
        yp[idx] = rng.permutation(y[idx])
    return yp


def _within_draw(X, y, groups, seed):
    yp = within_project_permutation(y, groups, np.random.default_rng(seed))
    return ovr_auprc(loo_project(X, yp, groups, len(CATEGORIES)), yp, len(CATEGORIES))


def _layout_shuffled_draw(XN, XL, y, groups, seed):
    perm = np.random.default_rng(seed).permutation(len(y))
    return ovr_auprc(loo_project(np.hstack([XN, XL[perm]]), y, groups, len(CATEGORIES)), y, len(CATEGORIES))


def diagnose(n_perm=N_PERM):
    """After the NIO whitespace probe exceeded its null (2026-10-20: diagnosed before going on).
    (a) whitespace-only against a null that permutes labels within each project, which keeps every project's
    category mix: does layout predict beyond project identity? (b) layout + length against a null that permutes
    only the layout rows, length and labels fixed: does layout add anything to length?"""
    from joblib import Parallel, delayed
    recs = records()
    texts = texts_of(recs)
    kept, _, _ = dedup(recs, texts)
    y = np.array([CATEGORIES.index(r["category"]) for r in kept])
    groups = np.array([project_key(r["project"]) for r in kept])
    XL = probe_matrix("whitespace-only", kept, texts)
    XN = probe_matrix("length-only", kept, texts)
    K = len(CATEGORIES)

    def summary(a, null):
        null = np.array(null, float)
        return {c: {"auprc": a[k], "null_mean": float(np.nanmean(null[:, k])),
                    "null_p95": float(np.nanquantile(null[:, k], 0.95)),
                    "p_value": float((1 + (null[:, k] >= a[k]).sum()) / (1 + n_perm)),
                    "above_null_p95": bool(a[k] > np.nanquantile(null[:, k], 0.95))} for k, c in enumerate(CATEGORIES)}

    a_ws = ovr_auprc(loo_project(XL, y, groups, K), y, K)
    within = Parallel(n_jobs=-1)(delayed(_within_draw)(XL, y, groups, SEED + 1000 + i) for i in range(n_perm))
    a_both = ovr_auprc(loo_project(np.hstack([XN, XL]), y, groups, K), y, K)
    shuffled = Parallel(n_jobs=-1)(delayed(_layout_shuffled_draw)(XN, XL, y, groups, SEED + 2000 + i)
                                   for i in range(n_perm))
    out = {"n": len(kept),
           "whitespace_only_within_project_null": summary(a_ws, within),
           "layout_plus_length_layout_shuffled_null": summary(a_both, shuffled),
           "length_only": dict(zip(CATEGORIES, ovr_auprc(loo_project(XN, y, groups, K), y, K))),
           "projects_with_one_category_share": float(np.mean([len(set(y[groups == g])) == 1
                                                              for g in np.unique(groups)]))}
    _write("diagnose.json", out)
    print(json.dumps(out, indent=1))


# ---------------------------------------------------------------- lengths

def lengths():
    from javadoc_truncation import codebert_counter, laya_counter
    recs = records()
    texts = texts_of(recs)
    kept, _, _ = dedup(recs, texts)
    out = {}
    for model, counter in (("codebert", codebert_counter), ("laya-512", laya_counter)):
        total_and_room, _ = counter()
        rows = [(r["category"], *total_and_room(texts[r["test_id"]])) for r in kept]
        out[model] = {c: {"n": sum(1 for k, _, _ in rows if k == c),
                          "median_tokens": float(np.median([n for k, n, _ in rows if k == c])),
                          "p90_tokens": float(np.quantile([n for k, n, _ in rows if k == c], 0.9)),
                          "max_tokens": int(max(n for k, n, _ in rows if k == c)),
                          "truncated": sum(1 for k, n, room in rows if k == c and n > room)}
                      for c in CATEGORIES}
        print(model, json.dumps(out[model]), flush=True)
    _write("lengths.json", out)


# ---------------------------------------------------------------- report

def _fmt(x, nd=3):
    return "—" if x is None else f"{x:.{nd}f}"


def report():
    d, o, s, p, ln = (_load(f) for f in ("dupes.json", "overlap.json", "source.json", "probes.json", "lengths.json"))
    L = ["# ReproFlake validity checks", "",
         f"Tests: {d['tests']} extracted; {d['dropped']} canonical duplicates dropped; {d['kept']} kept "
         f"({len(d['conflicting'])} conflicting groups).", "",
         "## Source by category", "", "| Category | iDoFT | Jira | Repositories |", "|---|---|---|---|"]
    for c in CATEGORIES:
        b = s["by_category_source"][c]
        L.append(f"| {c} | {b['iDoFT']} | {b['Jira']} | {s['repositories_per_category'][c]} |")
    L += ["", "## Duplicates", "", "| Category | Dropped | Kept |", "|---|---|---|"]
    L += [f"| {c} | {d['dropped_by_category'].get(c, 0)} | {d['kept_by_category'].get(c, 0)} |" for c in CATEGORIES]
    L += ["", "## Overlap", "", "| Other dataset | Same model input | Same repository + class + method | Either |"
          " Shared repositories | ReproFlake tests in shared repositories |", "|---|---|---|---|---|---|"]
    for name in ("idoft", "flakebench"):
        x = o[name]
        L.append(f"| {name} | {x['text_matches']} {dict(x['text_matches_by_category'])} | {x['name_matches']} "
                 f"{dict(x['name_matches_by_category'])} | {x['either']} | {x['shared_repositories']} | "
                 f"{sum(x['tests_in_shared_repositories'].values())} |")
    L += ["", "## Surface-feature probes (per category vs rest, leave-one-project-out)", "",
          "| Probe | " + " | ".join(f"{c} AUPRC (null p95)" for c in CATEGORIES) + " |", "|---|" + "---|" * 4]
    for probe, r in p["probes"].items():
        L.append(f"| {probe} | " + " | ".join(f"{_fmt(r[c]['auprc'])} ({_fmt(r[c]['null_p95'])})"
                                              f"{' **>**' if r[c]['above_null_p95'] else ''}" for c in CATEGORIES)
                 + " |")
    L.append("| base rate | " + " | ".join(_fmt(p["base_rates"][c]) for c in CATEGORIES) + " |")
    L += ["", "## Tokens and truncation at 512", "", "| Model | " + " | ".join(f"{c} median / truncated"
                                                                          for c in CATEGORIES) + " |",
          "|---|" + "---|" * 4]
    for model, r in ln.items():
        L.append(f"| {model} | " + " | ".join(f"{r[c]['median_tokens']:.0f} / {r[c]['truncated']} of {r[c]['n']}"
                                              for c in CATEGORIES) + " |")
    (OUT / "checks.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    {"dupes": dupes, "overlap": overlap, "source": source, "probes": probes, "diagnose": diagnose,
     "lengths": lengths, "report": report}[sys.argv[1]]()
