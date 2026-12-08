"""Write-up A27 [P7, C-20]: how much of each result a few projects carry.

Per dataset, the top 5 projects (by `project_key`) and the share of the total each holds:

* **FlakeBench and IDoFT detection:** by flaky tests; by Kev-4B's and Jev's top-5% hits (flaky tests in the top 5%
  of the pooled ranking of raw P(flaky); the tied group at the cut counts in proportion, as `F6.Budget`; Kev-4B is the
  mean over seeds 42-44). Rows are F6's: FlakeBench "Kev-4B (binary head)" and "Jev (six-way P(flaky))", IDoFT
  "Kev-4B" and "Jev".
* **FlakeBench categorization** (the 276 flaky tests): by flaky tests and by correct top-1 cause (raw, F4's models;
  a tie with the true cause counts in proportion, as `F6.topk_stats`).
* **E9's 438 tests** (IDoFT flaky tests matched to FlakyFix, `results/fix_categories/mapping.csv`): by tests and by Kev-4B's
  detections (E9's rule: Platt P(flaky) >= 0.5, E9's `kev4b_idoft_xfb` runs, mean over seeds). E9 has no Jev arm. Also,
  per fix category with at least 10 tests, the share its largest project holds.

Drop-one: for each of the top 3 projects of every list above, the change when that project's tests are left out
(weight 0, nothing refitted): detection, fold-averaged AUPRC (`A22.fold_mean_ap`); categorization, flaky-only
macro-F1 (`F4.Scorer`) and top-1; E9, the share detected and the mean Platt P(flaky) over the 438.

Before reporting, the loaded scores are checked against the published values to 1e-9: fold-averaged AUPRC (A9), top-5%
recall (F6), flaky-only macro-F1 (F4) and top-1 (F6).

    python scripts/concentration.py      # -> results/concentration/a27.{json,md}
"""
import csv
import importlib.util
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

OUT = ROOT / "results" / "concentration"
A9_JSON = ROOT / "results" / "fold_detection" / "fold_detection.json"
F4_JSON = ROOT / "results" / "per_category" / "per_category.json"
F6_JSON = ROOT / "results" / "usefulness" / "usefulness.json"
MAPPING = ROOT / "results" / "fix_categories" / "mapping.csv"
DETECTION = {"flakebench": {"Kev-4B": "Kev-4B (binary head)", "Jev": "Jev (six-way P(flaky))"},
             "idoft": {"Kev-4B": "Kev-4B", "Jev": "Jev"}}
E9_RUN = "kev4b_idoft_xfb"
BUDGET = 0.05
TOP, DROP = 5, 3
SMALL = 10
CHECK_TOL = 1e-9
SEEDS = (42, 43, 44)


def _module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- per-test credit

def inclusion(score, frac):
    """Each test's share inside the top `frac` of the ranking by `score` (unit weights): 1 above the cut, 0 below,
    and the tied group at the cut in proportion, so `(inclusion * y).sum()` equals `F6.Budget.found(y, 1, frac)`."""
    score = np.asarray(score, float)
    order = np.argsort(-score, kind="mergesort")
    s = score[order]
    last = np.r_[np.nonzero(np.diff(s))[0], len(s) - 1]
    W = (last + 1).astype(float)
    n = frac * len(s)
    g = int(np.searchsorted(W, n, side="left"))
    W0 = W[g - 1] if g > 0 else 0.0
    gw = W[g] - W0
    out = np.zeros(len(s))
    start = int(W0)
    out[order[:start]] = 1.0
    if gw > 0:
        out[order[start:int(W[g])]] = (n - W0) / gw
    return out


def top1_credit(P, y, cats):
    """Per test, the expected top-1 credit over the `cats` columns (0 for a label outside `cats`), as F6."""
    S = np.asarray(P, float)[:, cats]
    inside = np.isin(y, cats)
    sy = S[np.arange(len(y)), [cats.index(v) if v in cats else 0 for v in y]]
    a = (S > sy[:, None]).sum(1)
    b = (S == sy[:, None]).sum(1)
    return np.where(inside, np.clip((1 - a) / b, 0.0, 1.0), 0.0)


# ---------------------------------------------------------------- concentration

def top_projects(groups, credit, k=TOP):
    """[{project, value, share}] of the k projects with the largest summed credit (ties by name), and the total."""
    tot = defaultdict(float)
    for g, c in zip(groups, credit):
        tot[g] += float(c)
    total = float(sum(tot.values()))
    order = sorted(tot, key=lambda g: (-tot[g], g))[:k]
    rows = [{"project": g, "value": tot[g], "share": tot[g] / total if total > 0 else None} for g in order]
    return {"rows": rows, "total": total, "projects": sum(v > 0 for v in tot.values()),
            "top_share": sum(r["value"] for r in rows) / total if total > 0 else None}


def drop_one(projects, groups, stat):
    """{project: stat without it - stat with all} for each project, `stat(w)` over unit weights."""
    ones = np.ones(len(groups))
    base = stat(ones)
    out = {}
    for p in projects:
        w = ones * (groups != p)
        v = stat(w)
        out[p] = {"without": v, "change": None if v is None or base is None else v - base}
    return {"all": base, "projects": out}


def seed_mean(fns):
    def f(w):
        v = [fn(w) for fn in fns]
        return None if any(x is None for x in v) else float(np.mean(v))
    return f


# ---------------------------------------------------------------- datasets

def detection(dataset, F6, A22, E13, checks):
    ids, y, groups, fold = F6.detection_panel(dataset)
    folds = sorted(np.unique(fold).tolist())
    a9 = json.loads(A9_JSON.read_text(encoding="utf-8"))[dataset]["models"]
    f6 = json.loads(F6_JSON.read_text(encoding="utf-8"))["detection"][dataset]["models"]
    lists = {"flaky tests": top_projects(groups, y)}
    stats = {}
    for short, name in DETECTION[dataset].items():
        src = next(s for _, n, s in F6.DETECTION[dataset] if n == name)
        if src[0] == "run":
            scores = [np.array([m[t] for t in ids], float) for m in (F6.run_scores(src[1], src[2], s) for s in src[3])]
        else:
            m = F6.hosted_scores(src[1], src[2], E13)
            scores = [np.array([m[t] for t in ids], float)]
        hits = np.mean([inclusion(s, BUDGET) * y for s in scores], axis=0)
        lists[f"{short} top-5% hits"] = top_projects(groups, hits)
        rankings = [F6.per_category.Ranking(s) for s in scores]
        stats[short] = seed_mean([(lambda r: lambda w: A22.fold_mean_ap(r, y, w, fold, folds))(r) for r in rankings])
        checks.append((dataset, name, "fold-averaged AUPRC", stats[short](np.ones(len(ids))),
                       a9[name]["values"]["auprc_fold"]["point"]))
        checks.append((dataset, name, "top-5% recall", float(hits.sum() / y.sum()), f6[name]["top5|recall"]["point"]))
    drop = sorted({r["project"] for L in lists.values() for r in L["rows"][:DROP]})
    return {"n": len(ids), "n_flaky": int(y.sum()), "lists": lists,
            "drop_one": {short: drop_one(drop, groups, f) for short, f in stats.items()},
            "folds_of": {p: sorted({int(k) for k in fold[groups == p]}) for p in drop}}


def categorization(F4, F6, checks):
    panel, by_id, folds = F4.flakebench_panel()
    models = F4.flakebench_models(panel, by_id, folds, default=False)
    f4 = json.loads(F4_JSON.read_text(encoding="utf-8"))["datasets"]["FlakeBench"]["models"]
    f6 = json.loads(F6_JSON.read_text(encoding="utf-8"))["categorization"]["FlakeBench"]["models"]
    fl = panel.flaky
    groups = panel.groups
    lists = {"flaky tests": top_projects(groups[fl], np.ones(fl.sum()))}
    stats = {}
    flaky_w = fl.astype(float)
    for name in ("Kev-4B", "Jev"):
        Ps = [d["raw"] for d in models[name]["per_seed"].values()]
        credit = np.mean([top1_credit(P, panel.y, panel.cats) for P in Ps], axis=0)
        lists[f"{name} correct top-1"] = top_projects(groups[fl], credit[fl])
        scorers = [F4.Scorer(panel, P) for P in Ps]
        stats[name, "macro_f1"] = seed_mean([(lambda s: lambda w: s.stats(w)["macro_f1"])(s) for s in scorers])
        stats[name, "top1"] = seed_mean([(lambda P: lambda w: F6.topk_stats(P, panel.y, panel.cats, flaky_w, w)["top1"])(P)
                                         for P in Ps])
        ones = np.ones(len(panel.ids))
        checks.append(("flakebench", name, "flaky-only macro-F1", stats[name, "macro_f1"](ones),
                       f4[name]["raw"]["macro_f1"]["point"]))
        checks.append(("flakebench", name, "top-1", stats[name, "top1"](ones), f6[name]["raw"]["top1"]["point"]))
        checks.append(("flakebench", name, "top-1 credit", float(credit[fl].mean()), f6[name]["raw"]["top1"]["point"]))
    drop = sorted({r["project"] for L in lists.values() for r in L["rows"][:DROP]})
    return {"n_flaky": int(fl.sum()), "lists": lists,
            "drop_one": {f"{n} {s}": drop_one(drop, groups, f) for (n, s), f in stats.items()},
            "folds_of": {p: sorted({int(k) for k in panel.fold[groups == p]}) for p in drop}}


def e9(F6, E9):
    ids, y, groups, fold = F6.detection_panel("idoft")
    pos = {t: i for i, t in enumerate(ids)}
    members, cats = [], defaultdict(list)
    with open(MAPPING, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["test_id"] in pos:
                members.append(pos[r["test_id"]])
                for c in filter(None, r["categories"].split(";")):
                    cats[c].append(pos[r["test_id"]])
    m = np.array(sorted(set(members)))
    ps = []
    for s in SEEDS:
        pr = E9.run_probs(E9_RUN, s)
        ps.append(np.array([pr[t][1] for t in ids], float))
    detected = np.mean([(p >= 0.5).astype(float) for p in ps], axis=0)
    g = groups[m]
    lists = {"tests": top_projects(g, np.ones(len(m))), "Kev-4B detections (Platt P >= 0.5)": top_projects(g, detected[m])}
    sub = np.zeros(len(ids))
    sub[m] = 1.0

    def wmean(v):
        return lambda w: (float(np.sum(w * sub * v) / np.sum(w * sub)) if np.sum(w * sub) > 0 else None)
    stats = {"share detected": wmean(detected), "mean Platt P(flaky)": wmean(np.mean(ps, axis=0))}
    drop = sorted({r["project"] for L in lists.values() for r in L["rows"][:DROP]})
    by_cat = {}
    for c, ix in sorted(cats.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        if len(ix) < SMALL:
            continue
        t = top_projects(groups[np.array(ix)], np.ones(len(ix)), k=1)
        by_cat[c] = {"n": len(ix), "largest": t["rows"][0]["project"], "share": t["rows"][0]["share"],
                     "projects": t["projects"]}
    return {"n": int(len(m)), "lists": lists, "drop_one": {k: drop_one(drop, groups, f) for k, f in stats.items()},
            "folds_of": {p: sorted({int(k) for k in fold[m][g == p]}) for p in drop}, "categories": by_cat}


# ---------------------------------------------------------------- report

def pct(x):
    return "—" if x is None else f"{100 * x:.1f}%"


def lists_table(lists, unit):
    names = list(lists)
    L = ["| Rank | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
    for i in range(TOP):
        cells = []
        for n in names:
            rows = lists[n]["rows"]
            if i < len(rows):
                r = rows[i]
                v = f"{r['value']:.0f}" if float(r["value"]).is_integer() else f"{r['value']:.1f}"
                cells.append(f"{r['project']}: {v} ({pct(r['share'])})")
            else:
                cells.append("")
        L.append(f"| {i + 1} | " + " | ".join(cells) + " |")
    num = lambda x: f"{x:,.0f}" if float(x).is_integer() else f"{x:,.1f}"
    L.append("| Top 5 together | " + " | ".join(f"{pct(lists[n]['top_share'])} of {num(lists[n]['total'])} {unit} "
                                                f"over {lists[n]['projects']} projects" for n in names) + " |")
    return L


def drop_table(drop, folds_of, what):
    names = list(drop)
    L = [f"Drop-one change in {what} (value with every project: " +
         "; ".join(f"{n} {drop[n]['all']:.3f}" for n in names) + ").", "",
         "| Project left out | Test fold | " + " | ".join(names) + " |", "|---|---|" + "---|" * len(names)]
    for p in drop[names[0]]["projects"]:
        cells = []
        for n in names:
            c = drop[n]["projects"][p]["change"]
            cells.append("—" if c is None else f"{c:+.3f}")
        fo = ", ".join(map(str, folds_of[p]))
        L.append(f"| {p} | {fo} | " + " | ".join(cells) + " |")
    return L


def max_abs(drop):
    return max(abs(v["change"]) for d in drop.values() for v in d["projects"].values() if v["change"] is not None)


def sentences(r):
    out = {}
    for ds, name in (("flakebench", "FlakeBench"), ("idoft", "IDoFT")):
        d = r[ds]
        fl, kev, jev = d["lists"]["flaky tests"], d["lists"]["Kev-4B top-5% hits"], d["lists"]["Jev top-5% hits"]
        k0, j0 = kev["rows"][0]["project"], jev["rows"][0]["project"]
        lead = f"{k0} leads both" if k0 == j0 else f"led by {k0} and {j0}"
        out[ds] = (f"On {name}, the five projects with the most flaky tests hold {pct(fl['top_share'])} of the "
                   f"{d['n_flaky']:,} flaky tests ({fl['rows'][0]['project']} alone {pct(fl['rows'][0]['share'])}); "
                   f"each model's five leading projects supply {pct(kev['top_share'])} of Kev-4B's top-5% hits and "
                   f"{pct(jev['top_share'])} of Jev's ({lead}), and leaving out any one of the projects at the top of "
                   f"these lists moves fold-averaged AUPRC by at most {max_abs(d['drop_one']):.3f}.")
    c = r["categorization"]
    fl, kev = c["lists"]["flaky tests"], c["lists"]["Kev-4B correct top-1"]
    f1 = {k: v for k, v in c["drop_one"].items() if k.endswith("macro_f1")}
    out["categorization"] = (f"For FlakeBench categorization, the five projects with the most flaky tests hold "
                             f"{pct(fl['top_share'])} of the {c['n_flaky']} flaky tests and Kev-4B's top five supply "
                             f"{pct(kev['top_share'])} of its correct top-1 causes; leaving out any one of the top "
                             f"projects moves flaky-only macro-F1 by at most {max_abs(f1):.3f}.")
    e = r["e9"]
    t = e["lists"]["tests"]
    held = [f"{c} {pct(v['share'])} from {v['largest']}" for c, v in e["categories"].items() if v["share"] >= 0.5]
    out["e9"] = (f"E9's {e['n']} FlakyFix tests come from {t['projects']} projects, the top five holding "
                 f"{pct(t['top_share'])} ({t['rows'][0]['project']} {pct(t['rows'][0]['share'])}); among fix categories "
                 f"with at least {SMALL} tests, one project holds at least half of " + "; ".join(held)
                 + ". Leaving out any one top project moves Kev-4B's share detected by at most "
                 f"{max(abs(v['change']) for v in e['drop_one']['share detected']['projects'].values()):.3f}.")
    return out


def report(r):
    L = ["# A27: project concentration", "",
         "Top 5 projects per measure, with the share of the total each holds, and the change when one of the top 3 of "
         "any list is left out (weight 0, nothing refitted). Top-5% hits: flaky tests in the top 5% of the pooled "
         "ranking of raw P(flaky), the tied group at the cut in proportion; Kev-4B is the mean over seeds 42-44. "
         f"Loaded scores checked against the published values: largest difference {r['check']:.1e}.", ""]
    for ds, name in (("flakebench", "FlakeBench detection"), ("idoft", "IDoFT detection")):
        d = r[ds]
        L += [f"## {name}", "", f"{d['n']:,} tests, {d['n_flaky']:,} flaky.", ""]
        L += lists_table(d["lists"], "tests") + [""]
        L += drop_table(d["drop_one"], d["folds_of"], "fold-averaged AUPRC") + [""]
        L += [f"*Sentence:* {r['sentences'][ds]}", ""]
    c = r["categorization"]
    L += ["## FlakeBench categorization", "", f"{c['n_flaky']} flaky tests; raw predictions.", ""]
    L += lists_table(c["lists"], "tests") + [""]
    L += drop_table(c["drop_one"], c["folds_of"], "flaky-only macro-F1 and top-1") + [""]
    L += [f"*Sentence:* {r['sentences']['categorization']}", ""]
    e = r["e9"]
    L += ["## E9's FlakyFix tests", "", f"{e['n']} IDoFT flaky tests matched to FlakyFix. Kev-4B: E9's "
          f"`{E9_RUN}` runs, Platt per fold, detection = P(flaky) ≥ 0.5. E9 has no Jev arm.", ""]
    L += lists_table(e["lists"], "tests") + [""]
    L += drop_table(e["drop_one"], e["folds_of"], "Kev-4B's E9 statistics") + [""]
    L += [f"Fix categories with at least {SMALL} tests, and the share their largest project holds:", "",
          "| Category | Tests | Projects | Largest project | Share |", "|---|---|---|---|---|"]
    for cat, v in e["categories"].items():
        L.append(f"| {cat} | {v['n']} | {v['projects']} | {v['largest']} | {pct(v['share'])} |")
    L += ["", f"*Sentence:* {r['sentences']['e9']}", ""]
    return "\n".join(L)


def main(out=OUT):
    F6, A22, F4 = _module("usefulness"), _module("names_in_input"), _module("per_category")
    E13, E9 = _module("hosted_zeroshot_score"), _module("fix_categories")
    checks = []
    r = {"budget": BUDGET}
    for ds in DETECTION:
        r[ds] = detection(ds, F6, A22, E13, checks)
        print(f"{ds} detection", flush=True)
    r["categorization"] = categorization(F4, F6, checks)
    print("categorization", flush=True)
    r["e9"] = e9(F6, E9)
    worst = max(abs(a - b) for *_, a, b in checks)
    for ds, name, what, got, want in checks:
        if abs(got - want) > CHECK_TOL:
            raise SystemExit(f"{ds} {name} {what}: {got} against published {want}")
    r["check"] = worst
    r["checks"] = [{"dataset": ds, "model": n, "what": w, "value": a, "published": b} for ds, n, w, a, b in checks]
    r["sentences"] = sentences(r)
    out.mkdir(parents=True, exist_ok=True)
    (out / "concentration.json").write_text(json.dumps(r, indent=1) + "\n", encoding="utf-8")
    (out / "concentration.md").write_text(report(r), encoding="utf-8")
    for k, s in r["sentences"].items():
        print(f"{k}: {s}")
    return r


if __name__ == "__main__":
    main()
