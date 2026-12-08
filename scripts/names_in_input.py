"""Tests whose own method name reached the model, and the headline rows without them.

Cases, over each dataset's scored tests (the frozen folds' `fold_of`):

* **declaration kept**: `model_input` found no top-level method declaration, so nothing was renamed to
  `testMethod`, and the record's metadata method name is in the model input as an unqualified token. The test
  reached the model under its real name. The worked examples' 37 "name not removed" are every record without
  `testMethod`, scored or not; most are empty inputs that are not scored.
* **name still mentioned**: the declaration was renamed, but the declared name or the metadata method name is still
  in the input, as a member access (`super.test(...)`, `ObjectUtils.get(...)`: calls into other code, kept by the
  2026-10-13 rule) or, on FlakeBench, as an inner method the metadata names (`run`, `call`; kept by the same rule).

Rows recomputed on all scored tests and without the "declaration kept" cases, on identical project resamples (a
dropped test gets weight 0):

* FlakeBench and IDoFT detection: fold-averaged AUPRC (the mean of the four test folds' AUPRC), raw scores, for
  Kev-4B, the hosted models, length-only and the surface-feature baseline; every model minus each baseline, paired,
  with k/3 over seeds.
* FlakeBench flaky-only macro-F1, raw and BCTS (`fix_absent`), minus the floor drawn at training shares (as for the
  margins over the floor).
* ReproFlake four-way and ID/OD/TD macro-F1, raw and BCTS, minus always-ID and minus length-only.

Intervals: 1,000 project resamples (seed 20261013), 95% percentile. Fine-tuned models: the seed mean, and k/3 counts
the seeds whose own interval excludes zero with the model ahead. A verdict is "ahead" when the seed-mean interval
excludes zero above it.

    python scripts/names_in_input.py      # -> results/names_in_input/{cases.csv,names.json,names.md}

The output lists the "declaration kept" cases and counts the "name still mentioned" ones per dataset.
"""
import csv
import importlib.util
import json
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data.folds import load_folds, project_key
from src.data.inputs import METHOD_PLACEHOLDER, declared_method, model_input
from src.data.java import is_comment, tokenize
from src.eval.bootstrap import N_RESAMPLES, project_resamples
from src.pipeline import LOADERS

OUT = ROOT / "results" / "names_in_input"
KEPT, MENTIONED = "declaration kept", "name still mentioned"
QUALIFIERS = {".", "::", "@"}
ARMS = ("all", "without_kept")      # tests left out: none; "declaration kept"


def _module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- cases

def _word(name, text):
    return re.search(rf"(?<![\w$]){re.escape(name)}(?![\w$])", text) is not None


def _unqualified(toks, name):
    return any(t == name and (i == 0 or toks[i - 1] not in QUALIFIERS) for i, t in enumerate(toks))


def classify(record):
    """(kind or None, detail, class wrapper present) for one record."""
    text = str(model_input(record))
    toks = tokenize(text)
    wrapper = "class" in toks
    meta = record.get("method_name") or ""
    if METHOD_PLACEHOLDER not in toks:
        if meta and _unqualified(toks, meta):
            return KEPT, f"no top-level declaration; `{meta}` kept", wrapper
        return None, "no top-level declaration, name absent" if text.strip() else "empty", wrapper
    declared = declared_method([t for t in tokenize(record["raw_code"]) if not is_comment(t)])
    found = []
    for name, what in ((declared, "declared"), (meta, "metadata")):
        if name and name != METHOD_PLACEHOLDER and _word(name, text) and name not in (n for n, _ in found):
            how = "unqualified" if _unqualified(toks, name) else "member access"
            found.append((name, f"{what} `{name}` ({how})"))
    if found:
        return MENTIONED, "; ".join(d for _, d in found), wrapper
    return None, "", wrapper


def label_of(record):
    if record["dataset"] == "reproflake":
        return record["category"]
    if not record["label_binary"]:
        return "non-flaky"
    return "flaky" + (f" ({record['category']})" if record["dataset"] == "flakebench" else "")


def find_cases():
    """[{dataset, test_id, kind, detail, label, project, fold, class_wrapper}] over the scored tests; also the
    records without `testMethod` anywhere (the worked examples' count) by where they are."""
    rows, unplaced = [], Counter()
    for ds, load in LOADERS.items():
        folds = load_folds(ds)["fold_of"]
        for r in load():
            scored = r["test_id"] in folds
            kind, detail, wrapper = classify(r)
            if METHOD_PLACEHOLDER not in tokenize(str(model_input(r))):
                unplaced[ds, "scored" if scored else "not scored", kind or detail] += 1
            if scored and kind:
                rows.append({"dataset": ds, "test_id": r["test_id"], "kind": kind, "detail": detail,
                             "label": label_of(r), "project": r["project"], "fold": folds[r["test_id"]],
                             "class_wrapper": wrapper})
    return rows, unplaced


def dropped(cases, arm):
    if arm == "all":
        return frozenset()
    return frozenset(c["test_id"] for c in cases if c["kind"] == KEPT)


# ---------------------------------------------------------------- detection: fold-averaged AUPRC

def fold_mean_ap(ranking, y, w, fold, folds):
    vals = [ranking.ap(y, w * (fold == k)) for k in folds]
    return None if any(v is None for v in vals) else float(np.mean(vals))


def detection_models(dataset, usefulness, zeroshot):
    """{name: (family, {seed: score array in panel order})} for this analysis's rows."""
    ids = usefulness.detection_panel(dataset)[0]
    rows = {"flakebench": [("Kev-4B (binary head)", ("run", "kev4b", "binary", usefulness.SEEDS)),
                           ("Kev-4B (six-way head)", ("run", "kev4b_sixway", "sixway", usefulness.SEEDS)),
                           ("Clef (binary)", ("hosted", "clef", "flaky")),
                           ("Clef (six-way P(flaky))", ("hosted", "clef", "category")),
                           ("Clef-flash (six-way P(flaky))", ("hosted", "clef-flash", "category")),
                           ("Jev (six-way P(flaky))", ("hosted", "jev", "category"))],
            "idoft": [("Kev-4B", ("run", "kev4b_idoft_xfb", "binary", usefulness.SEEDS)),
                      ("Clef", ("hosted", "clef", "flaky")), ("Clef-flash", ("hosted", "clef-flash", "flaky")),
                      ("Jev", ("hosted", "jev", "flaky"))]}[dataset]
    rows += [(n, src) for fam, n, src in usefulness.DETECTION[dataset] if fam == "baseline"]
    out = {}
    for name, src in rows:
        if src[0] == "run":
            maps = {s: usefulness.run_scores(src[1], src[2], s) for s in src[3]}
        elif src[0] == "hosted":
            maps = {"zero-shot": usefulness.hosted_scores(src[1], src[2], zeroshot)}
        else:
            maps = {"fit": usefulness.csv_scores(src[1])}
        out[name] = {s: np.array([m[t] for t in ids], float) for s, m in maps.items()}
    return out


def _interval(point, vals):
    v = np.asarray(vals, float)
    kept = v[~np.isnan(v)]
    lo, hi = np.quantile(kept, [0.025, 0.975]) if len(kept) else (np.nan, np.nan)
    return {"point": point, "lo": float(lo), "hi": float(hi), "dropped": int(len(v) - len(kept))}


def score_detection(dataset, models, cases, Ranking):
    usefulness = _module("usefulness")
    ids, y, groups, fold = usefulness.detection_panel(dataset)
    folds = sorted(np.unique(fold).tolist())
    ranks = {n: {s: Ranking(a) for s, a in m.items()} for n, m in models.items()}
    masks = {arm: np.array([t not in dropped(cases, arm) for t in ids], float) for arm in ARMS}
    stat = lambda w: {(n, s): fold_mean_ap(r, y, w, fold, folds) for n, m in ranks.items() for s, r in m.items()}
    point = {arm: stat(masks[arm]) for arm in ARMS}
    draws = {arm: [] for arm in ARMS}
    for idx in project_resamples(groups):
        w = np.bincount(idx, minlength=len(ids)).astype(float)
        for arm in ARMS:
            draws[arm].append(stat(w * masks[arm]))
    baselines = [n for n in models if n in ("Length-only", "Length + surface features")]
    out = {}
    for arm in ARMS:
        nan = lambda v: np.nan if v is None else v
        row = {"n": int(masks[arm].sum()), "n_flaky": int((masks[arm] * y).sum()), "models": {}}
        for n, m in models.items():
            seeds = list(m)
            mean = lambda d: float(np.mean([nan(d[n, s]) for s in seeds]))
            r = {"value": _interval(mean(point[arm]), [mean(d) for d in draws[arm]]), "seeds": [str(s) for s in seeds]}
            for b in baselines:
                if b == n:
                    continue
                bv = lambda d: nan(d[b, "fit"])
                per_seed = {str(s): _interval(nan(point[arm][n, s]) - bv(point[arm]),
                                              [nan(d[n, s]) - bv(d) for d in draws[arm]]) for s in seeds}
                r[f"minus {b}"] = {"diff": _interval(mean(point[arm]) - bv(point[arm]),
                                                     [mean(d) - bv(d) for d in draws[arm]]),
                                   "k_ahead": sum(v["lo"] > 0 for v in per_seed.values()), "k_of": len(seeds),
                                   "per_seed": per_seed}
            row["models"][n] = r
        out[arm] = row
    return out


# ---------------------------------------------------------------- categorization: macro-F1 margins

def score_categories(cases, stats):
    per_category = stats.per_category
    fb_panel, by_id, folds = per_category.flakebench_panel()
    fb_models = per_category.flakebench_models(fb_panel, by_id, folds, default=False)
    reproflake_scores = per_category._module("reproflake_scores")
    rf_panel, data = per_category.reproflake_panel(reproflake_scores)
    rf_models = per_category.reproflake_models(rf_panel, data, reproflake_scores)
    ID, NIO = rf_panel.labels.index("ID"), rf_panel.labels.index("NIO")
    three = [c for c in rf_panel.cats if c != NIO]
    always_id = np.full((1, len(rf_panel.ids)), ID)
    length_P = rf_models["Length-only"]["per_seed"]["fit"]["raw"]
    fb_draws = stats.drawn_predictions(fb_panel)

    fb_arms, rf_arms = {}, {}
    for arm in ARMS:
        out = dropped(cases, arm)
        fb_keep = fb_panel.flaky & np.array([t not in out for t in fb_panel.ids])
        floor = stats.F1Bank(fb_draws, fb_panel.y, fb_keep, fb_panel.cats)
        for name, m in fb_models.items():
            for meth in stats.METHODS:
                preds = {s: stats.argmax_labels(d[meth], fb_panel.cats) for s, d in m["per_seed"].items()}
                fb_arms[arm, "flaky-only macro-F1", name, meth, "floor"] = stats.Arm(
                    preds, floor, fb_panel.y, fb_keep, fb_panel.cats, ref_mean=True)
        rf_in = np.array([t not in out for t in rf_panel.ids])
        for metric, keep, cats in (("four-way macro-F1", rf_in, rf_panel.cats),
                                   ("ID/OD/TD macro-F1", rf_in & (rf_panel.y != NIO), three)):
            refs = {"floor": stats.F1Bank(always_id, rf_panel.y, keep, cats),
                    "length": stats.F1Bank(stats.argmax_labels(length_P, cats)[None], rf_panel.y, keep, cats)}
            for name, m in rf_models.items():
                if name == "Length-only":
                    continue
                for meth in stats.METHODS:
                    preds = {s: stats.argmax_labels(d[meth], cats) for s, d in m["per_seed"].items()}
                    for ref, bank in refs.items():
                        rf_arms[arm, metric, name, meth, ref] = stats.Arm(preds, bank, rf_panel.y, keep, cats)
    stats.run_arms(fb_arms.values(), fb_panel.groups, len(fb_panel.ids))
    stats.run_arms(rf_arms.values(), rf_panel.groups, len(rf_panel.ids))
    rows = []
    for arms, n in ((fb_arms, len(fb_panel.ids)), (rf_arms, len(rf_panel.ids))):
        for (arm, metric, name, meth, ref), a in arms.items():
            s = a.summary(n)
            rows.append({"arm": arm, "dataset": "FlakeBench" if "flaky-only" in metric else "ReproFlake",
                         "metric": metric, "model": name, "method": meth, "reference": ref,
                         "n": int(a.bank.keep.sum()), "value": s["value"], "margin": s["margin"],
                         "k_ahead": s["k_ahead"], "k_of": len(a.seeds)})
    return rows


# ---------------------------------------------------------------- verdict changes

def verdict(diff, k, k_of):
    return (bool(diff["lo"] > 0), k if k_of > 1 else None)


def changes(detection, categories):
    """Every comparison whose verdict (seed-mean interval above zero; k/3) differs from the all-tests arm."""
    out = []
    for ds, res in detection.items():
        for n, r in res["all"]["models"].items():
            for key, c in r.items():
                if not key.startswith("minus "):
                    continue
                base = verdict(c["diff"], c["k_ahead"], c["k_of"])
                for arm in ARMS[1:]:
                    o = res[arm]["models"][n][key]
                    new = verdict(o["diff"], o["k_ahead"], o["k_of"])
                    if new != base:
                        out.append({"arm": arm, "row": f"{ds} detection fold-averaged AUPRC: {n} {key}",
                                    "all": base, "without": new})
    index = {(r["arm"], r["metric"], r["model"], r["method"], r["reference"]): r for r in categories}
    for (arm, metric, name, meth, ref), r in index.items():
        if arm == "all":
            continue
        a = index["all", metric, name, meth, ref]
        base, new = verdict(a["margin"], a["k_ahead"], a["k_of"]), verdict(r["margin"], r["k_ahead"], r["k_of"])
        if new != base:
            out.append({"arm": arm, "row": f"{r['dataset']} {metric} {meth}: {name} minus {ref}", "all": base,
                        "without": new})
    return out


# ---------------------------------------------------------------- report

def _c(s, nd=3, sign=False):
    if s["point"] is None or np.isnan(s["point"]):
        return "n/a"
    f = f"{{:{'+' if sign else ''}.{nd}f}}"
    return f"{f.format(s['point'])} [{f.format(s['lo'])}, {f.format(s['hi'])}]"


def _k(k, k_of):
    return "" if k_of == 1 else f", {k}/{k_of}"


ARM_NAMES = {"all": "all scored tests", "without_kept": "without \"declaration kept\""}


def output_view(r):
    """`r` with the "declaration kept" cases listed and the "name still mentioned" ones counted per dataset."""
    arms = ARMS
    return {**r, "arms": list(arms), "cases": [c for c in r["cases"] if c["kind"] == KEPT],
            "mentioned_per_dataset": dict(Counter(c["dataset"] for c in r["cases"] if c["kind"] == MENTIONED)),
            "detection": {ds: {a: res[a] for a in arms} for ds, res in r["detection"].items()},
            "categories": [x for x in r["categories"] if x["arm"] in arms],
            "changes": [c for c in r["changes"] if c["arm"] in arms]}


def render(r):
    arms = tuple(r.get("arms", ARMS))
    L = ["# Tests whose own method name reached the model", "",
         "`python scripts/names_in_input.py`. Scored tests are the frozen folds' tests. Kinds:", "",
         f"- **{KEPT}**: `model_input` found no top-level method declaration, so the test reached the model under its "
         "real name.",
         f"- **{MENTIONED}**: the declaration was renamed to `testMethod`, but the same name is still in the input as a "
         "call into other code (`super.test(...)`), or as an inner method that FlakeBench's metadata names (`run`). "
         "Both are kept by the 2026-10-13 naming rule.", ""]
    tab = Counter((c["dataset"], c["label"]) for c in r["cases"])
    L += ["## Cases by dataset and label", "", f"| Dataset | Label | {KEPT} |", "| --- | --- | ---: |"]
    L += [f"| {ds} | {lab} | {n} |" for (ds, lab), n in sorted(tab.items())]
    L += ["", f"{MENTIONED}, per dataset (kept by the naming rule): "
          + ", ".join(f"{ds} {n}" for ds, n in sorted(r["mentioned_per_dataset"].items())) + "."]
    L += ["", f"Scored tests: {r['n_scored']}. Every record without `testMethod` (the worked examples' count, scored or "
          "not):", ""]
    L += [f"- {ds}, {where}: {n} ({what})" for (ds, where, what), n in sorted(r["unplaced"].items())]
    L += ["", f"### The {KEPT} cases", "", "| Dataset | Test | Label | Project | Fold | Class wrapper | Detail |",
          "| --- | --- | --- | --- | ---: | --- | --- |"]
    L += [f"| {c['dataset']} | {c['test_id']} | {c['label']} | {c['project']} | {c['fold']} | "
          f"{'yes' if c['class_wrapper'] else 'no'} | {c['detail']} |" for c in r["cases"] if c["kind"] == KEPT]
    L += ["", "## Detection, fold-averaged AUPRC (raw), with and without", ""]
    for ds, res in r["detection"].items():
        L += [f"### {ds}", "", "| Model | " + " | ".join(f"{ARM_NAMES[a]} (n = {res[a]['n']}, flaky {res[a]['n_flaky']})"
                                                         for a in arms) + " |", "| --- |" + " --- |" * len(arms)]
        for n in res["all"]["models"]:
            cells = []
            for a in arms:
                m = res[a]["models"][n]
                parts = [_c(m["value"])]
                for key in (k for k in m if k.startswith("minus ")):
                    d = m[key]
                    parts.append(f"{key.replace('minus ', '− ')}: {_c(d['diff'], sign=True)}{_k(d['k_ahead'], d['k_of'])}")
                cells.append("<br>".join(parts))
            L.append(f"| {n} | " + " | ".join(cells) + " |")
        L.append("")
    L += ["## Categorization macro-F1, margins with and without", "",
          "| Dataset | Metric | Model | Calibration | Minus | " + " | ".join(ARM_NAMES[a] for a in arms) + " |",
          "| --- | --- | --- | --- | --- |" + " --- |" * len(arms)]
    idx = {(x["arm"], x["metric"], x["model"], x["method"], x["reference"]): x for x in r["categories"]}
    for (arm, metric, name, meth, ref), x in idx.items():
        if arm != "all":
            continue
        cells = [f"{_c(idx[a, metric, name, meth, ref]['value'])}; {_c(idx[a, metric, name, meth, ref]['margin'], sign=True)}"
                 f"{_k(idx[a, metric, name, meth, ref]['k_ahead'], x['k_of'])}" for a in arms]
        L.append(f"| {x['dataset']} | {metric} | {name} | {meth} | {ref} | " + " | ".join(cells) + " |")
    L += ["", "Cells: value; minus the reference [95% interval], k/3. The FlakeBench floor is drawn at each test fold's "
          "training shares (as for the margins over the floor); the ReproFlake floor is always ID.", "",
          "## Verdict changes", ""]
    if r["changes"]:
        L += [f"- {ARM_NAMES[c['arm']]}: {c['row']}: {c['all']} → {c['without']}" for c in r["changes"]]
    else:
        L.append(f"None: every comparison has the same verdict (seed-mean interval above zero, and k/3) in all {len(arms)} "
                 "arms.")
    return "\n".join(L) + "\n"


def write(r, out, unplaced):
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "cases.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(r["cases"][0]))
        w.writeheader()
        w.writerows(r["cases"])
    (out / "names.json").write_text(json.dumps(r, indent=1) + "\n", encoding="utf-8")
    (out / "names.md").write_text(render({**r, "unplaced": unplaced}), encoding="utf-8")


def main(out=OUT):
    cases, unplaced = find_cases()
    print(f"cases: {Counter((c['dataset'], c['kind']) for c in cases)}", flush=True)
    usefulness = _module("usefulness")
    zeroshot = _module("hosted_zeroshot_score")
    stats = _module("writeup_statistics")
    detection = {}
    for ds in ("flakebench", "idoft"):
        detection[ds] = score_detection(ds, detection_models(ds, usefulness, zeroshot), cases,
                                        stats.per_category.Ranking)
        print(f"  detection {ds}", flush=True)
    categories = score_categories(cases, stats)
    n_scored = sum(len(load_folds(ds)["fold_of"]) for ds in LOADERS)
    result = {"resamples": N_RESAMPLES, "n_scored": n_scored, "cases": cases,
              "unplaced": {f"{ds}|{where}|{what}": n for (ds, where, what), n in unplaced.items()},
              "detection": detection, "categories": categories, "changes": changes(detection, categories)}
    write(output_view(result), out, unplaced)
    print(f"verdict changes: {len(result['changes'])}")
    for c in result["changes"]:
        print("  ", c)
    return result


if __name__ == "__main__":
    main()
