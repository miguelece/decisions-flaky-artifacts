"""Final-report X1: FlakeBench detection by flaky category and by visible cue, from saved scores only
(results/extensions/PREREG.md §1).

Models: Kev-4B's six-way head (seeds 42-44), Jev, Clef and Clef-flash (six-way P(flaky)), and length-only as the control.
Subgroups of the flaky tests: FlakeBench's five categories, and the cue split (at least one of C2's four mapped cues /
"nothing visible in the test"), the cues read by `examples.cues` on the model input. Labellings: L9's three.
Per subgroup:
  recall5      the share of its tests among the 5% of all tests with the highest score (F6's `Budget`);
  auprc_fold   AUPRC against every non-flaky test, averaged over the test folds that hold the subgroup.
Gaps in recall5: each other category minus test order dependency, and mapped cue minus nothing visible.
Decision rule (`decision_rule.final_rows`); Holm over the 20 gap cells of a labelling (length-only outside). A gap counts if,
under every labelling, it is above zero for Kev-4B's six-way head and for at least two hosted models.

    python scripts/subgroup_detection.py      # -> results/extensions/x1.{json,md}
"""
import argparse
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def _load(name):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


FR = _load("decision_rule")
L9 = _load("three_labellings")
OUT = ROOT / "results" / "extensions"
KEV = "Kev-4B (six-way head)"
HOSTED = ("Jev (six-way P(flaky))", "Clef (six-way P(flaky))", "Clef-flash (six-way P(flaky))")
LENGTH = "Length-only"
MODELS = (KEV, *HOSTED, LENGTH)
TOD = "test order dependency"
CATS = ("async wait", "concurrency", "time", "unordered collections", TOD)
CUE, NOTHING = "mapped cue", "nothing visible"
SUBGROUPS = (*CATS, CUE, NOTHING)
GAPS = tuple((c, TOD) for c in CATS if c != TOD) + ((CUE, NOTHING),)
ALPHA = 0.05
FRAC = 0.05
BARRED = L9.BARRED
F6_JSON = ROOT / "results" / "usefulness" / "usefulness.json"


def fold_mean(ranking, pos, neg, w, fold, folds):
    """AUPRC of `pos` against `neg` (0/1 vectors), averaged over the folds holding both."""
    vals = []
    for k in folds:
        ww = w * (fold == k) * (pos + neg)
        v = ranking.ap(pos, ww)
        if v is not None:
            vals.append(v)
    return float(np.mean(vals)) if vals else None


def values(F6, rank, budget, yy, mask, sub, w, fold, folds):
    """{(stat, subgroup): value} for one score column on weights `w`."""
    wm = w * mask
    neg = 1.0 - yy
    out = {}
    for name, s in sub.items():
        pos = s * yy
        tot = float(np.sum(wm * pos))
        f, _ = budget.found(pos, wm, FRAC)
        out["recall5", name] = f / tot if tot > 0 else None
        out["auprc_fold", name] = fold_mean(rank, pos, neg, wm, fold, folds)
    for a, b in GAPS:
        x, z = out["recall5", a], out["recall5", b]
        out["gap5", f"{a} − {b}"] = None if x is None or z is None else x - z
    return out


def stat_for(F6, models, yy, mask, sub, fold, key, cache):
    """A13 stat reading `key` from the values of a score column, computed once per column and resample."""
    folds = sorted(np.unique(fold).tolist())
    cols = cache.setdefault("cols", {id(u.P): (F6.per_category.Ranking(u.P), F6.Budget(u.P))
                                     for m in models.values() for u in m.units})

    def f(P, idx, w):
        b = w.tobytes()
        if cache.get("w") != b:                          # one resample's columns at a time
            cache.update(w=b, values={})
        if id(P) not in cache["values"]:
            cache["values"][id(P)] = values(F6, *cols[id(P)], yy, mask, sub, w, fold, folds)
        return cache["values"][id(P)][key]
    return f


def subgroup_masks(F5, texts, by_id, ids, C2):
    """{subgroup: 0/1 over the panel}, label-independent: category from FlakeBench's label, cue split from the text."""
    mapped = {c for _, c in C2.PAIRS}
    tags = [{n for n, _ in F5.cues(texts[t])} for t in ids]
    out = {c: np.array([by_id[t]["category"] == c for t in ids], float) for c in CATS}
    out[CUE] = np.array([bool(t & mapped) for t in tags], float)
    out[NOTHING] = np.array([F5.NOTHING in t for t in tags], float)
    return out


def sizes(yy, mask, sub):
    return {s: int(np.sum(yy * mask * v)) for s, v in sub.items()}


def cells(FR_, models, labs, subs, fold, F6):
    A13 = FR_.A13
    out = []
    for lab, (yy, mask) in labs.items():
        cache = {}
        stat = lambda k: stat_for(F6, models, yy, mask, subs, fold, k, cache)
        keys = [("recall5", s) for s in SUBGROUPS] + [("auprc_fold", s) for s in SUBGROUPS]
        for name, m in models.items():
            for k in keys:
                out.append(A13.Cell(("X1", lab, name, *k), stat(k), m))
            for a, b in GAPS:
                out.append(A13.Cell(("X1", lab, name, "gap5", f"{a} − {b}"), stat(("gap5", f"{a} − {b}")), m))
    return out


def holm_gaps(rows):
    """{(labelling, model, gap): Holm p} over each labelling's gap cells of the four models."""
    out = {}
    for lab in L9.LABELLINGS:
        fam = [r for r in rows if r["key"][1] == lab and r["key"][3] == "gap5" and r["key"][2] != LENGTH]
        adj = FR.holm([r["p"] for r in fam])
        for r, p in zip(fam, adj):
            out[lab, r["key"][2], r["key"][4]] = p
    return out


def above(row, p):
    """Above zero under the decision rule and Holm."""
    return row["final"]["verdict"] == "ahead" and row["final"]["stable"] and p is not None and p < ALPHA


def verdicts(rows, p):
    """{gap: {labelling: {model: bool}}} and whether the gap counts under the pre-registered rule."""
    by = {(r["key"][1], r["key"][2], r["key"][4]): r for r in rows if r["key"][3] == "gap5"}
    out = {}
    for a, b in GAPS:
        g = f"{a} − {b}"
        per = {}
        for lab in L9.LABELLINGS:
            hit = {m: above(by[lab, m, g], p[lab, m, g]) for m in (KEV, *HOSTED)}
            per[lab] = {"models": hit, "ok": hit[KEV] and sum(hit[m] for m in HOSTED) >= 2}
        out[g] = {"per_labelling": per, "counts": all(v["ok"] for v in per.values()),
                  "length_only": {lab: by[lab, LENGTH, g]["new"]["lo"] > 0 for lab in L9.LABELLINGS}}
    return out


def render(r):
    f = lambda x: "–" if x is None else f"{x:.2f}"
    L = ["# X1: FlakeBench detection by flaky category and by visible cue", "",
         "Generated by `python scripts/subgroup_detection.py` (pre-registered in `results/extensions/PREREG.md`, section 1). "
         "Saved scores only. Recall at the top 5%: the share of each subgroup among the 5% of all tests with the "
         "highest score. Intervals: decision rule (10,000 resamples, projects, and seeds for Kev-4B).", "",
         "## Recall at the top 5%, published labels", "",
         "| Subgroup | Flaky tests | " + " | ".join(m.split(" (")[0] for m in MODELS) + " |",
         "|---|---|" + "---|" * len(MODELS)]
    v = r["values"]
    for s in SUBGROUPS:
        L.append(f"| {s} | {r['sizes']['published'][s]} | " +
                 " | ".join(f"{f(v['published'][m]['recall5'][s]['point'])} [{f(v['published'][m]['recall5'][s]['lo'])}, "
                            f"{f(v['published'][m]['recall5'][s]['hi'])}]" for m in MODELS) + " |")
    L += ["", "## Gaps in recall (pre-registered)", "",
          "A gap counts if Kev-4B and at least two hosted models show it under every labelling.", "",
          "| Gap | Counts | Published | Flaky wins | Conflicts left out | Length-only shows it (published) |",
          "|---|---|---|---|---|---|"]
    yes = lambda b: "yes" if b else "no"
    for g, x in r["gaps"].items():
        L.append(f"| {g} | {yes(x['counts'])} | " + " | ".join(yes(x["per_labelling"][l]["ok"]) for l in L9.LABELLINGS) +
                 f" | {yes(x['length_only']['published'])} |")
    L += ["", "AUPRC against the non-flaky tests (not comparable across subgroups of different size), every gap with its "
          "interval and Holm-adjusted p, and the other two labellings are in `subgroup_detection.json`.", ""]
    return "\n".join(L)


def check_published(F6, A7, models, ids, y, fold):
    """The scores here reproduce the published values for every model: L9's fold-averaged AUPRC over length-only, and
    F6's recall of all flaky tests at the top 5%."""
    l9 = json.loads((L9.OUT / "three_labellings.json").read_text(encoding="utf-8"))
    pub = {}
    for c in l9["cells"]:
        if c["family"] == "detection" and c["key"][2] == "auprc_fold":
            pub[c["key"][1], c["key"][0]] = c["labellings"]["published"]["point"]
    stat = FR.detection_stat(F6, FR._module("names_in_input"), A7, y, fold, models, "auprc_fold")
    ones = np.ones(len(ids))
    val = lambda m: float(np.mean([stat(u.P, None, ones) for u in m.units]))
    base = val(models[LENGTH])
    bad = []
    for m in (KEV, *HOSTED):
        ref = pub[m, LENGTH]
        if abs(val(models[m]) - base - ref) > L9.TOL:
            bad.append((m, val(models[m]) - base, ref))
    f6 = json.loads(F6_JSON.read_text(encoding="utf-8"))["detection"]["flakebench"]["models"]
    for m, mod in models.items():
        mine = float(np.mean([F6.Budget(u.P).found(y, ones, FRAC)[0] / float(np.sum(y)) for u in mod.units]))
        ref = f6[m]["top5|recall"]["point"]
        if abs(mine - ref) > L9.TOL:
            bad.append((m, "recall at the top 5%", mine, ref))
    return bad


def main(argv=None, out=OUT):
    ap = argparse.ArgumentParser()
    ap.add_argument("--resamples", type=int, default=FR.RESAMPLES)
    ap.add_argument("--workers", type=int, default=FR.WORKERS)
    args = ap.parse_args(argv)
    F6, E13, A7, C2, F5 = (FR._module(n) for n in ("usefulness", "hosted_zeroshot_score", "sixway_head",
                                                   "cue_validation", "examples"))
    A25, L14 = FR._module("label_noise"), FR._module("conflict_counts")
    from src.data.datasets import load_flakebench, load_reproflake
    from src.data.inputs import model_input
    C2.check_frozen()
    ids, y, groups, fold = F6.detection_panel("flakebench")
    specs = [s for s in F6.DETECTION["flakebench"] if s[1] in MODELS]
    if [s[1] for s in specs] != list(MODELS) and {s[1] for s in specs} != set(MODELS):
        raise SystemExit("X1: a model is missing from F6's detection list")
    all_models, _ = FR.detection_models(F6, E13, ids, specs, "flakebench")
    models = {m: all_models[m] for m in MODELS}
    bad = check_published(F6, A7, models, ids, y, fold)
    if bad:
        raise SystemExit(f"X1: scores differ from the published ones: {bad[:4]}")
    fb, rf = load_flakebench(), load_reproflake()
    by_id = {r["test_id"]: r for r in fb}
    texts = {r["test_id"]: str(model_input(r)) for r in fb + rf}
    sets = A25.noise_sets()
    pairs = L14.both_label_pairs([r for r in fb if r["test_id"] in set(ids)], texts)
    _, rf15 = L14.rf_nonflaky_fb(rf, fb, texts)
    labs = L9.labellings(ids, y, sets, pairs, rf15 & set(ids))
    subs = subgroup_masks(F5, texts, by_id, ids, C2)
    print("X1", flush=True)
    rows = FR.final_rows(cells(FR, models, labs, subs, fold, F6), groups, len(ids), args.workers, args.resamples)
    p = holm_gaps(rows)
    vals = {lab: {m: {"recall5": {}, "auprc_fold": {}, "gap5": {}} for m in MODELS} for lab in L9.LABELLINGS}
    for r in rows:
        _, lab, m, kind, name = r["key"]
        cell = {"point": r["point"], "lo": r["new"]["lo"], "hi": r["new"]["hi"], "dropped": r["new"]["dropped"]}
        if kind == "gap5":
            cell.update(verdict=r["final"]["verdict"], stable=r["final"]["stable"], p=r["p"],
                        p_holm=p.get((lab, m, name)))
        vals[lab][m][kind][name] = cell
    result = {"resamples": args.resamples, "cues": C2.check_frozen(),
              "sizes": {lab: sizes(yy, mask, subs) for lab, (yy, mask) in labs.items()},
              "values": vals, "gaps": verdicts(rows, p)}
    md, js = render(result), json.dumps(result, indent=1, ensure_ascii=False, default=float) + "\n"
    barred_found = [w for w in BARRED if w in md + js]
    if barred_found:
        raise SystemExit(f"X1: barred words in the shared output: {barred_found}")
    out.mkdir(parents=True, exist_ok=True)
    (out / "subgroup_detection.json").write_text(js, encoding="utf-8")
    (out / "subgroup_detection.md").write_text(md, encoding="utf-8")
    return result


if __name__ == "__main__":
    main()
