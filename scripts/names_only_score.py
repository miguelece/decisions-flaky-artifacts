"""Final-report X3, scoring: names-only minus with-definitions on FlakeBench's flaky tests (results/extensions/PREREG.md §3).
Run through `python scripts/names_only.py score`.

Jev's with-definitions answers are the saved ones (its version did not change). Clef-flash's are the ones asked again with
names-only (`x3/definitions/`), because the smoke test found its model changed since October. BCTS (`fix_absent`) is
fitted per fold on that fold's validation tests and refitted inside every resample; a test is scored only where the
answers cover it (the flaky tests), and the rows of the others are placeholders with zero weight.

Beside the pre-registered cells, and outside their Holm family: the with-definitions question asked once more on the
flaky tests minus its first answers, raw (how far a statistic moves between two runs of the same question).
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import names_only as X3
import subgroup_detection as X1

FR = X1.FR
OUT = X1.OUT
BARRED = X1.BARRED
METHODS = ("raw", "bcts")
NAMES = {"jev": "Jev", "clef-flash": "Clef-flash"}
THRESHOLD = {"macro_f1": 0.12, "top1": 0.11}
ALPHA = 0.05
TOL = 1e-9
PUBLISHED = ROOT / "results" / "two_level" / "categories.json"


def read(path, question, order):
    """{test id: probabilities in `order`} from an answer file."""
    out = {}
    with open(path, encoding="utf-8") as f:
        for r in map(json.loads, filter(str.strip, f)):
            if r["question"] == question:
                out[r["test_id"]] = [r["probs"][c] for c in order]
    return out


def answers(model, order, E13):
    """(names-only, with-definitions) answers of a model."""
    names = read(X3.OUT / "names" / f"{model}.jsonl", X3.QUESTION, order)
    redone = X3.OUT / "definitions" / f"{model}.jsonl"
    if redone.exists():
        return names, read(redone, "category", order)
    saved, _ = E13.answers(model, E13.OUT)
    return names, {t: p for (t, q), p in saved.items() if q == "category"}


def arm_models(ans, model, panel, by_id, folds, E13, A13, F4):
    """{method: Model} for one set of answers: raw as returned, and BCTS with the parts each refit needs."""
    pos = {t: i for i, t in enumerate(panel.ids)}
    flaky = [t for t, f in zip(panel.ids, panel.flaky) if f]
    missing = [t for t in flaky if t not in ans]
    val_missing = [t for k in range(1, 5) for t in folds["validation"][str(k)] if t not in ans]
    if missing or val_missing:
        raise SystemExit(f"X3 {model}: {len(missing)} flaky and {len(val_missing)} validation tests without an answer")
    logit = lambda t: E13.log_probs(np.asarray(ans[t], float), E13.CLIP[model])
    val = {k: {t: logit(t) for t in folds["validation"][str(k)]} for k in range(1, 5)}
    test = {k: {t: logit(t) for t in flaky if folds["fold_of"][t] == k} for k in range(1, 5)}
    raw = np.full((len(panel.ids), len(panel.labels)), 1.0 / len(panel.labels))
    for t in flaky:
        raw[pos[t]] = ans[t]
    bcts = F4.fix_absent_probs(panel, by_id, folds, val, test)
    label = lambda t: panel.labels.index(by_id[t]["category"])
    parts = A13.fold_parts({"val": val, "test": test}, pos, pos, label)
    key = f"x3:{model}"
    unit = A13.Unit(bcts, "bcts", parts)
    A13.check_refit(unit, f"X3 {model}")
    return {"raw": A13.Model([A13.Unit(raw)], "runs", key), "bcts": A13.Model([unit], "runs", key)}


def raw_model(ans, model, panel, A13):
    """The raw answers on the flaky tests as a Model."""
    raw = np.full((len(panel.ids), len(panel.labels)), 1.0 / len(panel.labels))
    for i, (t, f) in enumerate(zip(panel.ids, panel.flaky)):
        if f:
            raw[i] = ans[t]
    return A13.Model([A13.Unit(raw)], "runs", f"x3:repeat:{model}")


def stats(S, F6, A13, panel):
    macro = A13._macro_stat(S, panel.y, panel.flaky, panel.cats)
    return {"macro_f1": lambda P, idx, w: macro(np.nan_to_num(P), idx, w),
            "top1": lambda P, idx, w: F6.topk_stats(np.nan_to_num(P), panel.y, panel.cats, panel.flaky, w)["top1"]}


def check_published(models, st, panel):
    """Jev's saved with-definitions answers give the published FlakeBench macro-F1 (A13's cells) and top-1 (F6)."""
    rows = json.loads(PUBLISHED.read_text(encoding="utf-8"))["rows"]
    ones = np.ones(len(panel.ids))
    bad = []
    for meth in METHODS:
        ref = next(r["point"] for r in rows if r["key"] == ["F4", "FlakeBench", "Jev", meth, "macro_f1"])
        mine = st["macro_f1"](models["jev"]["definitions"][meth].units[0].P, None, ones)
        if abs(mine - ref) > TOL:
            bad.append((meth, mine, ref))
    f6 = json.loads(X1.F6_JSON.read_text(encoding="utf-8"))["categorization"]["FlakeBench"]["models"]["Jev"]
    for meth in METHODS:
        mine = st["top1"](models["jev"]["definitions"][meth].units[0].P, None, ones)
        if abs(mine - f6[meth]["top1"]["point"]) > TOL:
            bad.append((meth, "top-1", mine, f6[meth]["top1"]["point"]))
    return bad


def decide(row, p_holm, metric):
    """(verdict, equivalence) of a names-only-minus-definitions cell under the pre-registered rule."""
    d, thr = row["point"], THRESHOLD[metric]
    moved = row["final"]["verdict"] != "level" and row["final"]["stable"] and p_holm is not None and p_holm < ALPHA
    if moved and abs(d) > thr:
        return ("meaningful drop" if d < 0 else "meaningful rise"), None
    eq = FR.equivalence(row["ci90"], (row["new"]["lo"], row["new"]["hi"]), thr)
    if eq == "equivalent":
        return "equivalent", eq
    return ("difference below the threshold" if moved else "no difference shown"), eq


def prediction(cells):
    """Raw macro-F1's outcome per model: supported, refuted or undetermined."""
    out = {}
    for m in NAMES:
        v = cells[m, "raw", "macro_f1"]["verdict"]
        out[m] = {"meaningful drop": "refuted", "equivalent": "supported"}.get(v, "undetermined")
    return out


def render(r):
    f = lambda c: f"{c['point']:+.3f} [{c['lo']:+.3f}, {c['hi']:+.3f}]"
    L = ["# X3: the six-way question with category names only", "",
         "Generated by `python scripts/names_only.py score` (pre-registered in `results/extensions/PREREG.md`, section 3). "
         "FlakeBench's 276 flaky tests, names-only minus with definitions, 95% interval (decision rule, 10,000 resamples). "
         "Flaky-only macro-F1 and top-1 accuracy; BCTS fitted per fold on the validation tests.", "",
         "| Model | Method | Names only | With definitions | Difference | Verdict |",
         "|---|---|---|---|---|---|"]
    for c in r["cells"]:
        nm = "macro-F1" if c["metric"] == "macro_f1" else "top-1"
        L.append(f"| {NAMES[c['model']]} ({nm}) | {c['method']} | {c['names']:.3f} | {c['definitions']:.3f} | "
                 f"{f(c)} | {c['verdict']} |")
    L += ["", "Prediction (a small drop; most of the signal stays), on raw macro-F1: " +
          "; ".join(f"{NAMES[m]} {v}" for m, v in r["prediction"].items()) + ".",
          "", "Clef-flash's with-definitions answers were asked again in the same session, because its answers on the "
          "smoke tests had changed since October with the same version name.", "",
          "## The same question asked twice (descriptive)", "",
          "The with-definitions question once more on the flaky tests, raw. Jev's first answers are October's.", "",
          "| Model | First | Again | Difference |", "|---|---|---|---|"]
    for c in r["repeat"]:
        nm = "macro-F1" if c["metric"] == "macro_f1" else "top-1"
        L.append(f"| {NAMES[c['model']]} ({nm}) | {c['first']:.3f} | {c['again']:.3f} | {f(c)} |")
    L.append("")
    return "\n".join(L)


def main(out=OUT, resamples=FR.RESAMPLES, workers=FR.WORKERS):
    A13 = FR.A13
    F4, S, F6, E13 = (FR._module(n) for n in ("per_category", "writeup_statistics", "usefulness", "hosted_zeroshot_score"))
    panel, by_id, folds = F4.flakebench_panel()
    order = list(panel.labels)
    models = {}
    for m in NAMES:
        names, defs = answers(m, order, E13)
        models[m] = {"names": arm_models(names, m, panel, by_id, folds, E13, A13, F4),
                     "definitions": arm_models(defs, m, panel, by_id, folds, E13, A13, F4)}
    st = stats(S, F6, A13, panel)
    bad = check_published(models, st, panel)
    if bad:
        raise SystemExit(f"X3: Jev's saved answers differ from the published macro-F1: {bad}")
    cells, info = [], []
    for m in NAMES:
        for meth in METHODS:
            for metric, f in st.items():
                cells.append(A13.Cell(("X3", m, meth, metric), f, models[m]["names"][meth],
                                      b=models[m]["definitions"][meth]))
                info.append((m, meth, metric))
    again = {m: raw_model(read(X3.OUT / "repeat" / f"{m}.jsonl", "category", order), m, panel, A13) for m in NAMES}
    extra = [(m, metric) for m in NAMES for metric in st]
    cells += [A13.Cell(("X3", m, "repeat", metric), st[metric], again[m], b=models[m]["definitions"]["raw"])
              for m, metric in extra]
    ones = np.ones(len(panel.ids))
    print("X3", flush=True)
    rows = FR.final_rows(cells, panel.groups, len(panel.ids), workers, resamples)
    rows, rep_rows = rows[:len(info)], rows[len(info):]
    adj = FR.holm([r["p"] for r in rows])
    out_cells, by = [], {}
    for (m, meth, metric), row, ph in zip(info, rows, adj):
        v, eq = decide(row, ph, metric)
        c = {"model": m, "method": meth, "metric": metric, "point": row["point"], "lo": row["new"]["lo"],
             "hi": row["new"]["hi"], "ci90": row["ci90"], "p": row["p"], "p_holm": ph,
             "stable": row["final"]["stable"], "verdict": v, "equivalence": eq,
             "names": st[metric](models[m]["names"][meth].units[0].P, None, ones),
             "definitions": st[metric](models[m]["definitions"][meth].units[0].P, None, ones)}
        out_cells.append(c)
        by[m, meth, metric] = c
    repeat = [{"model": m, "metric": metric, "first": st[metric](models[m]["definitions"]["raw"].units[0].P, None, ones),
               "again": st[metric](again[m].units[0].P, None, ones), "point": r["point"], "lo": r["new"]["lo"],
               "hi": r["new"]["hi"]} for (m, metric), r in zip(extra, rep_rows)]
    result = {"resamples": resamples, "flaky": int(panel.flaky.sum()), "thresholds": THRESHOLD, "cells": out_cells,
              "repeat": repeat, "prediction": prediction(by)}
    md, js = render(result), json.dumps(result, indent=1, default=float) + "\n"
    barred_found = [w for w in BARRED if w in md + js]
    if barred_found:
        raise SystemExit(f"X3: barred words in the shared output: {barred_found}")
    out.mkdir(parents=True, exist_ok=True)
    (out / "names_only.json").write_text(js, encoding="utf-8")
    (out / "names_only.md").write_text(md, encoding="utf-8")
    print(md)
    return result
