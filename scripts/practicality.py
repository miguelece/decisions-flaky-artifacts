"""Final report PR: the numbers for "Would a developer use this?" (the working notes "PR").

All on saved predictions; every number names its source.
* Cost per model (A24): training GPU-hours per run, scoring GPU-seconds per 1,000 tests (Kev-4B; the other fine-tuned
  models score inside their training run), hosted dollars per 1,000 tests (request logs: spend / requests).
* False alarms on FlakeBench at review budgets of 1%, 5% and 10% (F6's pooled ranking of the four test folds, ties at
  the cut counted in proportion, `Budget.found`): flaky tests per 100 reviewed, recall, and false alarms per flaky
  test found = (100 - per 100) / per 100 of the seed mean. Fine-tuned models and the baselines on raw scores (F6);
  hosted models on Platt (refitted per fold on validation ids, E13's `pooled_detection`; N2), raw kept in the JSON.
  Beside each row, A25's relabelled labels: the 126 tests labelled non-flaky in FlakeBench and flaky in IDoFT counted
  as flaky.
* IDoFT (85% flaky) at a budget equal to its non-flaky share, 15.3% (565 of 3,693; F5's budget, project decision 2026-11-11):
  the lowest P(flaky) flagged non-flaky. Non-flaky tests found per 100 flagged, their recall, and flaky tests wrongly
  flagged per non-flaky test found.
* Coverage at fixed error (A18's selective-labelling rule) for every A18 model, raw and Platt.
* Break-even cost ratios at flaky shares 3.4-75% (A6, cited as saved); category hints (F6: Kev-4B's top-1 and top-2
  on FlakeBench's flaky tests, raw and BCTS, against the most common training categories); FlakeFlagger's Table III
  counts as framing (4,683 false positives against 583 true flaky), quoted from the project doc.

Intervals (project decision, 2026-11-11: every cited figure): 95% project-clustered bootstrap of the seed mean on F6's
resamples (`project_resamples`, 1,000, seed 20261013), seed SD beside. Coverage resamples draw the same projects for
every seed (one generator per seed, same group set).

Checks (stops otherwise): raw FlakeBench budgets reproduce F6 for every row (point, SD, interval) and the relabelled
ones reproduce A25; IDoFT's raw bottom 1/5/10% reproduce F6; hosted raw scores equal F6's; coverage points and SDs
reproduce A18; the category hints match F6 and the plan (67, 87, 33, 60, 59); the stop rule: Kev-4B's top 5% gives
about 4 false alarms per flaky test found (3.5 to 4.5) at recall 0.29.

    python scripts/practicality.py        # -> results/practicality/{practicality.json, practicality.md, practicality_macros.tex}
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

OUT = ROOT / "results" / "practicality"
A24_JSON = ROOT / "results" / "information_cost" / "information_cost.json"
A6_JSON = ROOT / "results" / "decision_shares" / "decision_shares.json"
A18_JSON = ROOT / "results" / "risk_coverage" / "risk_coverage.json"
A25_JSON = ROOT / "results" / "label_noise" / "label_noise.json"
F6_JSON = ROOT / "results" / "usefulness" / "usefulness.json"
TOL = 1e-9
FB_CUTS = (0.01, 0.05, 0.10)
SHARES = (0.034, 0.10, 0.25, 0.50, 0.75)
STOP_MODEL = "Kev-4B (binary head)"
STOP_ALARMS = (3.5, 4.5)
STOP_RECALL = 0.29
BRIEF_HINTS = {"raw_top1": 67, "raw_top2": 87, "floor_top1": 33, "floor_top2": 60, "bcts_top1": 59}
FLAKEFLAGGER = {"false_positives": 4683, "true_flaky": 583,
                "source": "FlakeFlagger (ICSE 2021), Table III"}
HOSTED_QUESTION = {"flakebench": "category", "idoft": "flaky"}
BARRED = ("issue", "T4", "A22")


def _module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- budget statistics

def budget_stats(budget, target, w, frac):
    """Targets found per 100 flagged and their recall when `budget` flags the top `frac` of the weight."""
    f, n = budget.found(target, w, frac)
    total = float(np.sum(w * target))
    return {"per_100": 100 * f / n if n > 0 else None, "recall": f / total if total > 0 else None}


def alarms(per_100):
    """Wrong flags per target found, from targets found per 100 flagged."""
    return None if per_100 is None or per_100 <= 0 else (100 - per_100) / per_100


def alarm_summary(s):
    """The false-alarm ratio of a per-100 summary: monotone decreasing, so the interval's ends swap."""
    return {"point": alarms(s["point"]), "lo": alarms(s["hi"]), "hi": alarms(s["lo"]),
            "per_seed": {k: alarms(v) for k, v in s["per_seed"].items()}}


def platt_order_kept(raw, cal, fold):
    """Folds in which Platt keeps the raw order (a positive slope); a reversed fold flips that fold's ranking."""
    out = {}
    for k in np.unique(fold):
        m = fold == k
        o = np.argsort(raw[m], kind="mergesort")
        out[str(int(k))] = bool(np.all(np.diff(cal[m][o]) >= -1e-12))
    return out


# ---------------------------------------------------------------- scores

def score_columns(F6, E13, dataset, ids, fold):
    """{name: {"seeds": {seed: score}, "method": raw|platt, "raw": {seed: raw score}}} in F6's row order, plus the
    Platt order check for hosted models."""
    from src.data.folds import load_folds
    from src.pipeline import LOADERS
    by_id = {r["test_id"]: r for r in LOADERS[dataset]()}
    folds = load_folds(dataset)
    cols, order_kept, hosted_raw_bad = {}, {}, []
    for _, name, src in F6.DETECTION[dataset]:
        if src[0] == "run":
            maps = {str(s): F6.run_scores(src[1], src[2], s) for s in src[3]}
            raw = {s: np.array([m[t] for t in ids], float) for s, m in maps.items()}
            cols[name] = {"seeds": raw, "method": "raw", "raw": raw}
        elif src[0] == "hosted":
            f6_raw = F6.hosted_scores(src[1], src[2], E13)
            ans, _ = E13.answers(src[1], E13.OUT)
            pid, probs = E13.pooled_detection(src[1], HOSTED_QUESTION[dataset], ans, by_id, folds)
            at = {t: i for i, t in enumerate(pid)}
            raw = np.array([probs["raw"][at[t]] for t in ids], float)
            cal = np.array([probs["platt"][at[t]] for t in ids], float)
            if np.max(np.abs(raw - np.array([f6_raw[t] for t in ids], float))) > TOL:
                hosted_raw_bad.append(name)
            cols[name] = {"seeds": {"zero-shot": cal}, "method": "platt", "raw": {"zero-shot": raw}}
            order_kept[name] = platt_order_kept(raw, cal, fold)
        else:
            m = F6.csv_scores(src[1])
            raw = {"fit": np.array([m[t] for t in ids], float)}
            cols[name] = {"seeds": raw, "method": "raw", "raw": raw}
    return cols, order_kept, hosted_raw_bad


def summarise(F6, columns, stat, n, resamples):
    """F6's `seed_bootstrap` of `stat(Budget, w)` over the seed columns."""
    from functools import partial
    fns = {s: partial(stat, F6.Budget(v)) for s, v in columns.items()}
    return F6.seed_bootstrap(fns, n, resamples)


def flakebench_budgets(F6, cols, y, y_rel, n, resamples):
    """Per model: {labels: {cut: per_100/recall summaries + alarms}} for the primary score, and raw for checks."""
    def stat(labels, budget, w):
        out = {}
        for frac in FB_CUTS:
            s = budget_stats(budget, labels, w, frac)
            out[f"top{round(100 * frac)}|per_100"], out[f"top{round(100 * frac)}|recall"] = s["per_100"], s["recall"]
        return out

    from functools import partial
    res, raw_res = {}, {}
    for name, c in cols.items():
        res[name] = {"method": c["method"], "seeds": list(c["seeds"])}
        for arm, labels in (("all", y), ("relabelled", y_rel)):
            s = summarise(F6, c["seeds"], partial(stat, labels), n, resamples)
            for frac in FB_CUTS:
                k = f"top{round(100 * frac)}"
                s[f"{k}|alarms_per_found"] = alarm_summary(s[f"{k}|per_100"])
            res[name][arm] = s
            if c["method"] != "raw":
                raw_res.setdefault(name, {})[arm] = summarise(F6, c["raw"], partial(stat, labels), n, resamples)
    return res, raw_res


def idoft_bottom(F6, cols, y, n, resamples, fracs):
    """Per model: non-flaky tests found among the lowest `frac` of P(flaky), per 100 flagged and recall."""
    target = 1 - y

    def stat(budget, w):
        out = {}
        for key, frac in fracs.items():
            s = budget_stats(budget, target, w, frac)
            out[f"{key}|per_100"], out[f"{key}|recall"] = s["per_100"], s["recall"]
        return out

    res = {}
    for name, c in cols.items():
        for which in ("seeds", "raw"):
            neg = {s: -v for s, v in c[which].items()}
            s = summarise(F6, neg, stat, n, resamples)
            for key in fracs:
                s[f"{key}|alarms_per_found"] = alarm_summary(s[f"{key}|per_100"])
            res.setdefault(name, {"method": c["method"], "seeds": list(c["seeds"])})[
                "primary" if which == "seeds" else "raw_score"] = s
    return res


# ---------------------------------------------------------------- coverage (A18) with project intervals

def coverages(conf, correct, risks):
    """Coverage at each risk from one risk curve (`metrics.coverage_at_risk`'s rule)."""
    from src.eval.metrics import risk_coverage
    risk = risk_coverage(conf, correct)
    out = {}
    for e in risks:
        ok = np.nonzero(risk <= e + 1e-12)[0]
        out[e] = float((ok[-1] + 1) / len(risk)) if len(ok) else 0.0
    return out


def coverage_summary(cols, risks, resampler):
    """Seed mean, SD and 95% interval of coverage at each risk. `cols` holds (conf, correct, groups) per seed;
    `resampler(groups)` yields index arrays, one generator per seed, zipped so every seed draws the same projects."""
    from src.eval.metrics import coverage_at_risk
    point = {e: [coverage_at_risk(c, k, e) for c, k, _ in cols] for e in risks}
    draws = {e: [] for e in risks}
    for idxs in zip(*(resampler(g) for _, _, g in cols)):
        per = [coverages(c[i], k[i], risks) for (c, k, _), i in zip(cols, idxs)]
        for e in risks:
            draws[e].append(np.mean([d[e] for d in per]))
    out = {}
    for e in risks:
        lo, hi = np.quantile(draws[e], [0.025, 0.975])
        v = np.asarray(point[e], float)
        out[f"{e:g}"] = {"point": float(v.mean()), "sd": float(v.std(ddof=1)) if len(v) > 1 else None,
                         "lo": float(lo), "hi": float(hi), "per_seed": [float(x) for x in v]}
    return out


def coverage_rows(A18, dataset):
    """{name: {method: {e: summary}}} for A18's models and length-only, with paired project resamples."""
    from src.eval.bootstrap import project_resamples
    src, by_id, _, project_key, length = A18.sources(dataset)
    risks = A18.RISKS[dataset]

    def one(p, ids):
        y = np.array([by_id[t]["label_binary"] for t in ids])
        conf, correct = A18.selective(p, y)
        return conf, correct, np.array([project_key(by_id[t]["project"]) for t in ids])

    res, ids0 = {}, None
    for name, seeds in src.items():
        res[name] = {}
        for m in A18.METHODS:
            res[name][m] = coverage_summary([one(probs[m], ids) for ids, probs in seeds.values()], risks,
                                            project_resamples)
        ids0 = ids0 or next(iter(seeds.values()))[0]
    res["Length-only"] = {"raw": coverage_summary([one(length.loc[ids0].to_numpy(float), ids0)], risks,
                                                  project_resamples)}
    return res


# ---------------------------------------------------------------- cost (A24)

def cost_rows(a24):
    """Detection and categorization rows of A24, reduced to PR's three cost columns."""
    out = []
    for r in a24:
        gpu_s = re.match(r"(\d+) GPU-s per 1,000 tests", r["inference"])
        usd = 1000 * r["spend_usd"] / r["requests"] if r.get("requests") else None
        if usd is not None and r["inference"] != f"${usd:.3f} per 1,000 tests":
            raise ValueError(f"A24 {r['model']} {r['dataset']}: dollars differ from its inference text")
        out.append({"model": r["model"], "dataset": r["dataset"], "task": r["task"], "arm": r["arm"],
                    "train_gpu_hours_per_run": r.get("train_gpu_hours_per_run", r["train_gpu_hours"]),
                    "scoring_gpu_s_per_1000": int(gpu_s.group(1)) if gpu_s else None,
                    "scoring_inside_training": r["inference"] == "inside training run",
                    "usd_per_1000": usd})
    return out


# ---------------------------------------------------------------- checks

def close(a, b, tol=TOL):
    return (a is None and b is None) or (a is not None and b is not None and abs(a - b) <= tol)


def check_f6_flakebench(raw_all, f6_models):
    """Raw FlakeBench budgets against F6's published per 100 and recall (point, SD, interval)."""
    bad = []
    for name, s in raw_all.items():
        pub = f6_models[name]
        for frac in FB_CUTS:
            k = f"top{round(100 * frac)}"
            for ours, theirs in ((f"{k}|per_100", f"{k}|per_100_reviewed"), (f"{k}|recall", f"{k}|recall")):
                for f in ("point", "sd", "lo", "hi"):
                    if not close(s[ours][f], pub[theirs][f]):
                        bad.append((name, ours, f, s[ours][f], pub[theirs][f]))
    return bad


def check_a25(relabelled, a25_values):
    """Relabelled raw per 100 at 1/5/10% and top-5% recall against A25."""
    bad = []
    for name, s in relabelled.items():
        pub = a25_values[f"{name} | relabelled"]
        pairs = [(f"top{c}|per_100", f"top{c}_per_100") for c in (1, 5, 10)] + [("top5|recall", "top5_recall")]
        for ours, theirs in pairs:
            for f in ("point", "lo", "hi"):
                if not close(s[ours][f], pub[theirs][f]):
                    bad.append((name, ours, f, s[ours][f], pub[theirs][f]))
    return bad


def check_f6_idoft(bottom_raw, f6_models):
    bad = []
    for name, s in bottom_raw.items():
        pub = f6_models[name]
        for c in (1, 5, 10):
            for ours, theirs in ((f"bottom{c}|per_100", f"bottom{c}|nonflaky_per_100_reviewed"),
                                 (f"bottom{c}|recall", f"bottom{c}|nonflaky_recall")):
                for f in ("point", "sd", "lo", "hi"):
                    if not close(s[ours][f], pub[theirs][f]):
                        bad.append((name, ours, f, s[ours][f], pub[theirs][f]))
    return bad


def check_a18(cov, a18_ds):
    bad = []
    for name, by in cov.items():
        for m, es in by.items():
            for e, s in es.items():
                if name == "Length-only":
                    ref = {"mean": a18_ds["length_only"][f"coverage_at_{e}"], "sd": 0.0}
                else:
                    ref = a18_ds["summary"][name][m][f"coverage_at_{e}"]
                if not (close(s["point"], ref["mean"]) and close(s["sd"] or 0.0, ref["sd"])):
                    bad.append((name, m, e, s["point"], ref["mean"]))
    return bad


def stop_rule(fb):
    """Kev-4B's top 5%: about 4 false alarms per flaky test found, recall 0.29 (the sent answer's figures)."""
    s = fb[STOP_MODEL]["all"]
    a, r = s["top5|alarms_per_found"]["point"], s["top5|recall"]["point"]
    ok = a is not None and STOP_ALARMS[0] <= a < STOP_ALARMS[1] and round(r, 2) == STOP_RECALL
    return ok, a, r


def category_hints(f6):
    c = f6["categorization"]["FlakeBench"]
    kev, fl = c["models"]["Kev-4B"], c["floors"]
    return {"raw_top1": kev["raw"]["top1"], "raw_top2": kev["raw"]["top2"], "bcts_top1": kev["bcts"]["top1"],
            "bcts_top2": kev["bcts"]["top2"], "floor_top1": fl["majority_top1"], "floor_top2": fl["majority_top2"],
            "n_flaky": c["n_flaky"]}


def check_hints(h):
    val = lambda v: v["point"] if isinstance(v, dict) else v
    return [(k, val(h[k]), want) for k, want in BRIEF_HINTS.items() if round(100 * val(h[k])) != want]


def barred_words(text):
    return [w for w in BARRED if w in text]


# ---------------------------------------------------------------- macros

def macros(r):
    """One LaTeX macro per figure the practicality section quotes (W folds them into numbers.tex)."""
    kev = r["false_alarms"]["flakebench"][STOP_MODEL]["all"]
    rel = r["false_alarms"]["flakebench"][STOP_MODEL]["relabelled"]
    idk = r["false_alarms"]["idoft_bottom"]["Kev-4B"]["primary"]
    h = r["category_hints"]
    be = r["break_even"][STOP_MODEL]
    cov = r["coverage"]["flakebench"]["Kev-4B"]["raw"]["0.01"]
    f0, f1, pct = (lambda v: f"{v:.0f}"), (lambda v: f"{v:.1f}"), (lambda v: f"{100 * v:.0f}")
    words = {1: "One", 5: "Five", 10: "Ten"}
    m = {}
    for c in (1, 5, 10):
        w = words[c]
        m[f"PRKevTop{w}PerHundred"] = f1(kev[f"top{c}|per_100"]["point"])
        m[f"PRKevTop{w}Recall"] = f"{kev[f'top{c}|recall']['point']:.2f}"
        m[f"PRKevTop{w}Alarms"] = f1(kev[f"top{c}|alarms_per_found"]["point"])
        m[f"PRKevTop{w}AlarmsLo"] = f1(kev[f"top{c}|alarms_per_found"]["lo"])
        m[f"PRKevTop{w}AlarmsHi"] = f1(kev[f"top{c}|alarms_per_found"]["hi"])
        m[f"PRKevTop{w}AlarmsRelabelled"] = f1(rel[f"top{c}|alarms_per_found"]["point"])
    m["PRKevTopFiveRecallLo"] = f"{kev['top5|recall']['lo']:.2f}"
    m["PRKevTopFiveRecallHi"] = f"{kev['top5|recall']['hi']:.2f}"
    m["PRKevTopHundredNonFlaky"] = f0(r["top100"]["point"])
    m["PRKevIDoFTNonFlakyPerHundred"] = f1(idk["budget|per_100"]["point"])
    m["PRKevIDoFTNonFlakyRecall"] = f"{idk['budget|recall']['point']:.2f}"
    m["PRKevIDoFTWrongPerFound"] = f"{idk['budget|alarms_per_found']['point']:.2f}"
    m["PRKevCoverageOnePct"] = f"{cov['point']:.2f}"
    m["PRKevCoverageOnePctLo"] = f"{cov['lo']:.2f}"
    m["PRKevCoverageOnePctHi"] = f"{cov['hi']:.2f}"
    for s, w in zip(SHARES, ("ThreeFour", "Ten", "TwentyFive", "Fifty", "SeventyFive")):
        m[f"PRKevBreakEven{w}"] = "none" if be[f"{s:g}"] is None else f0(be[f"{s:g}"])
    m["PRKevCatTopOneRaw"], m["PRKevCatTopTwoRaw"] = pct(h["raw_top1"]["point"]), pct(h["raw_top2"]["point"])
    m["PRKevCatTopOneBCTS"], m["PRKevCatTopTwoBCTS"] = pct(h["bcts_top1"]["point"]), pct(h["bcts_top2"]["point"])
    m["PRCatFloorTopOne"], m["PRCatFloorTopTwo"] = pct(h["floor_top1"]), pct(h["floor_top2"])
    ff = r["flakeflagger"]
    m["PRFlakeFlaggerFalsePositives"] = f"{ff['false_positives']:,}"
    m["PRFlakeFlaggerTrueFlaky"] = f"{ff['true_flaky']:,}"
    m["PRFlakeFlaggerAlarms"] = f1(ff["false_positives"] / ff["true_flaky"])
    for row in r["cost"]:
        if row["usd_per_1000"] is not None and row["dataset"] == "FlakeBench" and row["task"] == "six-way":
            m["PR" + re.sub(r"[^A-Za-z]", "", row["model"]) + "DollarsPerThousand"] = f"{row['usd_per_1000']:.3f}"
    return m


def macros_tex(m):
    return "\n".join(["% PR macros (scripts/practicality.py); W folds them into numbers.tex."]
                     + [f"\\newcommand{{\\{k}}}{{{v}}}" for k, v in m.items()]) + "\n"


# ---------------------------------------------------------------- run

def main(out=OUT):
    F6, E13, A18, A25 = (_module(n) for n in ("usefulness", "hosted_zeroshot_score", "risk_coverage", "label_noise"))
    from src.eval.bootstrap import project_resamples
    f6 = json.loads(F6_JSON.read_text(encoding="utf-8"))
    a6 = json.loads(A6_JSON.read_text(encoding="utf-8"))
    a18 = json.loads(A18_JSON.read_text(encoding="utf-8"))
    a25 = json.loads(A25_JSON.read_text(encoding="utf-8"))
    a24 = json.loads(A24_JSON.read_text(encoding="utf-8"))
    problems = {}

    # FlakeBench budgets, all labels and relabelled
    ids, y, groups, fold = F6.detection_panel("flakebench")
    n = len(ids)
    resamples = list(project_resamples(groups))
    relabel = A25.noise_sets()["idoft_flaky"]
    y_rel = np.where(np.array([t in relabel for t in ids]), 1.0, y)
    cols, order_fb, hosted_bad = score_columns(F6, E13, "flakebench", ids, fold)
    fb, fb_hosted_raw = flakebench_budgets(F6, cols, y, y_rel, n, resamples)
    raw_all = {k: (fb[k]["all"] if fb[k]["method"] == "raw" else fb_hosted_raw[k]["all"]) for k in fb}
    raw_rel = {k: (fb[k]["relabelled"] if fb[k]["method"] == "raw" else fb_hosted_raw[k]["relabelled"]) for k in fb
               if f"{k} | relabelled" in a25["values"]}
    problems["F6 FlakeBench"] = check_f6_flakebench(raw_all, f6["detection"]["flakebench"]["models"])
    problems["A25 relabelled"] = check_a25(raw_rel, a25["values"])
    problems["hosted raw scores"] = list(hosted_bad)
    print("  FlakeBench budgets", flush=True)

    # IDoFT at its non-flaky share (bottom), plus 1/5/10% for the F6 check
    ids_i, y_i, groups_i, fold_i = F6.detection_panel("idoft")
    n_nonflaky = int((1 - y_i).sum())
    share = n_nonflaky / len(ids_i)
    cols_i, order_i, hosted_bad_i = score_columns(F6, E13, "idoft", ids_i, fold_i)
    fracs = {"budget": share, "bottom1": 0.01, "bottom5": 0.05, "bottom10": 0.10}
    idoft = idoft_bottom(F6, cols_i, y_i, len(ids_i), list(project_resamples(groups_i)), fracs)
    problems["F6 IDoFT"] = check_f6_idoft({k: v["raw_score"] for k, v in idoft.items()},
                                          f6["detection"]["idoft"]["models"])
    problems["hosted raw scores"] += hosted_bad_i
    print("  IDoFT bottom budget", flush=True)

    # Coverage with project intervals
    coverage = {ds: coverage_rows(A18, ds) for ds in ("flakebench", "idoft")}
    problems["A18 coverage"] = [b for ds in coverage for b in check_a18(coverage[ds], a18[ds])]
    print("  coverage", flush=True)

    hints = category_hints(f6)
    problems["category hints"] = check_hints(hints)
    ok, a, r = stop_rule(fb)
    if not ok:
        problems["stop rule"] = [(STOP_MODEL, "top 5%", a, r)]
    bad = {k: v for k, v in problems.items() if v}
    if bad:
        raise SystemExit(f"PR checks failed: {json.dumps(bad, default=str)[:3000]}")

    result = {
        "cost": cost_rows(a24),
        "false_alarms": {"flakebench": fb, "flakebench_hosted_raw": fb_hosted_raw, "idoft_bottom": idoft,
                         "cuts": list(FB_CUTS), "idoft_budget": {"share": share, "n": n_nonflaky, "of": len(ids_i)},
                         "flakebench_n": n, "flakebench_flaky": int(y.sum()), "relabelled_n": len(relabel),
                         "platt_order_kept": {"flakebench": order_fb, "idoft": order_i}},
        "coverage": coverage,
        "break_even": {name: {f"{s:g}": a6["cost"][str(s)][name]["break_even"] for s in SHARES}
                       for name in a6["cost"][str(SHARES[0])]},
        "top100": a6["top100_kev4b_binary_nonflaky"]["mean"],
        "category_hints": hints,
        "flakeflagger": FLAKEFLAGGER,
        "stop_rule": {"model": STOP_MODEL, "alarms_per_found": a, "recall": r, "passed": ok},
        "checks": {k: "passed" for k in problems},
    }
    result["macros"] = macros(result)
    out.mkdir(parents=True, exist_ok=True)
    (out / "practicality.json").write_text(json.dumps(result, indent=1, default=float) + "\n", encoding="utf-8")
    md = render(json.loads(json.dumps(result, default=float)))
    words = barred_words(md + json.dumps(result, default=float))
    if words:
        raise SystemExit(f"barred words in the shared output: {words}")
    (out / "practicality.md").write_text(md, encoding="utf-8")
    (out / "practicality_macros.tex").write_text(macros_tex(result["macros"]), encoding="utf-8")
    return result


# ---------------------------------------------------------------- report

def iv(s, nd=1, scale=1.0, sd=True):
    if s is None or s.get("point") is None:
        return "—"
    lo = "—" if s.get("lo") is None else f"{scale * s['lo']:.{nd}f}"
    hi = "∞" if s.get("hi") is None else f"{scale * s['hi']:.{nd}f}"
    tail = f" (SD {scale * s['sd']:.{nd}f})" if sd and s.get("sd") is not None else ""
    return f"{scale * s['point']:.{nd}f} [{lo}, {hi}]{tail}"


def render(r):
    fa = r["false_alarms"]
    fb, idoft = fa["flakebench"], fa["idoft_bottom"]
    L = ["# PR: would a developer use this?", "",
         "`python scripts/practicality.py`. Saved predictions only. Intervals: 95% project-clustered bootstrap of "
         "the seed mean (1,000 project resamples, seed 20261013, F6's), seed SD in brackets after it for fine-tuned "
         "models. Checks passed: raw FlakeBench budgets reproduce F6 (point, SD, interval) and the relabelled ones A25; "
         "IDoFT's raw bottom 1/5/10% reproduce F6; coverage points and SDs reproduce A18; the category hints match F6; "
         f"Kev-4B's top 5% gives {r['stop_rule']['alarms_per_found']:.2f} false alarms per flaky test found at recall "
         f"{r['stop_rule']['recall']:.3f}.", "",
         "## Cost per model (A24)", "",
         "Training GPU-hours per run (one fold, one seed). Scoring: Kev-4B's GPU-seconds per 1,000 tests; CodeBERT and "
         "Laya score inside their training run (included in its hours). Hosted: dollars per 1,000 tests from the request "
         "logs; no training.", "",
         "| Model | Dataset | Task | Arm | Training GPU-h per run | Scoring per 1,000 tests | Hosted $ per 1,000 tests |",
         "|---|---|---|---|---|---|---|"]
    for c in r["cost"]:
        score = (f"{c['scoring_gpu_s_per_1000']} GPU-s" if c["scoring_gpu_s_per_1000"] is not None
                 else "in training run" if c["scoring_inside_training"] else "—")
        usd = "—" if c["usd_per_1000"] is None else f"${c['usd_per_1000']:.3f}"
        gpu = "0" if c["usd_per_1000"] is not None else f"{c['train_gpu_hours_per_run']:.2f}"
        L.append(f"| {c['model']} | {c['dataset']} | {c['task']} | {c['arm']} | {gpu} | {score} | {usd} |")

    L += ["", f"## False alarms on FlakeBench ({fa['flakebench_n']:,} tests, {fa['flakebench_flaky']} flaky)", "",
          "Each model ranks the four test folds' tests together (F6's ranking); the top share is reviewed. Fine-tuned "
          "models and baselines: raw scores. Hosted models: Platt, refitted per fold on validation tests (their raw "
          "rows, as in F6, are in the JSON). False alarms per flaky test found = (100 − flaky per 100) / flaky per 100 "
          "of the seed mean; its interval is that of the per-100 figure, transformed. *Relabelled*: the "
          f"{fa['relabelled_n']} tests labelled non-flaky in FlakeBench and flaky in IDoFT counted as flaky (A25).", ""]
    for c in (1, 5, 10):
        k = f"top{c}"
        L += [f"### Top {c}% ({round(c / 100 * fa['flakebench_n'])} tests reviewed)", "",
              "| Model | Score | Flaky per 100 reviewed | Recall | False alarms per flaky found | Relabelled: per 100 | Relabelled: recall | Relabelled: false alarms per found |",
              "|---|---|---|---|---|---|---|---|"]
        for name, m in fb.items():
            a, b = m["all"], m["relabelled"]
            L.append(f"| {name} | {m['method'].capitalize()} | {iv(a[k + '|per_100'])} | {iv(a[k + '|recall'], 3)} | "
                     f"{iv(a[k + '|alarms_per_found'], 1, sd=False)} | {iv(b[k + '|per_100'])} | "
                     f"{iv(b[k + '|recall'], 3)} | {iv(b[k + '|alarms_per_found'], 1, sd=False)} |")
        L.append(f"| *random review* | — | {100 * fa['flakebench_flaky'] / fa['flakebench_n']:.1f} | {c / 100:.3f} | "
                 f"{(fa['flakebench_n'] - fa['flakebench_flaky']) / fa['flakebench_flaky']:.1f} | — | — | — |")
        L.append("")

    b = fa["idoft_budget"]
    L += [f"## IDoFT at its non-flaky share ({b['n']} of {b['of']:,} tests, {100 * b['share']:.1f}%)", "",
          "IDoFT is 85% flaky, so the useful search is for its non-flaky tests: each model's lowest P(flaky) are "
          "flagged non-flaky, as many as IDoFT has non-flaky tests (F5's budget). Wrong flags per non-flaky test found "
          "= flaky tests flagged per non-flaky test found. Fine-tuned models raw; hosted models Platt.", "",
          "| Model | Score | Non-flaky per 100 flagged | Recall of non-flaky tests | Flaky tests flagged per non-flaky found |",
          "|---|---|---|---|---|"]
    for name, m in idoft.items():
        s = m["primary"]
        L.append(f"| {name} | {m['method'].capitalize()} | {iv(s['budget|per_100'])} | {iv(s['budget|recall'], 3)} | "
                 f"{iv(s['budget|alarms_per_found'], 2, sd=False)} |")
    L.append(f"| *random flagging* | — | {100 * b['share']:.1f} | {b['share']:.3f} | {(1 - b['share']) / b['share']:.2f} |")
    L += ["", "The budget equals the number of non-flaky tests, so per 100 flagged and recall are the same share."]
    names = {"flakebench": "FlakeBench", "idoft": "IDoFT"}
    flips = [f"{name} on {names[ds]}, fold {k}" for ds, by in fa["platt_order_kept"].items()
             for name, folds in by.items() for k, kept in folds.items() if not kept]
    L += ["Platt reverses the raw order (a negative slope fitted on the validation tests) for "
          + "; ".join(flips) + ". In the pooled Platt ranking, the tests of such a fold rank in reverse; the raw rows "
          "are in the JSON." if flips else "Platt keeps the raw order in every fold for every hosted model."]

    L += ["", "## Coverage at fixed error (A18, with project intervals)", "",
          "A18's rule: label flaky when P(flaky) ≥ 0.5, most confident first; coverage at error e = the largest share "
          "labelled automatically with at most e of those labels wrong. Seed mean [95% project interval] (SD).", ""]
    for ds, title in (("flakebench", "FlakeBench"), ("idoft", "IDoFT (binary subset)")):
        risks = list(next(iter(r["coverage"][ds].values()))["raw"])
        L += [f"### {title}", "", "| Model | Score | " + " | ".join(f"At {100 * float(e):g}% error" for e in risks) + " |",
              "|---|---|" + "---|" * len(risks)]
        for name, by in r["coverage"][ds].items():
            for m, es in by.items():
                L.append(f"| {name} | {m.capitalize()} | " + " | ".join(iv(es[e], 3) for e in risks) + " |")
        L.append("")

    L += ["## Break-even cost ratio (A6)", "",
          "The cost ratio (a missed real failure against a needless look at a flaky one) up to which acting on the "
          "model's labels costs less than looking at every failure, at each flaky share of the failures. \"none\": no "
          "ratio from 1 up saves. Seed-mean break-even, as A6 (no interval).", "",
          "| Model | " + " | ".join(f"{100 * s:g}%" for s in SHARES) + " |", "|---" * (len(SHARES) + 1) + "|"]
    for name, by in r["break_even"].items():
        L.append(f"| {name} | " + " | ".join("none" if by[f"{s:g}"] is None else f"{by[f'{s:g}']:.0f}" for s in SHARES) + " |")
    t = r["top100"]
    L += ["", f"Kev-4B's top 100 on FlakeBench (binary head, raw; A6): {t['point']:.0f} non-flaky [{t['lo']:.0f}, "
              f"{t['hi']:.0f}].", ""]

    h = r["category_hints"]
    L += [f"## Category hints (F6; FlakeBench's {h['n_flaky']} flaky tests, five causes)", "",
          "| | Top-1 accuracy | Top-2 accuracy |", "|---|---|---|",
          f"| Kev-4B, raw | {iv(h['raw_top1'], 3)} | {iv(h['raw_top2'], 3)} |",
          f"| Kev-4B, BCTS | {iv(h['bcts_top1'], 3)} | {iv(h['bcts_top2'], 3)} |",
          f"| Most common training cause (two most common) | {h['floor_top1']:.3f} | {h['floor_top2']:.3f} |", ""]

    ff = r["flakeflagger"]
    L += ["## FlakeFlagger, as framing only", "",
          f"FlakeFlagger's predictor flagged {ff['false_positives']:,} non-flaky tests against {ff['true_flaky']} "
          f"true flaky ones, about {ff['false_positives'] / ff['true_flaky']:.0f} false alarms per flaky test found "
          f"(Table III). It uses rerun and coverage features, which no model here sees, so the comparison is framing, "
          f"not a result. Source: {ff['source']}.", "",
          "## Macros", "", "`practicality_macros.tex`: " + ", ".join(f"`\\{k}` = {v}" for k, v in r["macros"].items()) + ".", ""]
    return "\n".join(L)


if __name__ == "__main__":
    res = main()
    print(json.dumps(res["stop_rule"]))
