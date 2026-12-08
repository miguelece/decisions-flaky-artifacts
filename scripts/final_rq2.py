"""Write-up W step 3: RQ2 across FlakeBench and ReproFlake (the working notes, W item 2; project decision 2026-10-30 and
2026-11-11).

One table with FlakeBench beside ReproFlake for the same models, raw and BCTS:
* FlakeBench flaky-only macro-F1 (F4), and ReproFlake ID/OD/TD macro-F1 (the preliminary analysis's ranking metric, A2; NIO left
  out) with four-way macro-F1 beside it (project decision, 2026-11-11: "ID/OD/TD, four-way beside");
* each minus its drawn floor and minus length-only, with the interval and k/3 seeds;
* the transfer rows (T), and the sensitivity without the IDoFT-overlap tests (S2).

Intervals and verdicts (project decision, 2026-11-11, "A15's 10k + 1k rest"; A13's decision rule, the two-level interval and 3/3):
* the cells A15 covers (S1's FlakeBench and four-way margins over the floor, S2, T) take A15's 10,000-resample
  two-level intervals, verdicts and stability flags;
* every other cell is computed here at the published 1,000 resamples with A13's machinery and draws (project draws
  seed 20261013, A13's seed and run draws, BCTS refitted per resample): the cells against length-only (project decision,
  "Compute the missing cells"), ID/OD/TD over its drawn floor, and length-only's own row.
Checks (the script stops otherwise): the macro-F1 cells and S1 margins it recomputes equal A13's file (points, both
intervals, verdicts, k/3) to 1e-9; the ID/OD/TD margins' project-only intervals and k/3 equal A2's; FlakeBench
length-only and each model minus it equal A16's; ReproFlake length-only equals F4's.

Limits (project decision, "Recount on the frozen set"): each recounted on the 941 frozen ReproFlake tests beside the count the
working notes give; a count the log took on the frozen set must match.

    python scripts/final_rq2.py      # -> results/final/w/rq2/{rq2.json,rq2.md,rq2.tex} (CPU, about 3 min)
    python scripts/final_rq2.py --cache .scratch/w3/rows.json   # development: reuse the computed rows
"""
import csv
import importlib.util
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

OUT = ROOT / "results" / "final" / "w" / "rq2"
A16_LENGTH = ROOT / "results" / "category_baselines" / "predictions_length.csv"
CHECK_TOL = 1e-9
METHODS = ("raw", "bcts")
FB_MODELS = ("CodeBERT CE", "FlakyLens focal", "RLCD Laya-512", "CE-only Laya-512", "Kev-4B", "Clef", "Clef-flash", "Jev")
RF_MODELS = ("CodeBERT CE", "FlakyLens focal", "RLCD Laya-512", "CE-only Laya-512", "Kev-4B", "Clef", "Clef-flash",
             "Jev")
LENGTH = "Length-only"
DATASET = {"flakebench": "FlakeBench", "reproflake": "ReproFlake"}
BARRED = ("issue", "T4", "A22",
          "review", "Review", "P6", "lesson", "Lesson", "pass_")


def _module(name):
    """A script as a module, registered in sys.modules so a fork pool can pickle its functions."""
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _json(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


# ---------------------------------------------------------------- inputs

def fb_length_probs(panel, path=A16_LENGTH):
    """A16's length-only class probabilities as a matrix in the FlakeBench panel's row and label order (non-flaky
    rows stay 0; flaky-only macro-F1 never reads them)."""
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    cols = {lab: f"p_{lab}" for lab in panel.labels if f"p_{lab}" in rows[0]}
    if len(cols) != len(panel.cats):
        raise SystemExit(f"A16's length-only columns {sorted(cols)} do not cover the {len(panel.cats)} categories")
    pos = {t: i for i, t in enumerate(panel.ids)}
    flaky = {panel.ids[i] for i in np.nonzero(panel.flaky)[0]}
    if {r["test_id"] for r in rows} != flaky:
        raise SystemExit("A16's length-only rows are not the FlakeBench flaky tests")
    P = np.zeros((len(panel.ids), len(panel.labels)))
    for r in rows:
        for j, lab in enumerate(panel.labels):
            if lab in cols:
                P[pos[r["test_id"]], j] = float(r[cols[lab]])
    return P


# ---------------------------------------------------------------- the computed cells

def fb_cells(A13, S, panel, models, length_P):
    stat = A13._macro_stat(S, panel.y, panel.flaky, panel.cats)
    floor = A13._bank_stat(S.F1Bank(S.drawn_predictions(panel), panel.y, panel.flaky, panel.cats), mean=True)
    length = A13._bank_stat(S.F1Bank(S.argmax_labels(length_P, panel.cats)[None], panel.y, panel.flaky, panel.cats))
    cells = []
    for name, ms in models.items():
        for meth, mod in ms.items():
            cells.append(A13.Cell(("per_category", "FlakeBench", name, meth, "macro_f1"), stat, mod, verdict=False))
            cells.append(A13.Cell(("margins", "FlakeBench", name, meth, "margin"), stat, mod, ref=floor))
            cells.append(A13.Cell(("W3", "FlakeBench", name, meth, "minus_length"), stat, mod, ref=length))
    lm = A13.Model([A13.Unit(length_P)], "fixed")
    cells.append(A13.Cell(("W3", "FlakeBench", LENGTH, "raw", "macro_f1"), stat, lm, verdict=False))
    cells.append(A13.Cell(("W3", "FlakeBench", LENGTH, "raw", "margin"), stat, lm, ref=floor))
    return cells


def rf_cells(A13, A2, S, panel, models):
    ID, NIO = panel.labels.index("ID"), panel.labels.index("NIO")
    sec = [panel.labels.index(c) for c in ("ID", "OD", "TD")]
    every, keep = np.ones(len(panel.ids), bool), panel.y != NIO
    four, idodtd = A13._macro_stat(S, panel.y, every, panel.cats), A13._macro_stat(S, panel.y, keep, sec)
    floor4 = A13._bank_stat(S.F1Bank(np.full((1, len(panel.ids)), ID), panel.y, every, panel.cats))
    floor3 = A13._bank_stat(S.F1Bank(A2.drawn_excluding(panel, NIO), panel.y, keep, sec), mean=True)
    L = models[LENGTH]["raw"].units[0].P
    len4 = A13._bank_stat(S.F1Bank(S.argmax_labels(L, panel.cats)[None], panel.y, every, panel.cats))
    len3 = A13._bank_stat(S.F1Bank(S.argmax_labels(L, sec)[None], panel.y, keep, sec))
    cells = []
    for name, ms in models.items():
        for meth, mod in ms.items():
            if name == LENGTH:
                for stat, what in ((four, "macro_f1"), (idodtd, "macro_f1_idodtd")):
                    cells.append(A13.Cell(("W3", "ReproFlake", name, meth, what), stat, mod, verdict=False))
                cells.append(A13.Cell(("W3", "ReproFlake", name, meth, "margin"), four, mod, ref=floor4))
                cells.append(A13.Cell(("W3", "ReproFlake", name, meth, "margin_idodtd"), idodtd, mod, ref=floor3))
                continue
            cells.append(A13.Cell(("per_category", "ReproFlake", name, meth, "macro_f1"), four, mod, verdict=False))
            cells.append(A13.Cell(("per_category", "ReproFlake", name, meth, "macro_f1_idodtd"), idodtd, mod, verdict=False))
            cells.append(A13.Cell(("margins", "ReproFlake", name, meth, "margin"), four, mod, ref=floor4))
            cells.append(A13.Cell(("W3", "ReproFlake", name, meth, "margin_idodtd"), idodtd, mod, ref=floor3))
            cells.append(A13.Cell(("W3", "ReproFlake", name, meth, "minus_length"), four, mod, ref=len4))
            cells.append(A13.Cell(("W3", "ReproFlake", name, meth, "minus_length_idodtd"), idodtd, mod, ref=len3))
    return cells


def compute(workers=None, n_resamples=None):
    A13, S, A2 = _module("two_level"), _module("writeup_statistics"), _module("reproflake_idodtd")
    F4, F7 = _module("per_category"), _module("context_score")
    T7 = F4._module("reproflake_scores")
    workers = A13.WORKERS if workers is None else workers
    n_resamples = A13.N_RESAMPLES if n_resamples is None else n_resamples
    fb_panel, by_id, folds = F4.flakebench_panel()
    rf_panel, data = F4.reproflake_panel(T7)
    fb = A13.flakebench_units(F4, fb_panel, by_id, folds)
    rf = A13.reproflake_units(F4, F7, T7, rf_panel, data)
    rows = []
    for name, panel, cells in (("FlakeBench", fb_panel, fb_cells(A13, S, fb_panel, fb, fb_length_probs(fb_panel))),
                               ("ReproFlake", rf_panel, rf_cells(A13, A2, S, rf_panel, rf))):
        idx, ws = A13.project_draws(panel.groups)
        print(name, flush=True)
        res = A13.resample_all(cells, lambda r: (idx[r], {"main": ws[r]}), len(panel.ids), workers, n_resamples)
        rows += A13.summarize(cells, *res)
    return rows, data


# ---------------------------------------------------------------- checks against the published files

def _close(a, b, tol=CHECK_TOL):
    return (a is None and b is None) or (a is not None and b is not None and abs(float(a) - float(b)) <= tol)


def _same(mine, pub, label, bad, ends=("point", "lo", "hi")):
    for m, p in zip(("point", "lo", "hi"), ends):
        if not _close(mine.get(m), pub[p] if not isinstance(pub, (list, tuple)) else pub[p]):
            bad.append((label, m, mine.get(m), pub[p]))


def check_a13(rows, a13_rows):
    """Recomputed F4 cells and S1 margins against A13's categories file."""
    pub = {tuple(r["key"]): r for r in a13_rows}
    bad, n = [], 0
    for r in rows:
        k = tuple(r["key"])
        if k[0] not in ("per_category", "margins"):
            continue
        p = pub.get(k)
        if p is None:
            bad.append((k, "missing in A13"))
            continue
        n += 1
        for which in ("old", "new"):
            _same({"point": r["point"], **{e: r[which][e] for e in ("lo", "hi")}},
                  {"point": p["point"], "lo": p[which]["lo"], "hi": p[which]["hi"]}, (k, which), bad)
        for f in ("old_verdict", "new_verdict", "k_above"):
            if r.get(f) != p.get(f):
                bad.append((k, f, r.get(f), p.get(f)))
    return bad, n


def check_a2(rows, a2):
    """ID/OD/TD margins over the drawn floor: point, project-only interval and k/3 against A2."""
    bad, n = [], 0
    for r in rows:
        k = r["key"]
        if k[0] != "W3" or k[4] != "margin_idodtd" or k[2] == LENGTH:
            continue
        pub = a2["margins"][k[3]][k[2]]["idodtd"]
        n += 1
        _same({"point": r["point"], "lo": r["old"]["lo"], "hi": r["old"]["hi"]}, pub["margin"], k, bad)
        if r["kind"] == "seeds" and r["k_above"] != pub["k_ahead"]:
            bad.append((k, "k", r["k_above"], pub["k_ahead"]))
    return bad, n


def check_a16(rows, a16):
    """FlakeBench length-only and each compared model minus it (macro-F1) against A16."""
    by = {tuple(r["key"]): r for r in rows}
    bad, n = [], 0
    r = by[("W3", "FlakeBench", LENGTH, "raw", "macro_f1")]
    _same({"point": r["point"], "lo": r["old"]["lo"], "hi": r["old"]["hi"]}, a16["tables"]["length"]["f4"]["macro_f1"],
          "FlakeBench length-only", bad)
    n += 1
    for key, d in a16["differences"].items():
        parts = key.split("|")
        if len(parts) != 4:                               # baseline minus floor ("length|floor|macro_f1")
            continue
        model, meth, base, stat = parts
        if base != "length" or stat != "macro_f1":
            continue
        r = by[("W3", "FlakeBench", model, meth, "minus_length")]
        n += 1
        _same({"point": r["point"], "lo": r["old"]["lo"], "hi": r["old"]["hi"]},
              {"point": d["point"], "lo": d["ci95"][0], "hi": d["ci95"][1]}, key, bad)
        if r["kind"] == "seeds" and r["k_above"] != d["k_ahead"]:
            bad.append((key, "k", r["k_above"], d["k_ahead"]))
    return bad, n


def check_f4_length(rows, f4):
    by = {tuple(r["key"]): r for r in rows}
    pub = f4["datasets"]["ReproFlake"]["models"][LENGTH]["raw"]
    bad = []
    for what, p in (("macro_f1", "macro_f1"), ("macro_f1_idodtd", "macro_f1_secondary")):
        r = by[("W3", "ReproFlake", LENGTH, "raw", what)]
        _same({"point": r["point"], "lo": r["old"]["lo"], "hi": r["old"]["hi"]}, pub[p], ("F4 length", what), bad)
    return bad, 2


def enforce(bad, what):
    if bad:
        raise SystemExit(f"{what}: {len(bad)} values differ from the published file, e.g. {bad[:3]}")


# ---------------------------------------------------------------- limits

LOGGED = {
    "single_category": {"text": "127 of 135 repositories hold one category", "source": "the working notes",
                        "frozen": False},
    "nio": {"text": "NIO is 95% junit-quickcheck (100 of 105)", "source": "the working notes", "frozen": True,
            "count": (100, 105), "project": "junit-quickcheck"},
    "od": {"text": "OD is 69% ormlite-core (85 of 123)", "source": "the working notes", "frozen": True,
           "count": (85, 123), "project": "ormlite-core"},
    "td": {"text": "TD is all Jira", "source": "the working notes", "frozen": False},
    "overlap": {"text": "651 tests overlap IDoFT", "source": "the working notes", "frozen": False, "count": 651},
}


def limits(data):
    """Each limit recounted on the frozen 941 tests (projects as `project_key`)."""
    y, g, src = np.asarray(data.y_lab), np.asarray(data.groups), np.asarray(data.source)
    per = {}
    for p, c in zip(g, y):
        per.setdefault(p, set()).add(c)
    sizes = Counter(len(v) for v in per.values())

    def top(cat):
        c = Counter(g[y == cat])
        p, k = c.most_common(1)[0]
        return {"project": p, "count": int(k), "of": int((y == cat).sum()), "share": k / int((y == cat).sum()),
                "projects": len(c)}

    out = {"tests": int(len(y)),
           "single_category": {"repositories": len(per), "one": sizes.get(1, 0), "two": sizes.get(2, 0),
                               "three_or_more": sum(v for k, v in sizes.items() if k >= 3)},
           "nio": top("NIO"), "od": top("OD"),
           "td": {"tests": int((y == "TD").sum()), "sources": dict(Counter(src[y == "TD"]))},
           "overlap": {"in_frozen": int((~data.no_overlap).sum()), "kept_without": int(data.no_overlap.sum())}}
    bad = []
    for k in ("nio", "od"):
        want = LOGGED[k]
        got = out[k]
        if (got["count"], got["of"]) != want["count"] or want["project"] not in got["project"]:
            bad.append((k, (got["project"], got["count"], got["of"]), want["count"]))
    if set(out["td"]["sources"]) != {"Jira"}:
        bad.append(("td", out["td"]["sources"]))
    enforce(bad, "limits recounted on the frozen set")
    return out


# ---------------------------------------------------------------- assembly

def _cell(r, source):
    """A table cell from a computed or A15 row: point, the two-level interval, verdict, k/3, stability."""
    if r is None:
        return None
    c = {"point": r["point"], "lo": r["new"]["lo"], "hi": r["new"]["hi"], "source": source}
    if "new_verdict" in r:
        c.update(verdict=r["new_verdict"], k=r["k_above"] if r["kind"] == "seeds" else None)
    return c


def assemble(rows, a15_cat, a15_t, not_stable, transfer):
    mine = {tuple(r["key"]): r for r in rows}
    a15c = {tuple(r["key"]): r for r in a15_cat}
    unstable = {tuple(k) for k in not_stable}

    def a15(k):
        c = _cell(a15c.get(k), "A15, 10,000 resamples")
        if c is not None:
            c["stable"] = k not in unstable
        return c

    def here(k):
        return _cell(mine.get(k), "computed here, 1,000 resamples")

    table = []
    for name in RF_MODELS + (LENGTH,):
        for meth in METHODS:
            if name == LENGTH and meth != "raw":
                continue
            fb_in = name in FB_MODELS or name == LENGTH
            fam = "W3" if name == LENGTH else "per_category"
            row = {"model": name, "method": meth,
                   "flakebench": None if not fb_in else {
                       "macro_f1": here((fam if name != LENGTH else "W3", "FlakeBench", name, meth, "macro_f1")),
                       "minus_floor": here(("W3", "FlakeBench", name, meth, "margin")) if name == LENGTH
                       else a15(("margins", "FlakeBench", name, meth, "margin")),
                       "minus_length": None if name == LENGTH else here(("W3", "FlakeBench", name, meth,
                                                                         "minus_length"))},
                   "idodtd": {"macro_f1": here((fam, "ReproFlake", name, meth, "macro_f1_idodtd")),
                              "minus_floor": here(("W3", "ReproFlake", name, meth, "margin_idodtd")),
                              "minus_length": None if name == LENGTH else here(("W3", "ReproFlake", name, meth,
                                                                                "minus_length_idodtd"))},
                   "four_way": {"macro_f1": here((fam, "ReproFlake", name, meth, "macro_f1")),
                                "minus_floor": here(("W3", "ReproFlake", name, meth, "margin")) if name == LENGTH
                                else a15(("margins", "ReproFlake", name, meth, "margin")),
                                "minus_length": None if name == LENGTH else here(("W3", "ReproFlake", name, meth,
                                                                                  "minus_length"))}}
            table.append(row)

    t15 = {tuple(r["key"]): r for r in a15_t}
    trans = []
    for src, tgt in (("flakebench", "reproflake"), ("reproflake", "flakebench")):
        d = transfer["main"][f"{src}_to_{tgt}"]
        for name, m in d["models"].items():
            for meth in METHODS:
                s = m["summary"].get(meth)
                if s is None:
                    continue
                cells = {}
                for what in ("transfer_minus_floor", "transfer_minus_in_dataset"):
                    k = ("category_transfer", "main", src, tgt, name, meth, what)
                    c = _cell(t15.get(k), "A15, 10,000 resamples")
                    if c is not None:
                        c["stable"] = k not in unstable
                    cells[what] = c
                trans.append({"from": src, "to": tgt, "model": name, "method": meth, "n": d["n"],
                              "floor": d["floors"][d["floors"]["better"]],
                              "transfer": s["transfer"]["macro_f1"]["mean"],
                              "in_dataset": (s.get("in_dataset") or {}).get("macro_f1", {}).get("mean"),  # transfer-only
                              **cells})

    sens = []
    for name in RF_MODELS + (LENGTH,):
        for meth in METHODS:
            k_f = ("sensitivities", "without_idoft_overlap", name, meth, "minus_floor")
            if k_f not in a15c:
                continue
            row = {"model": name, "method": meth, "minus_floor": a15(k_f)}
            if name != LENGTH:
                row["minus_length"] = a15(("sensitivities", "without_idoft_overlap", name, meth, "minus_length"))
            sens.append(row)
    return table, trans, sens


# ---------------------------------------------------------------- rendering

def f3(x, sign=False):
    return "—" if x is None else (f"{x:+.3f}" if sign else f"{x:.3f}").replace("-", "−")


def mark_labellings(table, l9_rq2):
    """L10 (the project decisions of 2026-11-24; project decision, "Yes, cover RQ2"): flag each FlakeBench margin whose decision-rule
    verdict differs when the conflicting tests are left out (`results/label_conflicts/rq2_conflicts.json`); flaky wins changes no
    category label. Returns the flagged cells as [model, method, cell]."""
    differs = {(c["key"][2], c["key"][3], "minus_floor" if c["key"][4] == "margin" else "minus_length")
               for c in l9_rq2["cells"] if c["differs"]}
    marked = []
    for row in table:
        fb = row.get("flakebench")
        for cell in ("minus_floor", "minus_length"):
            if fb and fb.get(cell) is not None and (row["model"], row["method"], cell) in differs:
                fb[cell]["labelling"] = True
                marked.append([row["model"], row["method"], cell])
    return marked


def md_cell(c, sign=False):
    if c is None:
        return "—"
    s = f"{f3(c['point'], sign)} [{f3(c['lo'], sign)}, {f3(c['hi'], sign)}]"
    if "verdict" in c:
        if c.get("k") is not None:
            s += f" {c['k']}/3"
        if c["verdict"] != "level":
            s += f" **{c['verdict']}**"
        if c.get("stable") is False:
            s += " †"
        if c.get("labelling"):
            s += " ‡"
    return s


CAPTION = ("Category macro-F1 on FlakeBench (flaky-only, 276 flaky tests, five categories) beside ReproFlake "
           "(ID/OD/TD, 836 tests without NIO; four-way, 941 tests), raw and BCTS (fix-absent), pooled over the four "
           "test folds; one prediction per test. Each value with its 95% two-level interval (projects, seeds and, "
           "on ReproFlake, Jev's two runs resampled, BCTS refitted in each resample; Jev answered FlakeBench once). Differences against the drawn floor (FlakeBench "
           "0.181; ID/OD/TD 0.315; four-way 0.209) and against length-only: k/3 = seeds whose own interval is above "
           "zero; **ahead** = the two-level interval excludes zero and, for fine-tuned models, all three seeds agree. "
           "FlakeBench and four-way floor margins use 10,000 resamples († not stable there); every other cell "
           "1,000. Hosted models answer once (no k/3). ‡ the FlakeBench verdict differs when the conflicting tests "
           "(each pair of identical tests with both labels) are left out.")


def render_md(r):
    L = ["# W step 3: RQ2 across FlakeBench and ReproFlake", "",
         "`python scripts/final_rq2.py` (project decision, 2026-11-11: ID/OD/TD with four-way beside; the cells against length-only "
         "computed; the limits recounted on the frozen set).", "",
         "## RQ2 across both datasets", "", CAPTION, ""]
    L += ["| Model | Method | FlakeBench macro-F1 | − floor | − length-only | ReproFlake ID/OD/TD | − floor | "
          "− length-only | ReproFlake four-way | − floor | − length-only |", "|" + "---|" * 11]
    for row in r["table"]:
        fb = row["flakebench"] or {}
        cells = [md_cell(fb.get("macro_f1")), md_cell(fb.get("minus_floor"), True),
                 md_cell(fb.get("minus_length"), True)] if row["flakebench"] else ["—"] * 3
        for blk in ("idodtd", "four_way"):
            b = row[blk]
            cells += [md_cell(b["macro_f1"]), md_cell(b["minus_floor"], True), md_cell(b["minus_length"], True)]
        L.append(f"| {row['model']} | {'raw' if row['method'] == 'raw' else 'BCTS'} | " + " | ".join(cells) + " |")
    L += ["", "FlakyLens focal is FlakyLens's loss and class weighting under this project's training protocol "
          "(patience 5), beside CodeBERT CE, the same backbone with cross-entropy. Length-only has no calibration "
          "(raw).", "",
          "## Transfer (T)", "",
          "Macro-F1 on the categories both datasets share (ID/OD/TD after the category transfer's mapping), trained on one dataset and "
          "tested on the other, raw and BCTS, pooled over the four test folds of the target; one prediction per test "
          "(836 target tests on ReproFlake, 243 target tests on FlakeBench). Points are seed means; differences carry A15's 95% "
          "two-level interval at 10,000 resamples and k/3. Raw is the category transfer's primary method; BCTS is flagged (fits on the "
          "source's validation tests).", "",
          "| From → to | Model | Method | Transfer | − floor | − in-dataset |", "|---|---|---|---|---|---|"]
    for t in r["transfer"]:
        L.append(f"| {DATASET[t['from']]} → {DATASET[t['to']]} | {t['model']} | {'raw' if t['method'] == 'raw' else 'BCTS'} | "
                 f"{f3(t['transfer'])} | {md_cell(t['transfer_minus_floor'], True)} | "
                 f"{md_cell(t['transfer_minus_in_dataset'], True)} |")
    lim = r["limits"]
    L += ["", "## Limits", "",
          f"Recounted on the {lim['tests']} frozen ReproFlake tests (projects as the folds group them), beside the "
          "count the logs give.", "",
          "| Limit | Logged | Source | Frozen set |", "|---|---|---|---|"]
    sc, nio, od, td, ov = lim["single_category"], lim["nio"], lim["od"], lim["td"], lim["overlap"]
    L.append(f"| One category per repository | {LOGGED['single_category']['text']} | "
             f"`{LOGGED['single_category']['source']}` | {sc['one']} of {sc['repositories']} ({sc['two']} hold two, "
             f"{sc['three_or_more']} three or more) |")
    L.append(f"| NIO from one project | {LOGGED['nio']['text']} | `{LOGGED['nio']['source']}` | "
             f"{nio['count']} of {nio['of']} ({100 * nio['share']:.0f}%) {nio['project']}; {nio['projects']} projects |")
    L.append(f"| OD mostly one project | {LOGGED['od']['text']} | `{LOGGED['od']['source']}` | "
             f"{od['count']} of {od['of']} ({100 * od['share']:.0f}%) {od['project']}; {od['projects']} projects |")
    L.append(f"| TD from one source | {LOGGED['td']['text']} | `{LOGGED['td']['source']}` | "
             + ", ".join(f"{k} {v}" for k, v in td["sources"].items()) + f" of {td['tests']} |")
    L.append(f"| Overlap with IDoFT | {LOGGED['overlap']['text']} | `{LOGGED['overlap']['source']}` | "
             f"{ov['in_frozen']} of the frozen tests; {ov['kept_without']} without them |")
    L += ["", "## Without the IDoFT-overlap tests (S2)", "",
          f"Four-way macro-F1 on {lim['overlap']['kept_without']} tests (the frozen ReproFlake tests outside the "
          "overlap), "
          "raw and BCTS, pooled over the four test folds; one prediction per test. Differences with A15's 95% "
          "two-level interval at 10,000 resamples and k/3 († not stable there).", "",
          "| Model | Method | − floor | − length-only |", "|---|---|---|---|"]
    for s in r["sensitivity"]:
        L.append(f"| {s['model']} | {'raw' if s['method'] == 'raw' else 'BCTS'} | {md_cell(s['minus_floor'], True)} | "
                 f"{md_cell(s.get('minus_length'), True)} |")
    L += ["", "## Checks", ""]
    for k, v in r["checks"].items():
        L.append(f"- {k}: {v} values, all within {CHECK_TOL:g}.")
    return "\n".join(L) + "\n"


def tex_cell(c, sign=False):
    if c is None:
        return "---"
    s = f3(c["point"], sign).replace("−", "$-$")
    if c.get("verdict") == "ahead":
        s = rf"\textbf{{{s}}}"
    if c.get("k") is not None:
        s += f"\\,{c['k']}/3"
    if c.get("stable") is False:
        s += r"$^\dagger$"
    if c.get("labelling"):
        s += r"$^\ddagger$"
    return s


def render_tex(r):
    L = [r"\begin{table*}[t]", r"\centering", r"\small",
         r"\caption[RQ2 across FlakeBench and ReproFlake]{" + CAPTION.replace("**ahead**", "bold").replace("%", r"\%")
         .replace("†", r"$^\dagger$").replace("‡", r"$^\ddagger$").replace("−", "$-$") + "}", r"\label{tab:rq2}",
         r"\begin{tabular}{llrrrrrrrrr}", r"\toprule",
         r" & & \multicolumn{3}{c}{FlakeBench flaky-only} & \multicolumn{3}{c}{ReproFlake ID/OD/TD} & "
         r"\multicolumn{3}{c}{ReproFlake four-way} \\",
         r"\cmidrule(lr){3-5}\cmidrule(lr){6-8}\cmidrule(lr){9-11}",
         r"Model & Method & F1 & $-$floor & $-$length & F1 & $-$floor & $-$length & F1 & $-$floor & $-$length \\",
         r"\midrule"]
    for row in r["table"]:
        fb = row["flakebench"]
        cells = ([tex_cell(fb["macro_f1"]), tex_cell(fb["minus_floor"], True), tex_cell(fb["minus_length"], True)]
                 if fb else ["---"] * 3)
        for blk in ("idodtd", "four_way"):
            b = row[blk]
            cells += [tex_cell(b["macro_f1"]), tex_cell(b["minus_floor"], True), tex_cell(b["minus_length"], True)]
        L.append(f"{row['model']} & {'raw' if row['method'] == 'raw' else 'BCTS'} & " + " & ".join(cells) + r" \\")
    L += [r"\bottomrule", r"\end{tabular}", r"\end{table*}"]
    return "\n".join(L) + "\n"


def barred_words(text):
    return [w for w in BARRED if w in text]


def _default(o):
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        return float(o)
    if isinstance(o, np.bool_):
        return bool(o)
    raise TypeError(type(o))


def main(out=OUT, workers=None, cache=None):
    """`cache` (development only): a file the computed rows are saved to, and read back from when it exists."""
    if cache is not None and Path(cache).exists():
        rows = json.loads(Path(cache).read_text(encoding="utf-8"))
        data = _module("per_category")._module("reproflake_scores").Data()
    else:
        rows, data = compute(workers)
        if cache is not None:
            Path(cache).write_text(json.dumps(rows, default=_default) + "\n", encoding="utf-8")
    a13 = _json("results/two_level/categories.json")["rows"]
    checks = {}
    for what, (bad, n) in (("A13 macro-F1 cells and S1 margins", check_a13(rows, a13)),
                           ("A2 ID/OD/TD margins", check_a2(rows, _json("results/reproflake_idodtd/reproflake_idodtd.json"))),
                           ("A16 FlakeBench length-only", check_a16(rows, _json("results/category_baselines/category_baselines.json"))),
                           ("F4 ReproFlake length-only", check_f4_length(rows, _json("results/per_category/per_category.json")))):
        enforce(bad, what)
        checks[what] = n
    lim = limits(data)
    a15 = _json("results/borderline/borderline.json")
    table, trans, sens = assemble(rows, _json("results/borderline/categories.json")["rows"],
                                  _json("results/borderline/category_transfer.json")["rows"], [x["key"] for x in a15["not_stable"]],
                                  _json("results/category_transfer/transfer.json"))
    marked = mark_labellings(table, _json("results/label_conflicts/rq2_conflicts.json"))
    slim = [{k: v for k, v in r.items() if k != "per_unit"} for r in rows if r["key"][0] == "W3"]
    result = {"resamples": {"computed": 1000, "a15": a15["resamples"]}, "computed": slim, "table": table,
              "labelling_changes": marked,
              "transfer": trans, "sensitivity": sens, "limits": lim, "logged_limits": LOGGED, "checks": checks}
    md, tex = render_md(result), render_tex(result)
    blob = md + tex + json.dumps(result, default=_default, ensure_ascii=False)
    found = barred_words(blob)
    if found:
        raise SystemExit(f"barred words in the shared output: {found}")
    labelled = re.findall(r"\bA\d+'s|\(F\d+\)", tex)       # the project decisions of 2026-11-24: none in the report's table
    if labelled:
        raise SystemExit(f"internal task labels in rq2.tex: {labelled}")
    out.mkdir(parents=True, exist_ok=True)
    (out / "rq2.json").write_text(json.dumps(result, indent=1, default=_default, ensure_ascii=False) + "\n",
                                  encoding="utf-8")
    (out / "rq2.md").write_text(md, encoding="utf-8")
    (out / "rq2.tex").write_text(tex, encoding="utf-8")
    return result


if __name__ == "__main__":
    args = sys.argv[1:]
    main(cache=args[args.index("--cache") + 1] if "--cache" in args else None)
