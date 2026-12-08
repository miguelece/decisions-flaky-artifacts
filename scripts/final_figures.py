"""Write-up W step 4: the final figure set (the working notes 3; project decision 2026-11-11), in P2's style (PDF for ACM
sigconf, grayscale-safe: every series differs by marker or line style). It reads only saved outputs.

  g1_margins.pdf             G1, macro-F1 minus the drawn floor from W step 3's RQ2 table (`results/final/w/rq2/rq2.json`;
                             project decision: "RQ2 table, 3 panels"): FlakeBench, ReproFlake ID/OD/TD and four-way, raw and BCTS,
                             each with the interval the table prints (two-level; A15's 10,000 resamples where A15 covers
                             the cell), length-only as its own row. Two columns wide.
  g2_category_auprc_*.pdf    G2 as P2 drew it (`report_package.fig_category_auprc`, F4): per-category AUPRC among flaky tests against the
                             base rate, raw and BCTS. One column.
  g3_reliability.pdf         G3 from `results/figures/figures.json` (Kev-4B seed 42 and Jev), as P2, with each ECE's
                             smallest bin from A31 (`results/table_hygiene/table_hygiene.json`) in the legend. One column.
  g4a_prevalence.pdf         G4a under ADR 0006's amendment (project decision: "Brier skill, symlog y"): Brier skill against each
                             fold's own flaky share in the draw (A17's `brier_skill_rule`, `results/metric_definitions/
                             prevalence.json`) by flaky share, per model and method; line = mean over seeds of the
                             per-draw mean, band = the lowest 2.5% and highest 97.5% draw percentile over seeds, so a
                             band wholly above zero is "robust at that share" (filled marker). Two columns wide.
  g4b_risk_coverage.pdf      A18's risk-coverage figure redrawn (project decision: "A18's, restyled"; G4b retired): FlakeBench and
                             IDoFT, raw and Platt, mean over seeds, Kev-4B's random and oracle orders, length-only and
                             the majority class. Two columns wide.

Checks (the script stops otherwise): G3's ECE values equal A31's to 1e-9; the shares where G4a's band is above zero
equal A17's robustness verdicts for every model and method; every RQ2 cell drawn exists in the table.
    python scripts/final_figures.py [--preview DIR]   # -> results/final/figures/; DIR gets grayscale PNG copies
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "final" / "figures"
SRC = {"rq2": "results/final/w/rq2/rq2.json", "f4": "results/per_category/per_category.json",
       "g": "results/figures/figures.json", "a31": "results/table_hygiene/table_hygiene.json",
       "a17_prev": "results/metric_definitions/prevalence.json", "a17": "results/metric_definitions/metric_definitions.json",
       "a18": "results/risk_coverage/risk_coverage.json"}
BARRED = ("issue", "T4", "A22",
          "review", "Review", "P6", "lesson", "Lesson", "pass_")
COLUMN_IN, PAGE_IN = 3.33, 7.0          # ACM sigconf column and text widths
TOL = 1e-9
METHODS = ("raw", "bcts")
PREVIEW = None


def _module(name):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


P2 = _module("report_package")


def J(key):
    return json.loads((ROOT / SRC[key]).read_text(encoding="utf-8"))


def enforce(bad, what):
    if bad:
        raise SystemExit(f"{what}: {len(bad)} mismatches, first {bad[:5]}")


def _save(fig, path):
    P2.PREVIEW = PREVIEW
    P2._save(fig, path)
    plt.close(fig)


def _legend_once(fig, axes, **kw):
    h, l = [], []
    for ax in np.ravel(axes):
        for hh, ll in zip(*ax.get_legend_handles_labels()):
            if ll not in l:
                h.append(hh)
                l.append(ll)
    fig.legend(h, l, frameon=False, **kw)
    return l


# ---------------------------------------------------------------- G1

G1_PANELS = (("flakebench", "FlakeBench, flaky-only"), ("idodtd", "ReproFlake, ID/OD/TD"),
             ("four_way", "ReproFlake, four-way"))


def g1_cells(rq2):
    """{panel: {model: {method: cell}}} from the RQ2 table's `minus_floor` cells (None cells left out)."""
    out = {}
    for row in rq2["table"]:
        for key, _ in G1_PANELS:
            c = (row.get(key) or {}).get("minus_floor")
            if c is not None:
                out.setdefault(key, {}).setdefault(row["model"], {})[row["method"]] = c
    return out


def g1(rq2, path):
    cells = g1_cells(rq2)
    models = list(dict.fromkeys(r["model"] for r in rq2["table"]))
    fig, axes = plt.subplots(1, 3, figsize=(PAGE_IN, 2.5), sharex=True, sharey=True)
    for ax, (key, title) in zip(axes, G1_PANELS):
        for i, name in enumerate(models):
            y = len(models) - 1 - i
            for method, off, filled in (("raw", 0.17, True), ("bcts", -0.17, False)):
                c = cells.get(key, {}).get(name, {}).get(method)
                if c is None:
                    continue
                ax.errorbar(c["point"], y + off, xerr=[[c["point"] - c["lo"]], [c["hi"] - c["point"]]], fmt="o",
                            ms=3, color="black", mfc="black" if filled else "white", mew=0.7, elinewidth=0.7,
                            label=("Raw" if method == "raw" else "BCTS") if i == 0 else None)
                if c.get("stable") is False:
                    ax.annotate("†", (c["hi"], y + off), xytext=(2, -2), textcoords="offset points", fontsize=6)
        ax.axvline(0, color="#555555", linewidth=0.6)
        ax.set_yticks(range(len(models)), models[::-1])
        ax.set_title(title, loc="left")
        ax.set_xlabel("Macro-F1 minus floor")
    _legend_once(fig, axes, loc="upper right", ncol=2)
    fig.tight_layout(pad=0.3, rect=(0, 0, 1, 0.93))
    _save(fig, path)
    return cells


# ---------------------------------------------------------------- G3

def g3_bins(g3, a31, tol=TOL):
    """{(task, model, run, method): A31's ECE row} for G3's drawn and tabulated runs; stops unless A31's ECE equals
    the figure's."""
    rows = {(r["task"], r["model"], r["run"], r["method"]): r for r in a31["ece"] if r["source"].startswith("G3")}
    bad, out = [], {}
    for task, models in g3.items():
        for name, runs in models.items():
            for run, t in runs.items():
                for method in ("raw", "calibrated"):            # A31 names the calibrated row by its method
                    r = rows.get((task, name, run, "raw" if method == "raw" else t["calibration"].lower()))
                    if r is None or abs(r["ece"] - t[method]["ece"]) > tol:
                        bad.append((task, name, run, method, None if r is None else r["ece"], t[method]["ece"]))
                    else:
                        out[(task, name, run, method)] = r
    enforce(bad, "G3's ECE against A31")
    return out


def g3(g3_tables, bins, path, seed="42"):
    fig, axes = plt.subplots(2, 2, figsize=(COLUMN_IN, 3.7))
    drawn = {}
    for col, (task, models) in enumerate(g3_tables.items()):
        for row, name in enumerate(("Kev-4B", "Jev")):
            ax = axes[row, col]
            run = seed if seed in models[name] else next(iter(models[name]))
            t = models[name][run]
            ax.plot([0, 1], [0, 1], color="#999999", linewidth=0.6, linestyle=":")
            for method, style in (("raw", dict(color="#666666", linestyle="--", marker="o", mfc="white")),
                                  ("calibrated", dict(color="black", linestyle="-", marker="s"))):
                b = t[method]["bins"]
                small = bins[(task, name, run, method)]["min_n"]
                lab = (f"{'raw' if method == 'raw' else P2.mname(t['calibration'].lower())}: ECE "
                       f"{t[method]['ece']:.3f}\nsmallest bin {small}")
                ax.plot([r["mean_score"] for r in b], [r["observed"] for r in b], ms=2.5, linewidth=0.9, label=lab,
                        **style)
                drawn[f"{task}|{name}|{run}|{method}"] = {"ece": t[method]["ece"], "min_bin": small,
                                                          "bins": [{k: r[k] for k in ("n", "mean_score", "observed")}
                                                                   for r in b]}
            ax.set_xlim(0, 1)
            ax.set_ylim(0, 1)
            ax.set_aspect("equal")
            what = "FlakeBench P(flaky)" if task.startswith("FlakeBench") else "ReproFlake top label"
            ax.set_title(f"{name}{' (seed ' + run + ')' if run != 'zero-shot' else ''}\n{what}", loc="left",
                         fontsize=6)
            ax.legend(frameon=False, loc="upper left", fontsize=4.5, handlelength=1.5)
            if row == 1:
                ax.set_xlabel("Mean predicted probability")
            if col == 0:
                ax.set_ylabel("Observed rate")
    fig.tight_layout(pad=0.3)
    _save(fig, path)
    return drawn


# ---------------------------------------------------------------- G4a

PREV_METHODS = {"raw": ("Raw", "-", "o", "#000000"), "ts": ("TS", "--", "s", "#444444"),
                "cal": ("Platt / BCTS", "-.", "^", "#666666"), "cal_em": ("Platt / BCTS + EM", ":", "D", "#888888"),
                "known_prior": ("Known prior", (0, (5, 1)), "v", "#aaaaaa")}
METRIC = "brier_skill_rule"
SKILL_TICKS = (-10, -1, -0.1, 0, 0.1)


def panel_title(label):
    """The run's label without a plan id ("Kev-4B, balanced (E5)" -> "Kev-4B, balanced")."""
    return re.sub(r" \([A-Z]\d+\)", "", label)


def prevalence_lines(model, metric=METRIC):
    """{method: {shares, mean, lo, hi, robust}}: mean over seeds of the per-draw mean; lo the lowest 2.5% and hi the
    highest 97.5% draw percentile over seeds; robust where every seed's 2.5% percentile is above zero."""
    per_seed = list(model["per_seed"].values())
    shares = sorted(per_seed[0], key=float)
    out = {}
    for method in per_seed[0][shares[0]]["methods"]:
        v = [[s[sh]["methods"][method][metric] for s in per_seed] for sh in shares]
        out[method] = {"shares": [float(sh) for sh in shares],
                       "mean": [float(np.mean([x["mean"] for x in row])) for row in v],
                       "lo": [min(x["lo"] for x in row) for row in v],
                       "hi": [max(x["hi"] for x in row) for row in v],
                       "robust": [all(x["lo"] > 0 for x in row) for row in v]}
    return out


def check_robust(lines, a17):
    """The shares where the band is above zero against A17's per-share robustness, every model and method."""
    bad, n = [], 0
    for key, methods in lines.items():
        for method, l in methods.items():
            want = a17["prevalence"].get(f"{key}:{method}")
            n += 1
            got = {f"{s:g}": r for s, r in zip(l["shares"], l["robust"])}
            if want is None or got != want["at_share"]:
                bad.append((key, method, got, None if want is None else want["at_share"]))
            elif [lo > 0 for lo in l["lo"]] != l["robust"]:
                bad.append((key, method, "band"))
    if n != len(a17["prevalence"]):
        bad.append(("rows", n, len(a17["prevalence"])))
    enforce(bad, "G4a against A17's robustness")
    return n


def g4a(prev, a17, path):
    lines = {k: prevalence_lines(m) for k, m in prev["models"].items()}
    n_rows = check_robust(lines, a17)
    fig, axes = plt.subplots(2, 4, figsize=(PAGE_IN, 3.9), sharex=True, sharey=True)
    for ax, (key, m) in zip(axes.flat, prev["models"].items()):
        for method, l in lines[key].items():
            lab, ls, mk, c = PREV_METHODS[method]
            ax.fill_between(l["shares"], l["lo"], l["hi"], color=c, alpha=0.10, linewidth=0)
            ax.plot(l["shares"], l["mean"], linestyle=ls, color=c, linewidth=0.9, label=lab)
            for s, y, r in zip(l["shares"], l["mean"], l["robust"]):
                ax.plot(s, y, marker=mk, ms=3, color=c, mfc=c if r else "white", mew=0.6, linestyle="none")
        ax.axhline(0, color="black", linewidth=0.6)
        ax.set_xscale("log")
        ax.set_yscale("symlog", linthresh=0.1, linscale=1.0)
        ax.set_yticks(SKILL_TICKS, [f"{t:g}".replace("-", "−") for t in SKILL_TICKS])
        ax.set_xticks(l["shares"], [f"{100 * s:g}%" for s in l["shares"]], rotation=45)
        ax.minorticks_off()
        runs = len(m["per_seed"])
        ax.set_title(f"{panel_title(m['label'])} ({runs} {'seeds' if m['kind'] == 'trained' else 'run'})",
                     loc="left", fontsize=6)
    for ax in axes[:, 0]:
        ax.set_ylabel("Brier skill (symlog)")
    for ax in axes[-1]:
        ax.set_xlabel("Flaky share of the draw")
    last = axes.flat[len(prev["models"])]
    last.axis("off")
    h, l = [], []
    for ax in axes.flat[:len(prev["models"])]:
        for hh, ll in zip(*ax.get_legend_handles_labels()):
            if ll not in l:
                h.append(hh)
                l.append(ll)
    h.append(last.plot([], [], marker="o", ms=3, color="black", linestyle="none")[0])
    l.append("Filled: robust at the share")
    last.legend(h, l, frameon=False, loc="center", fontsize=6)
    for ax in axes.flat[len(prev["models"]) + 1:]:
        ax.axis("off")
    fig.tight_layout(pad=0.3)
    _save(fig, path)
    return {"lines": lines, "rows_checked": n_rows}


# ---------------------------------------------------------------- G4b (A18)

RC_MARKERS = {**P2.MARKERS}
RC_GREYS = {**P2.GREYS}
DATASETS = (("flakebench", "FlakeBench"), ("idoft", "IDoFT"))
REFERENCE_MODEL = "Kev-4B"


def g4b(a18, path):
    fig, axes = plt.subplots(2, 2, figsize=(PAGE_IN, 4.4))
    drawn = {}
    for row, (ds, dname) in zip(axes, DATASETS):
        d, s = a18[ds], a18[ds]["summary"]
        for ax, m in zip(row, ("raw", "platt")):
            top = 0.0
            for name, by in s.items():
                c = by[m]["curve"]
                if len(c["coverage"]) != 101:
                    raise SystemExit(f"{ds} {name} {m}: curve has {len(c['coverage'])} points, not 101")
                ax.plot(c["coverage"][1:], c["risk"][1:], color=RC_GREYS[name], linewidth=0.8,
                        marker=RC_MARKERS[name], ms=2.5, markevery=20, label=name)
                drawn.setdefault(f"{ds}|{m}", {})[name] = {"coverage": c["coverage"][1:], "risk": c["risk"][1:],
                                                           "seeds": by[m]["seeds"]}
                top = max(top, max(c["risk"][1:]))
            lc = d["length_only"]["curve"]
            ax.plot(lc["coverage"][1:], lc["risk"][1:], color="black", linestyle="--", linewidth=0.9,
                    label="Length-only")
            ref = s[REFERENCE_MODEL][m]
            ax.plot(ref["curve_random"]["coverage"][1:], ref["curve_random"]["risk"][1:], color="#bbbbbb",
                    linestyle="-.", linewidth=0.9, label=f"{REFERENCE_MODEL}, random order")
            ax.plot(ref["curve_oracle"]["coverage"][1:], ref["curve_oracle"]["risk"][1:], color="#bbbbbb",
                    linewidth=1.6, label=f"{REFERENCE_MODEL}, oracle order")
            ax.axhline(d["majority_error"], color="#555555", linewidth=0.7, linestyle=":", label="Majority class")
            ax.set_xlim(0, 1)
            ax.set_ylim(0, min(1.0, 1.08 * max(top, d["majority_error"], max(lc["risk"][1:]))))
            ax.set_title(f"{dname}, {'raw' if m == 'raw' else 'Platt'}", loc="left")
            ax.set_xlabel("Coverage (share labelled, most confident first)")
            ax.set_ylabel("Risk (share of labels wrong)")
            drawn[f"{ds}|{m}"]["length_only"] = {"coverage": lc["coverage"][1:], "risk": lc["risk"][1:]}
        drawn[ds] = {"n": d["n"], "n_flaky": d["n_flaky"], "majority_error": d["majority_error"]}
    _legend_once(fig, axes, loc="lower center", ncol=6, handlelength=2.2, columnspacing=1.0)
    fig.tight_layout(pad=0.3, rect=(0, 0.09, 1, 1))
    _save(fig, path)
    return drawn


# ---------------------------------------------------------------- captions and record

def captions(rq2, a17_prev, a18):
    fb, io = a18["flakebench"], a18["idoft"]
    return {
        "g1_margins.pdf": (
            "Macro-F1 minus the drawn floor per model, raw (filled) and BCTS (open; fix-absent), pooled over the four "
            "test folds; one prediction per test. FlakeBench flaky-only (276 flaky tests, floor 0.181), ReproFlake "
            "ID/OD/TD (836 tests, floor 0.315) and four-way (941 tests, floor 0.209). Each point with its 95% "
            "two-level interval (projects, seeds and Jev's two runs resampled), as in the RQ2 table: A15's 10,000 "
            "resamples for the FlakeBench and four-way margins of the models (they are not stable there where "
            "marked †), 1,000 for ID/OD/TD and length-only."),
        "g2_category_auprc_raw.pdf": (
            "Per-category AUPRC among flaky tests (each category against the others), raw, averaged over the four "
            "test folds where the category has positives and negatives; one prediction per test; FlakeBench 276 "
            "flaky tests, ReproFlake 941 tests. Dashed: the category's base rate (chance AUPRC). Each point with its "
            "95% project-cluster bootstrap interval (1,000 resamples)."),
        "g2_category_auprc_bcts.pdf": (
            "As the raw figure, after BCTS (fix-absent) fitted on validation tests only: per-category AUPRC among "
            "flaky tests averaged over the four test folds, one prediction per test; FlakeBench 276 flaky tests, "
            "ReproFlake 941 tests. Dashed: the base rate. Each point with its 95% project-cluster bootstrap interval "
            "(1,000 resamples)."),
        "g3_reliability.pdf": (
            "Reliability diagrams, raw against calibrated, one prediction per test: FlakeBench detection P(flaky) "
            "(8,210 tests, four test folds pooled; Platt fitted on validation tests) and ReproFlake four-way top-label confidence (941 tests; "
            "BCTS, fix-absent). Kev-4B seed 42; Jev answers once. 15 equal-width bins, a bin under 10 predictions "
            "merged into its neighbour for drawing; the legend gives each ECE (15 bins, unmerged) and its smallest "
            "bin. No interval is drawn."),
        "g4a_prevalence.pdf": (
            f"Prevalence (RQ3a). Brier skill against each test fold's own flaky share in the draw, by flaky share: "
            f"FlakeBench's four test "
            f"folds resampled to each share, {a17_prev['n_draws']} pooled draws of 8,210 tests per share, one "
            f"prediction per test; per model and method (raw, "
            "TS, Platt or BCTS fitted on validation tests, with EM, and the known prior for the balanced runs). "
            "Line: mean over seeds of the per-draw mean; band: the lowest 2.5% and highest 97.5% draw percentile "
            "over seeds (a 95% draw interval, no project resampling). Filled marker: the band is above zero, robust "
            "at that share; robust to prevalence needs every share. Symmetric-log y axis, linear within ±0.1."),
        "g4b_risk_coverage.pdf": (
            f"Risk against coverage when labelling automatically: FlakeBench ({fb['n']:,} tests, {fb['n_flaky']} "
            f"flaky) and IDoFT ({io['n']:,} tests), four test folds pooled, one prediction per test, raw and Platt "
            "(fitted per fold on validation tests); mean over seeds, no interval. Risk = share of the automatically "
            "labelled tests whose label is wrong (labelled flaky when P(flaky) >= 0.5, most confident "
            "max(p, 1 - p) first). Grey: Kev-4B's labels in random order (flat) and with every correct label first "
            "(oracle). Dotted: labelling every test with the majority class. Y scales differ."),
    }


SOURCES = {"g1_margins.pdf": ["rq2"], "g2_category_auprc_raw.pdf": ["f4"], "g2_category_auprc_bcts.pdf": ["f4"],
           "g3_reliability.pdf": ["g", "a31"], "g4a_prevalence.pdf": ["a17_prev", "a17"],
           "g4b_risk_coverage.pdf": ["a18"]}


def render(record):
    L = ["# W step 4: the final figure set", "",
         "`python scripts/final_figures.py` (project decision, 2026-11-11: G1 from the RQ2 table in three panels; G4a as Brier skill "
         "under the rule on a symmetric-log axis; A18's risk-coverage figure in place of G4b). PDF, ACM sigconf "
         "widths (G1, G4a and risk-coverage two columns wide), grayscale-safe. Every plotted value is in "
         "`figures.json` under the figure's name.", "", "Checks passed: " + "; ".join(record["checks"]) + ".", ""]
    for f, cap in record["captions"].items():
        L += [f"## `{f}`", "", cap, "", "Source: " + ", ".join(f"`{SRC[k]}`" for k in SOURCES[f]) + ".", ""]
    return "\n".join(L)


def barred_words(text):
    return [w for w in BARRED if w in text]


def main(out=OUT, preview=None):
    global PREVIEW
    PREVIEW = preview
    if preview is not None:
        Path(preview).mkdir(parents=True, exist_ok=True)
    P2._setup()
    out.mkdir(parents=True, exist_ok=True)
    rq2, f4, g, a31, prev, a17, a18 = (J(k) for k in ("rq2", "f4", "g", "a31", "a17_prev", "a17", "a18"))
    bins = g3_bins(g["reliability"], a31)
    data = {"g1_margins.pdf": g1(rq2, out / "g1_margins.pdf"),
            "g2_category_auprc_raw.pdf": P2.fig_category_auprc(f4, "raw", out / "g2_category_auprc_raw.pdf"),
            "g2_category_auprc_bcts.pdf": P2.fig_category_auprc(f4, "bcts", out / "g2_category_auprc_bcts.pdf"),
            "g3_reliability.pdf": g3(g["reliability"], bins, out / "g3_reliability.pdf"),
            "g4a_prevalence.pdf": g4a(prev, a17, out / "g4a_prevalence.pdf"),
            "g4b_risk_coverage.pdf": g4b(a18, out / "g4b_risk_coverage.pdf")}
    checks = [f"G3's {len(bins)} ECE values equal A31's to 1e-9",
              f"G4a's robust shares equal A17's for all {data['g4a_prevalence.pdf']['rows_checked']} model-method rows"]
    record = {"sources": {f: [SRC[k] for k in ks] for f, ks in SOURCES.items()}, "captions": captions(rq2, prev, a18),
              "checks": checks, "data": data}
    md = render(record)
    blob = md + json.dumps(record, default=float, ensure_ascii=False)
    found = barred_words(blob)
    if found:
        raise SystemExit(f"barred words in the shared output: {found}")
    (out / "figures.json").write_text(json.dumps(record, indent=1, default=float, ensure_ascii=False) + "\n",
                                      encoding="utf-8")
    (out / "figures.md").write_text(md, encoding="utf-8")
    return record


if __name__ == "__main__":
    args = sys.argv[1:]
    main(preview=args[args.index("--preview") + 1] if "--preview" in args else None)
