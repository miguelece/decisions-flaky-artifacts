"""Detection confidence when the cause isn't in the test, by IDoFT root-cause category (project decisions of
2026-11-03).

The independent label is IDoFT's own root-cause category, from FlakyFix's IDoFT snapshot
(`Data/Idoft_data-23_oct_2023.csv`, column `Category`), matched as the fix-category analysis matches (project key,
class, method). The rule was fixed before any agreement was computed (project decision, 2026-11-03), on tests with
exactly one category:
* cause in another test: OD, OD-Vic, OD-Brit;
* cause in the test itself: NIO;
* ID (unspecified library behaviour; the cause may be in the test or in production code): its own group, outside
  the binary; every other category, and every test with several, is left out and counted.
The regex is the worked examples' (`scripts/examples.py::cues` over `model_input`): `NOTHING` = "nothing visible",
anything else "cue visible".

Pool: the labelling sheet's (`root_cause_sheet.py::pool`): IDoFT flaky tests in the frozen folds, less the 87 whose
code also appears with the other label (project decision, 2026-11-02). FlakyFix: the pool's tests in the
fix-category mapping (`results/fix_categories/mapping.csv`).

1. Agreement: regex "nothing visible" against "in another test", "cue visible" against "in the test itself", on the
   pool's binary tests: raw agreement and Cohen's kappa, with project-clustered intervals; the ID group's regex split
   beside it.
2. Confidence, per model: mean Platt P(flaky) and recall at the 15.3% budget in each group, and the difference
   (not-visible group minus visible group), by regex group and by category group, on the pool and on FlakyFix.
   * Platt: refitted per fold on that fold's validation ids (trained runs as `fix_categories.py::run_probs`;
     hosted as `hosted_zeroshot_score.py::pooled_detection`). The two baselines are logistic regressions, shown as fitted.
   * Recall: each model flags the lowest 15.3% of its Platt P(flaky) over every IDoFT test (the non-flaky share,
     565 of 3,693; project decision, 2026-10-26; ties by `examples.py::flags`); a flaky test is caught when not flagged.
   * Intervals: 1,000 project resamples (`project_resamples`, seed 20261013) of the compared tests, 95% percentile; a
     trained model's statistic is the mean over its seeds on each resample, with k/3 seeds whose own interval
     excludes zero in the direction of the seed mean. Holm within each table, over the trained and hosted models
     (baselines descriptive), on two-sided bootstrap p-values (`top_pairs.py::p_two_sided`). The rerun-noise
     analysis set no threshold for these statistics, so "meaningful" here is the interval, 3/3 and Holm only.

    python scripts/root_cause.py      # -> results/root_cause/{root_cause.json, root_cause.md, groups.csv}
"""
import csv
import importlib.util
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data.folds import load_folds, project_key  # noqa: E402
from src.data.inputs import model_input  # noqa: E402
from src.eval.bootstrap import N_RESAMPLES, project_resamples  # noqa: E402
from src.pipeline import LOADERS  # noqa: E402

OUT = ROOT / "results" / "root_cause"
SNAPSHOT = ROOT / "data/raw/flakyfix/FlakyFix_ReplicationPackage/FlakyFix_ReplicationPackage/Data/Idoft_data-23_oct_2023.csv"
FIX_MAPPING = ROOT / "results" / "fix_categories" / "mapping.csv"
OUTSIDE, INSIDE, ID = "in another test", "in the test itself", "ID (undetermined)"
RULE = {"OD": OUTSIDE, "OD-Vic": OUTSIDE, "OD-Brit": OUTSIDE, "NIO": INSIDE, "ID": ID}
NOT_VISIBLE, VISIBLE = "nothing visible", "cue visible"
METRICS = ("platt", "recall")
SMALL = 10


def _module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- labels

def snapshot_categories(path=SNAPSHOT):
    """(project key, class, method) -> IDoFT categories, from FlakyFix's IDoFT snapshot. A cell can hold several
    (`NDOD;NOD`); each counts, so such a test has several categories."""
    snap = pd.read_csv(path)
    out = defaultdict(set)
    for url, fqn, cat in zip(snap["Project URL"], snap["Fully-Qualified Test Name (packageName.ClassName.methodName)"],
                             snap["Category"]):
        parts = str(fqn).split(".")
        if len(parts) >= 2:
            key = (project_key(str(url).rstrip("/").split("/")[-1]), parts[-2], parts[-1])
            out[key].update(c.strip() for c in str(cat).split(";") if c.strip())
    return out


def category_group(cats):
    """The rule: one category only, then RULE; None for no category, several, or one the rule leaves out."""
    if len(cats) != 1:
        return None
    return RULE.get(next(iter(cats)))


def regex_group(text, examples):
    return NOT_VISIBLE if examples.cues(text)[0][0] == examples.NOTHING else VISIBLE


def label_pool(recs, examples, snap):
    """[{test_id, project, regex, categories, category_group}] in test-id order."""
    rows = []
    for t in sorted(recs):
        r = recs[t]
        cats = snap.get((project_key(r["project"]), r["class_name"], r["method_name"]), set())
        rows.append({"test_id": t, "project": project_key(r["project"]),
                     "regex": regex_group(str(model_input(r)), examples),
                     "categories": ";".join(sorted(cats)), "category_group": category_group(cats) or ""})
    return rows


# ---------------------------------------------------------------- agreement

def kappa(a, b):
    """(agreement, Cohen's kappa) of two boolean arrays."""
    return weighted_kappa(a, b, np.ones(len(a)))


def weighted_kappa(a, b, w):
    """`kappa` with each test counted w[i] times (a project resample)."""
    a, b, w = np.asarray(a, bool), np.asarray(b, bool), np.asarray(w, float)
    n = w.sum()
    if n == 0:
        return np.nan, np.nan
    po = w @ (a == b) / n
    pa, pb = w @ a / n, w @ b / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return float(po), float((po - pe) / (1 - pe)) if pe < 1 else np.nan


def agreement(rows):
    """Regex against the binary category label on the pool's binary tests, with project intervals."""
    stats = _module("writeup_statistics")
    b = [r for r in rows if r["category_group"] in (OUTSIDE, INSIDE)]
    regex_nv = np.array([r["regex"] == NOT_VISIBLE for r in b])
    outside = np.array([r["category_group"] == OUTSIDE for r in b])
    po, k = kappa(regex_nv, outside)
    draws = [weighted_kappa(regex_nv, outside, np.bincount(i, minlength=len(b)))
             for i in project_resamples([r["project"] for r in b])]
    table = Counter((r["category_group"], r["regex"]) for r in rows if r["category_group"])
    return {"n": len(b), "agreement": stats.interval(po, [d[0] for d in draws]),
            "kappa": stats.interval(k, [d[1] for d in draws]),
            "table": {g: {x: table[g, x] for x in (NOT_VISIBLE, VISIBLE)} for g in (OUTSIDE, INSIDE, ID)}}


# ---------------------------------------------------------------- scores

def model_scores(examples, fix_categories, zeroshot):
    """({name: {seed: {test_id: Platt P(flaky)}}}, kind, every IDoFT id, flaky ids): the usefulness analysis's IDoFT
    models."""
    usefulness = examples._module("usefulness")
    ids, y, _, _ = usefulness.detection_panel("idoft")
    by_id = {r["test_id"]: r for r in LOADERS["idoft"]()}
    folds = load_folds("idoft")
    out, kind = {}, {}
    for family, name, src in usefulness.DETECTION["idoft"]:
        if src[0] == "run":
            per = {}
            for s in src[3]:
                p = fix_categories.run_probs(src[1], s)
                if p is None or set(p) != set(ids):
                    raise ValueError(f"{src[1]} seed {s}: predictions do not cover the IDoFT panel")
                per[str(s)] = {t: v[1] for t, v in p.items()}
            out[name], kind[name] = per, "trained" if len(per) > 1 else "trained, one seed"
        elif src[0] == "hosted":
            ans, _ = zeroshot.answers(src[1], zeroshot.OUT)
            hid, P = zeroshot.pooled_detection(src[1], src[2], ans, by_id, folds)
            out[name], kind[name] = {"zero-shot": dict(zip(hid, P["platt"].tolist()))}, "hosted"
        else:
            out[name], kind[name] = {"fit": usefulness.csv_scores(src[1])}, "baseline"
    return out, kind, ids, [t for t, v in zip(ids, y) if v == 1]


def caught(score, ids, budget, examples):
    """{test_id: not in the lowest `budget` share}: a flaky test the model keeps on the flaky side."""
    flagged = examples.flags(score, ids, budget, side="bottom")
    return {t: not f for t, f in flagged.items()}


# ---------------------------------------------------------------- comparisons

def group_means(x, mask, W):
    """Weighted mean of x over `mask` on every row of W (NaN where the group has no weight)."""
    den = W @ mask
    return np.divide(W @ (x * mask), den, out=np.full(len(W), np.nan), where=den > 0)


def compare(per_seed, a_mask, b_mask, W):
    """Per seed and as the seed mean: group means and difference (a - b) on the full set and on every resample row."""
    full = np.ones((1, len(a_mask)))
    out = {}
    for s, x in per_seed.items():
        ma, mb = group_means(x, a_mask, full)[0], group_means(x, b_mask, full)[0]
        out[s] = {"a": (ma, group_means(x, a_mask, W)), "b": (mb, group_means(x, b_mask, W))}
    return out


def summarize(per, pairs, stats):
    seeds = list(per)
    def mean_of(part):
        return (float(np.mean([per[s][part][0] for s in seeds])),
                np.mean(np.stack([per[s][part][1] for s in seeds]), axis=0))
    (pa, da), (pb, db) = mean_of("a"), mean_of("b")
    diff = stats.interval(pa - pb, da - db)
    k = None
    if len(seeds) > 1:
        sign = np.sign(pa - pb)
        k = 0
        for s in seeds:
            d = stats.interval(per[s]["a"][0] - per[s]["b"][0], per[s]["a"][1] - per[s]["b"][1])
            k += bool(d["lo"] > 0) if sign > 0 else bool(d["hi"] < 0)
    return {"a": stats.interval(pa, da), "b": stats.interval(pb, db), "difference": diff, "k": k, "n_seeds": len(seeds),
            "p": pairs.p_two_sided(da - db)}


def table(rows, scores, kind, caught_by, pairs, stats, a_label, b_label, key):
    """One comparison (a_label against b_label on `key`) over every model, both metrics."""
    keep = [r for r in rows if r[key] in (a_label, b_label)]
    ids = [r["test_id"] for r in keep]
    a_mask = np.array([r[key] == a_label for r in keep], float)
    b_mask = 1.0 - a_mask
    n = len(ids)
    W = np.stack([np.bincount(i, minlength=n) for i in project_resamples([r["project"] for r in keep])]).astype(float)
    out = {"n_a": int(a_mask.sum()), "n_b": int(b_mask.sum()), "a": a_label, "b": b_label, "metrics": {}}
    for metric in METRICS:
        rows_m = {}
        for model, per_seed in scores.items():
            src = per_seed if metric == "platt" else caught_by[model]
            xs = {s: np.array([float(v[t]) for t in ids]) for s, v in src.items()}
            rows_m[model] = summarize(compare(xs, a_mask, b_mask, W), pairs, stats)
            rows_m[model]["kind"] = kind[model]
        tested = [m for m in rows_m if kind[m] != "baseline"]
        adj = pairs.holm([rows_m[m]["p"] for m in tested])
        for m, p in zip(tested, adj):
            rows_m[m]["holm"] = p
            rows_m[m]["verdict"] = verdict(rows_m[m])
        out["metrics"][metric] = rows_m
    out["flag_small"] = min(out["n_a"], out["n_b"]) < SMALL
    return out


def verdict(r):
    """'lower' / 'higher' (the not-visible group against the visible one) when the interval excludes zero, every
    seed agrees (trained, more than one seed) and Holm's p < 0.05; otherwise 'not shown'."""
    d = r["difference"]
    side = "lower" if d["hi"] < 0 else "higher" if d["lo"] > 0 else None
    if side is None or (r["k"] is not None and r["k"] < r["n_seeds"]) or r.get("holm") is None or r["holm"] >= 0.05:
        return "not shown"
    return side


# ---------------------------------------------------------------- main

def main(out=OUT):
    examples, fix_categories, zeroshot, pairs, stats, sheet = (
        _module(m) for m in ("examples", "fix_categories", "hosted_zeroshot_score", "top_pairs", "writeup_statistics",
                             "root_cause_sheet"))
    recs, pool_counts = sheet.pool(examples, sheet.already_read())
    rows = label_pool(recs, examples, snapshot_categories())
    with open(FIX_MAPPING, encoding="utf-8", newline="") as f:
        flakyfix_all = {r["test_id"] for r in csv.DictReader(f)}
    for r in rows:
        r["flakyfix"] = int(r["test_id"] in flakyfix_all)

    scores, kind, ids, flaky = model_scores(examples, fix_categories, zeroshot)
    budget = 1 - len(flaky) / len(ids)
    caught_by = {m: {s: caught(v, ids, budget, examples) for s, v in per.items()} for m, per in scores.items()}

    ff_rows = [r for r in rows if r["flakyfix"]]
    tables = {
        "pool_regex": table(rows, scores, kind, caught_by, pairs, stats, NOT_VISIBLE, VISIBLE, "regex"),
        "pool_category": table(rows, scores, kind, caught_by, pairs, stats, OUTSIDE, INSIDE, "category_group"),
        "flakyfix_regex": table(ff_rows, scores, kind, caught_by, pairs, stats, NOT_VISIBLE, VISIBLE, "regex"),
        "flakyfix_category": table(ff_rows, scores, kind, caught_by, pairs, stats, OUTSIDE, INSIDE,
                                   "category_group"),
    }
    id_rows = [r for r in rows if r["category_group"] == ID]
    id_means = {}
    for model, per in scores.items():
        id_means[model] = {
            "platt": float(np.mean([np.mean([per[s][r["test_id"]] for r in id_rows]) for s in per])),
            "recall": float(np.mean([np.mean([caught_by[model][s][r["test_id"]] for r in id_rows]) for s in per]))}

    result = {
        "pool": pool_counts, "n_ids": len(ids), "n_flaky": len(flaky), "budget": budget, "resamples": N_RESAMPLES,
        "categorised": sum(bool(r["categories"]) for r in rows),
        "single_category": sum(r["categories"] != "" and ";" not in r["categories"] for r in rows),
        "groups": dict(Counter(r["category_group"] or "(left out)" for r in rows)),
        "regex_groups": dict(Counter(r["regex"] for r in rows)),
        "flakyfix": {"mapped": len(flakyfix_all), "in_pool": len(ff_rows)},
        "agreement": agreement(rows), "agreement_flakyfix": agreement(ff_rows),
        "tables": tables, "id_group": {"n": len(id_rows), "means": id_means}, "kind": kind,
    }
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "groups.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["test_id", "project", "regex", "categories", "category_group", "flakyfix"])
        w.writeheader()
        w.writerows(rows)
    (out / "root_cause.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    (out / "root_cause.md").write_text(render(result) + "\n", encoding="utf-8")
    print(render(result))
    return result


# ---------------------------------------------------------------- report

def c(s, nd=3, sign=False):
    if s is None or s.get("point") is None:
        return "—"
    f = f"{{:{'+' if sign else ''}.{nd}f}}"
    return f"{f.format(s['point'])} [{f.format(s['lo'])}, {f.format(s['hi'])}]" + (f" †{s['dropped']}" if s.get("dropped") else "")


TITLES = {"pool_regex": "IDoFT pool, by regex", "pool_category": "IDoFT pool, by IDoFT category",
          "flakyfix_regex": "FlakyFix tests, by regex", "flakyfix_category": "FlakyFix tests, by IDoFT category"}


def render(r):
    a, g = r["agreement"], r["groups"]
    L = ["# Detection confidence when the cause isn't in the test", "",
         "`python scripts/root_cause.py`. Pool: IDoFT flaky tests in the frozen folds, less the 87 whose code also "
         f"appears with the other label ({r['pool']['eligible']} tests). Independent label: IDoFT's own root-cause "
         "category (FlakyFix's IDoFT snapshot), one category per test: OD, OD-Vic and OD-Brit = cause in another "
         "test; NIO = cause in the test itself; ID kept apart; the rest left out. Regex: the worked examples' cue "
         "catalogue over the model input. Point [95% project-cluster interval], 1,000 resamples; trained models: mean "
         "over seeds, k/3 "
         "seeds agreeing. †n: resamples dropped as undefined.", "",
         f"Categorised: {r['categorised']} of {r['pool']['eligible']} ({r['single_category']} with one category). "
         f"Groups: {g.get(OUTSIDE, 0)} in another test, {g.get(INSIDE, 0)} in the test itself, {g.get(ID, 0)} ID, "
         f"{g.get('(left out)', 0)} left out. Regex: {r['regex_groups'].get(NOT_VISIBLE, 0)} nothing visible, "
         f"{r['regex_groups'].get(VISIBLE, 0)} cue visible.", "",
         "## 1. Does the regex find the cause's location?", "",
         f"On the {a['n']} tests with a binary label, regex \"nothing visible\" against \"in another test\": "
         f"agreement {c(a['agreement'])}, Cohen's kappa {c(a['kappa'], sign=True)}.", "",
         "| IDoFT category group | Regex: nothing visible | Regex: cue visible |", "|---|---|---|"]
    for grp in (OUTSIDE, INSIDE, ID):
        t = a["table"][grp]
        tot = t[NOT_VISIBLE] + t[VISIBLE]
        L.append(f"| {grp} | {t[NOT_VISIBLE]} ({t[NOT_VISIBLE] / tot:.0%}) | {t[VISIBLE]} ({t[VISIBLE] / tot:.0%}) |"
                 if tot else f"| {grp} | 0 | 0 |")
    af = r["agreement_flakyfix"]
    L += ["", f"FlakyFix tests ({r['flakyfix']['in_pool']} in the pool of {r['flakyfix']['mapped']} mapped; "
              f"{af['n']} with a binary label): agreement {c(af['agreement'])}, kappa {c(af['kappa'], sign=True)}.", "",
          "## 2. Confidence by group", "",
          f"Mean Platt P(flaky) and recall (share of the group's flaky tests not among the lowest {r['budget']:.1%} "
          "of the model's Platt P(flaky) over all IDoFT tests). Difference = the not-visible group minus the visible "
          "group (regex: nothing visible minus cue visible; category: in another test minus in the test itself). "
          "Verdict: lower / higher when the interval excludes zero, every seed agrees and Holm's p < 0.05 within the "
          "table (baselines not tested).", ""]
    for key, t in r["tables"].items():
        small = " ⚠ a group under 10 tests" if t["flag_small"] else ""
        L += [f"### {TITLES[key]}: {t['a']} ({t['n_a']}) against {t['b']} ({t['n_b']}){small}", ""]
        for metric, rows in t["metrics"].items():
            L += [f"**{'Mean Platt P(flaky)' if metric == 'platt' else 'Recall at the budget'}**", "",
                  f"| Model | {t['a']} | {t['b']} | Difference | k | Holm p | Verdict |", "|---|---|---|---|---|---|---|"]
            for model, x in rows.items():
                k = f"{x['k']}/{x['n_seeds']}" if x["k"] is not None else ""
                hp = f"{x['holm']:.3f}" if x.get("holm") is not None else ""
                L.append(f"| {model} | {c(x['a'])} | {c(x['b'])} | {c(x['difference'], sign=True)} | {k} | {hp} | "
                         f"{x.get('verdict', '(baseline)')} |")
            L.append("")
    L += [f"### ID group ({r['id_group']['n']} tests, point values)", "", "| Model | Mean Platt P(flaky) | Recall |",
          "|---|---|---|"]
    for model, m in r["id_group"]["means"].items():
        L.append(f"| {model} | {m['platt']:.3f} | {m['recall']:.3f} |")
    return "\n".join(L)


if __name__ == "__main__":
    main()
