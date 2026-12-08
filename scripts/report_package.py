"""The preliminary analysis package of tables and figures, read from the saved outputs.
Tables (Markdown and LaTeX, booktabs):
  drops_table          tests removed before training, by reason and label.
  category_tables      per-category results, fold-averaged AUPRC among flaky tests, raw and BCTS (fix_absent); the
                       earlier default BCTS fit is superseded and left out. ReproFlake ranks on ID/OD/TD macro-F1;
                       four-way is a flagged column (project decision, 2026-11-01).
  usefulness_tables    usefulness in absolute terms: detection budgets and fold-averaged AUPRC (computed here for every
                       model on the frozen folds, the same 1,000 project resamples as `names_in_input.py`), and
                       categorization top-1 / top-2.
  context_table        the context experiment for Kev-4B and Jev, with Jev's repeat run.
  transfer_table       the category transfer, raw primary and BCTS flagged.
Figures (PDF, 3.33 in wide for ACM sigconf, grayscale-safe: every series differs by marker or line style):
  fig_margins          margins over the floor from `reproflake_idodtd.py` (the write-up statistics' margins with
                       ReproFlake on ID/OD/TD macro-F1).
  fig_category_auprc   fold-averaged AUPRC among flaky tests against the fold-mean base rate, raw and BCTS.
  fig_reliability      reliability from `results/figures/figures.json` (Kev-4B seed 42).
Worked examples: from the drawn worked examples, per task the first "right" example (else "contrast") and the first
"wrong" one of at most MAX_LINES lines, then a shared-text check over the whole package.
    python scripts/report_package.py           # -> results/report_package/
"""
import copy
import csv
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

from src.eval.bootstrap import project_resamples

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "report_package"
RES = ROOT / "results"
SRC = {"drops": RES / "dedup_drops/drops.json", "per_category": RES / "per_category/per_category.json",
       "examples": RES / "examples/examples.json", "usefulness": RES / "usefulness/usefulness.json",
       "statistics": RES / "statistics/statistics.json", "transfer": RES / "category_transfer/transfer.json",
       "figures": RES / "figures/figures.json", "context_reproflake": RES / "context/score_reproflake.json",
       "context_idoft": RES / "context/score_idoft.json", "jev_repeat": RES / "jev_repeat/repeat.json",
       "names_in_input": RES / "names_in_input/names.json",
       "reproflake_idodtd": RES / "reproflake_idodtd/reproflake_idodtd.json",
       "transfer_overlap": RES / "transfer_overlap/transfer_overlap.json"}
MAX_LINES = 15
COLUMN_IN = 3.33                     # ACM sigconf column width
METHODS = ("raw", "bcts")
# Words the shared wording avoids ("artifact" or "systematic difference" instead).
AVOIDED = ("error", "flaw")


def J(key):
    return json.loads(SRC[key].read_text(encoding="utf-8"))


def _module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- formatting

def ci(v, nd=3, scale=1.0, sd=True):
    """'0.640 [0.550, 0.716]', with '(SD x)' when the cell is a mean over seeds."""
    if v is None or v.get("point") is None:
        return "—"
    s = f"{scale * v['point']:.{nd}f} [{scale * v['lo']:.{nd}f}, {scale * v['hi']:.{nd}f}]"
    if sd and v.get("sd") is not None:
        s += f" (SD {scale * v['sd']:.{nd}f})"
    return s


def diff(v, nd=3):
    if v is None or v.get("point") is None:
        return "—"
    star = "*" if v.get("excludes_zero", v["lo"] > 0 or v["hi"] < 0) else ""
    return f"{v['point']:+.{nd}f} [{v['lo']:+.{nd}f}, {v['hi']:+.{nd}f}]{star}"


def ms(v, nd=3):
    return f"{v['mean']:.{nd}f} ± {v['sd']:.{nd}f}" if v.get("sd") is not None else f"{v['mean']:.{nd}f}"


def mname(method):
    return {"raw": "raw", "bcts": "BCTS", "platt": "Platt"}[method]


class Table:
    def __init__(self, key, title, header, note=""):
        self.key, self.title, self.header, self.note, self.blocks = key, title, header, note, []

    def block(self, caption, rows):
        self.blocks.append((caption, rows))
        return self

    def md(self):
        out = [f"## {self.title}", ""] + ([self.note, ""] if self.note else [])
        for caption, rows in self.blocks:
            if caption:
                out += [f"**{caption}**", ""]
            out += ["| " + " | ".join(self.header) + " |", "|" + "---|" * len(self.header)]
            out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows] + [""]
        return "\n".join(out)

    def tex(self):
        esc = lambda s: (str(s).replace("\\", r"\textbackslash{}").replace("&", r"\&").replace("%", r"\%")
                         .replace("_", r"\_").replace("#", r"\#").replace("±", r"$\pm$").replace("→", r"$\to$")
                         .replace("—", "---").replace("−", "-").replace("†", r"$^\dagger$").replace("*", r"$^*$"))
        caption = esc(self.title) + (f". {esc(self.note)}" if self.note else "")
        out = [f"% {self.title}. Generated by scripts/report_package.py; do not edit by hand.",
               r"\begin{table*}", r"\footnotesize", rf"\caption[{esc(self.title)}]{{{caption}}}",
               rf"\label{{tab:{self.key}}}",
               r"\begin{tabular}{l" + "l" * (len(self.header) - 1) + "}", r"\toprule",
               " & ".join(esc(h) for h in self.header) + r" \\", r"\midrule"]
        for i, (caption, rows) in enumerate(self.blocks):
            if caption:
                if i:
                    out.append(r"\midrule")
                out.append(rf"\multicolumn{{{len(self.header)}}}{{l}}{{\textit{{{esc(caption)}}}}} \\")
            out += [" & ".join(esc(c) for c in r) + r" \\" for r in rows]
        out += [r"\bottomrule", r"\end{tabular}", r"\end{table*}", ""]
        return "\n".join(out)


# ---------------------------------------------------------------- drops

def drops_table(drops):
    t = Table("drops", "Tests removed before training, by reason and label",
              ["Dataset", "Reason", "Flaky", "Non-flaky", "Total"],
              "Each removed test counts once, under the first reason that removes it (F2). Whole dataset, before "
              f"folds are drawn: FlakeBench lists {drops['flakebench']['records']:,} tests and IDoFT's binary subset "
              f"{drops['idoft']['records']:,} tests. Counts only: no model scores, no calibration, no interval.")
    rows = []
    for ds, name in (("flakebench", "FlakeBench"), ("idoft", "IDoFT (binary subset)")):
        d = drops[ds]
        for reason, r in d["table"].items():
            label = f"total ({d['records']:,} → {d['kept']:,})" if reason == "total" else reason
            rows.append([name, label, r["flaky"], r["non_flaky"], r["flaky"] + r["non_flaky"]])
    return t.block("", rows)


# ---------------------------------------------------------------- per category

def category_tables(per_cat):
    fb, rf = per_cat["datasets"]["FlakeBench"], per_cat["datasets"]["ReproFlake"]
    cats = list(fb["facts"])
    t_fb = Table("categories-flakebench", "FlakeBench per-category AUPRC among flaky tests (fold-averaged) and "
                 "flaky-only macro-F1", ["Model", "Method"] + cats + ["Flaky-only macro-F1"],
                 f"One prediction per test, on the {fb['n_flaky']:,} flaky tests ("
                 + ", ".join(f"{c} {fb['facts'][c]['n']}" for c in cats) + "). AUPRC ranks each test fold's flaky "
                 "tests by P(category) against the other four categories and is averaged over the four test folds "
                 "(those where the category has positives and negatives); "
                 "macro-F1 pools the four test folds. Raw and BCTS rows. Each cell: point [95% project-clustered "
                 "interval, 1,000 project resamples]; fine-tuned models are the mean over seeds 42-44. "
                 "Intervals describe dependence on the projects drawn; they are not tests. BCTS keeps a category "
                 "absent from a fold's validation tests at bias 0. Chance AUPRC is the category's fold-mean share of "
                 "the flaky tests (last row).")
    rows = []
    for name, m in fb["models"].items():
        for method in METHODS:
            r = m[method]
            rows.append([name, mname(method)]
                        + [ci(r[f"{c}|auprc_flaky_only_fold_mean"], sd=False) for c in cats]
                        + [ci(r["macro_f1"], sd=False)])
    rows.append(["chance / floor", "—"] + [f"{fb['facts'][c]['base_rate_flaky_fold_mean']:.3f}" for c in cats]
                + [f"{fb['floors']['drawn_macro_f1']['mean']:.3f} (drawn at training shares)"])
    t_fb.block("", rows)

    rcats = list(rf["facts"])
    t_rf = Table("categories-reproflake", "ReproFlake per-category AUPRC (fold-averaged) and macro-F1",
                 ["Model", "Method"] + rcats + ["ID/OD/TD macro-F1", "Four-way macro-F1 (flagged)"],
                 f"One prediction per test, on the {sum(rf['facts'][c]['n'] for c in rcats):,} flaky tests ("
                 + ", ".join(f"{c} {rf['facts'][c]['n']}" for c in rcats) + "); ID/OD/TD macro-F1 is on the "
                 f"{sum(rf['facts'][c]['n'] for c in rcats if c != 'NIO'):,} tests of those three. AUPRC ranks each "
                 "test fold's tests by P(category) against the other categories and is averaged over the four test "
                 "folds (those where the category has positives and negatives); macro-F1 pools the four test folds. "
                 "Raw and BCTS rows. Each cell: point [95% "
                 "project-clustered interval, 1,000 project resamples]; fine-tuned models are the mean over seeds "
                 "42-44. ReproFlake ranks models on ID/OD/TD macro-F1 (project decision, 2026-11-01): NIO is 95% one project and "
                 "tested almost only in fold 1. Four-way is kept as a flagged column. †: resamples dropped because "
                 "no NIO test was drawn.")
    rows = []
    for name, m in rf["models"].items():
        for method in (x for x in METHODS if x in m):             # Length-only is raw only
            r = m[method]
            cells = []
            for c in rcats:
                v = r[f"{c}|auprc_fold_mean"]
                cells.append(ci(v, sd=False) + (f" †{v['dropped']}" if v.get("dropped") else ""))
            rows.append([name, mname(method)] + cells
                        + [ci(r["macro_f1_secondary"], sd=False), ci(r["macro_f1"], sd=False)])
    rows.append(["chance / floor", "—"] + [f"{rf['facts'][c]['base_rate_flaky_fold_mean']:.3f}" for c in rcats]
                + [f"{rf['floors_secondary']['drawn_macro_f1']['mean']:.3f}",
                   f"{rf['floors']['drawn_macro_f1']['mean']:.3f}"])
    t_rf.block("", rows)
    return t_fb, t_rf


# ---------------------------------------------------------------- usefulness and fold-averaged AUPRC

def fold_auprc(dataset, exclude=()):
    """{model: {point, lo, hi, sd, per_seed}}: fold-averaged raw AUPRC for every F6 detection row, the mean over
    seeds, on the project resamples A22 used (`project_resamples` with its fixed seed). `exclude`: names left out."""
    usefulness, names_in_input = _module("usefulness"), _module("names_in_input")
    zeroshot = _module("hosted_zeroshot_score")
    ids, y, groups, fold = usefulness.detection_panel(dataset)
    folds = sorted(np.unique(fold).tolist())
    cols = {}
    for _, name, src in usefulness.DETECTION[dataset]:
        if name in exclude:
            continue
        if src[0] == "run":
            maps = {str(s): usefulness.run_scores(src[1], src[2], s) for s in src[3]}
        elif src[0] == "hosted":
            maps = {"zero-shot": usefulness.hosted_scores(src[1], src[2], zeroshot)}
        else:
            maps = {"fit": usefulness.csv_scores(src[1])}
        cols[name] = {s: usefulness.per_category.Ranking(np.array([m[t] for t in ids], float))
                      for s, m in maps.items()}
    stat = lambda w: {(n, s): names_in_input.fold_mean_ap(r, y, w, fold, folds)
                      for n, c in cols.items() for s, r in c.items()}
    point = stat(np.ones(len(ids)))
    draws = [stat(np.bincount(idx, minlength=len(ids)).astype(float)) for idx in project_resamples(groups)]
    out = {}
    for n, c in cols.items():
        seeds = list(c)
        mean = lambda d: np.nan if any(d[n, s] is None for s in seeds) else float(np.mean([d[n, s] for s in seeds]))
        v = np.array([mean(d) for d in draws], float)
        kept = v[~np.isnan(v)]
        lo, hi = np.quantile(kept, [0.025, 0.975])
        per = {s: point[n, s] for s in seeds}
        out[n] = {"point": mean(point), "lo": float(lo), "hi": float(hi), "dropped": int(len(v) - len(kept)),
                  "sd": float(np.std(list(per.values()), ddof=1)) if len(seeds) > 1 else None, "per_seed": per}
    return out


def usefulness_tables(usefulness, fold_ap):
    t = Table("usefulness-detection", "Detection: fold-averaged AUPRC and review budgets",
              ["Model", "AUPRC (fold-avg)", "Top 1%: flaky per 100", "Top 5%: flaky per 100", "Top 5%: recall",
               "Top 10%: flaky per 100"],
              "Raw scores, one per test. Budgets rank the four test folds together, each scored by the model trained "
              "without it (F6), and give flaky tests found per 100 tests reviewed and recall (the share of all flaky "
              "tests found); AUPRC is averaged over the four test folds (ranking claims use it). Fine-tuned models "
              "are the mean over seeds 42-44, with the SD over seeds beside AUPRC; CodeBERT CE on IDoFT has seed 42 "
              "only. Each cell: point [95% project-clustered interval, 1,000 project resamples]. Intervals are not "
              "tests; comparisons need the paired intervals (k/3).")
    for ds, name in (("flakebench", "FlakeBench"), ("idoft", "IDoFT (binary subset)")):
        d, rows = usefulness["detection"][ds], []
        for m, r in d["models"].items():
            rows.append([m, ci(fold_ap[ds][m]), ci(r["top1|per_100_reviewed"], 1, sd=False),
                         ci(r["top5|per_100_reviewed"], 1, sd=False), ci(r["top5|recall"], sd=False),
                         ci(r["top10|per_100_reviewed"], 1, sd=False)])
        b = d["base_rate"]
        rows.append(["random review", f"{b:.3f}", f"{100 * b:.1f}", f"{100 * b:.1f}", "0.050", f"{100 * b:.1f}"])
        t.block(f"{name}: {d['n']:,} tests, {d['n_flaky']:,} flaky (base rate {b:.3f})", rows)

    idoft = usefulness["detection"]["idoft"]
    t_nf = Table("usefulness-idoft-nonflaky", "IDoFT: non-flaky tests among the least suspicious",
                 ["Model", "Bottom 5%: non-flaky per 100", "Bottom 5%: recall of non-flaky"],
                 f"IDoFT's binary subset: {idoft['n']:,} tests, {idoft['n'] - idoft['n_flaky']:,} non-flaky tests. "
                 f"IDoFT is {100 * idoft['base_rate']:.0f}% flaky, so the useful minority is the non-flaky tests "
                 "(mostly fixed versions of flaky tests); a random 5% holds "
                 f"{100 * (1 - idoft['base_rate']):.1f} per 100. Raw scores, one per test; the four test folds "
                 "ranked together (F6), lowest P(flaky) first: non-flaky tests found per 100 tests reviewed, and "
                 "the share of all non-flaky tests found. Fine-tuned models are the mean over seeds 42-44 (CodeBERT "
                 "CE: seed 42). Each cell: point [95% project-clustered interval, 1,000 project resamples].")
    t_nf.block("", [[m, ci(r["bottom5|nonflaky_per_100_reviewed"], 1, sd=False), ci(r["bottom5|nonflaky_recall"], sd=False)]
                    for m, r in idoft["models"].items()])

    t_cat = Table("usefulness-categorization", "Categorization of flaky tests: top-1 and top-2 accuracy",
                  ["Model", "Method", "Top-1", "Top-2"],
                  "Over the flaky categories only, on tests known to be flaky (F6): the share of flaky tests whose "
                  "labelled category is the model's first (top-1) or among its first two (top-2), one prediction "
                  "per test, the four test folds pooled. Raw and BCTS rows; fine-tuned models are the mean over "
                  "seeds 42-44. Each cell: point [95% project-clustered interval, 1,000 project resamples].")
    for ds in ("FlakeBench", "ReproFlake"):
        c, rows = usefulness["categorization"][ds], []
        for m, r in c["models"].items():
            for method in METHODS:
                if method in r:
                    rows.append([m, mname(method), ci(r[method]["top1"], sd=False),
                                 ci(r[method]["top2"], sd=False)])
        fl = c["floors"]
        rows.append(["most common training category (two most common)", "—", f"{fl['majority_top1']:.3f}",
                     f"{fl['majority_top2']:.3f}"])
        t_cat.block(f"{ds}: {c['n_flaky']:,} flaky tests", rows)
    return t, t_nf, t_cat


# ---------------------------------------------------------------- context

CONTEXT_METRICS = {"reproflake": [("macro_f1_three_way", "ID/OD/TD macro-F1"),
                                  ("macro_f1", "Four-way macro-F1 (flagged)"), ("brier_skill", "Brier skill")],
                   "idoft": [("auprc", "AUPRC"), ("brier_skill", "Brier skill")]}
CONTEXT_METHOD = {"reproflake": {"macro_f1_three_way": "bcts", "macro_f1": "bcts", "brier_skill": "bcts"},
                  "idoft": {"auprc": "raw", "brier_skill": "platt"}}


def context_table(context, jev):
    t = Table("context", "Adding context: with context minus test only",
              ["Dataset", "Model", "Metric", "Method", "Test only", "With context", "Difference [95% CI]", "k/3 or run 2"],
              "Context: the bodies of the methods a test calls (one level), its class's setup methods and field "
              f"initializers (F7). One prediction per test, the four test folds pooled (AUPRC here too, unlike the "
              f"detection table's fold average): ReproFlake "
              f"{context['reproflake']['n']:,} tests, IDoFT {context['idoft']['n']:,} tests ({context['idoft']['n_flaky']:,} "
              "flaky); the Method column gives raw, Platt or BCTS. Difference: point [95% paired project-clustered "
              "interval], paired on the same tests and 1,000 project resamples; * marks an interval that "
              "excludes zero. Kev-4B: mean of three seeds, k/3 the seeds whose own interval is above / below zero; "
              "a difference counts only at 3/3. Jev: one answer per test; the last column is its repeat run's "
              "difference, which measures run-to-run variation the intervals leave out.")
    for ds, name in (("reproflake", "ReproFlake"), ("idoft", "IDoFT")):
        s, rows = context[ds], []
        for key, label in CONTEXT_METRICS[ds]:
            method = CONTEXT_METHOD[ds][key]
            k = s["kev"]["methods"][method]
            sm = k["summary"]
            kk = k["k"][key]
            rows.append([name, "Kev-4B", label, mname(method), ms(sm["test_only"][key]), ms(sm["context"][key]),
                         diff(k["seed_mean"][key]), f"{kk['above']} / {kk['below']} of {kk['of']}"])
        for key, label in CONTEXT_METRICS[ds]:
            method = CONTEXT_METHOD[ds][key]
            p = s["jev"]["methods"][method]["points"]
            jm = jev["datasets"][ds]["methods"].get(method, {}).get("differences", {})
            run2 = jm.get("context run 2", {}).get(key)
            rows.append([name, "Jev", label, mname(method), f"{p['test_only'][key]:.3f}", f"{p['no_sentence'][key]:.3f}",
                         diff(s["jev"]["methods"][method]["differences"]["context"][key]),
                         f"run 2: {diff(run2)}" if run2 else "—"])
        t.block("", rows)
    return t


# ---------------------------------------------------------------- category transfer

def transfer_table(tr, overlap=None):
    """The category transfer's main result, then (project decision, 2026-11-02) the rows without the repositories the
    two datasets share (`transfer_overlap.py`)."""
    t = Table("transfer", "Category transfer between FlakeBench and ReproFlake (mapped classes ID, OD, TD)",
              ["Direction", "Model", "Method", "Transfer macro-F1", "In-dataset macro-F1", "Transfer − floor (k/3)",
               "Transfer − in-dataset (k/3 above / below)"],
              "Macro-F1 over the mapped classes, one prediction per target test, the four folds pooled (each target "
              "test scored by the source model of its fold). Mean ± SD over seeds 42-44; the cells carry no interval. "
              "Raw is the primary column (project decision, 2026-10-29); BCTS is flagged: it is "
              "fitted on the source's validation folds, which hold 24-37 mapped tests on FlakeBench, with no OD "
              "test in two folds. k/3: seeds whose paired project-clustered interval excludes zero. \"Without shared "
              "repositories\" scores only target tests from repositories the other dataset does not hold (30 "
              "repositories shared, forks included; A12); the models are the same, trained with those tests.")
    names = {"flakebench_to_reproflake": "FlakeBench → ReproFlake", "reproflake_to_flakebench": "ReproFlake → FlakeBench"}
    arms = [("", tr["main"])] + ([(" (without shared repositories)", overlap["arms"]["shared_repositories"])]
                                 if overlap else [])
    for direction in names:
        for suffix, res in arms:
            d = res[direction]
            name = names[direction] + suffix
            floor = d["floors"][d["floors"]["better"]]
            rows = []
            for model, m in d["models"].items():
                if m.get("transfer_only"):
                    continue
                for method in METHODS:
                    s = m["summary"][method]
                    tf, ti = s["transfer_minus_floor"], s["transfer_minus_in_dataset"]
                    rows.append([name, model, "raw" if method == "raw" else "BCTS (flagged)", ms(s["transfer"]["macro_f1"]),
                                 ms(s["in_dataset"]["macro_f1"]), f"{tf['point_mean']:+.3f} ({tf['k_above']}/{tf['seeds']})",
                                 f"{ti['point_mean']:+.3f} ({ti['k_above']} / {ti['k_below']})"])
            t.block(f"{name}: {d['n']:,} target tests; floor (macro-F1, {d['floors']['better'].replace('_', ' ')}) "
                    f"{floor:.3f}", rows)
    return t


# ---------------------------------------------------------------- figures

def _setup():
    plt.rcParams.update({"font.size": 7, "axes.titlesize": 7, "axes.labelsize": 7, "xtick.labelsize": 6,
                         "ytick.labelsize": 6, "legend.fontsize": 6, "pdf.fonttype": 42, "ps.fonttype": 42,
                         "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                         "grid.color": "#dddddd", "grid.linewidth": 0.4, "axes.axisbelow": True})


PREVIEW = None                        # a directory: also write grayscale PNG copies there, to look at the figures


def _save(fig, path):
    fig.savefig(path, metadata={"CreationDate": None})        # byte-stable reruns
    if PREVIEW is not None:
        png = Path(PREVIEW) / path.with_suffix(".png").name
        fig.savefig(png, dpi=250)
        from PIL import Image
        Image.open(png).convert("L").save(png)


MARKERS = {"CodeBERT CE": "o", "FlakyLens focal": "*", "RLCD Laya-512": "s", "CE-only Laya-512": "D", "Kev-4B": "^",
           "Clef": "v", "Clef-flash": "P", "Jev": "X", "Length-only": "|"}
GREYS = {"CodeBERT CE": "#999999", "FlakyLens focal": "#999999", "RLCD Laya-512": "#777777",
         "CE-only Laya-512": "#777777", "Kev-4B": "#000000", "Clef": "#555555", "Clef-flash": "#555555",
         "Jev": "#000000", "Length-only": "#999999"}


def fig_margins(margins, path):
    """Margins over the floor, one panel per method; FlakeBench flaky-only filled, ReproFlake ID/OD/TD open (the
    margins of `reproflake_idodtd.py`: the write-up statistics' margins with ReproFlake on ID/OD/TD macro-F1 against
    its drawn floor)."""
    fig, axes = plt.subplots(2, 1, figsize=(COLUMN_IN, 3.6), sharex=True)
    data = {}
    for ax, method in zip(axes, METHODS):
        rows = list(margins[method].items())
        data[method] = {}
        for i, (name, r) in enumerate(rows):
            y = len(rows) - 1 - i
            for key, off, filled in (("flakebench", 0.17, True), ("idodtd", -0.17, False)):
                if not r.get(key):
                    continue
                m = r[key]["margin"]
                data[method].setdefault(name, {})[key] = m
                ax.errorbar(m["point"], y + off, xerr=[[m["point"] - m["lo"]], [m["hi"] - m["point"]]], fmt="o",
                            ms=3.5, color="black", mfc="black" if filled else "white", mew=0.8, elinewidth=0.8)
        ax.axvline(0, color="#555555", linewidth=0.6)
        ax.set_yticks(range(len(rows)), [n for n, _ in rows][::-1])
        ax.set_title("Raw" if method == "raw" else "BCTS", loc="left")
    axes[-1].set_xlabel("Macro-F1 minus floor (95% interval)")
    h = [axes[0].plot([], [], "o", color="black", ms=3.5)[0],
         axes[0].plot([], [], "o", color="black", mfc="white", ms=3.5)[0]]
    fig.legend(h, ["FlakeBench, flaky-only", "ReproFlake, ID/OD/TD"], frameon=False, loc="upper center", ncol=2)
    fig.tight_layout(pad=0.3, rect=(0, 0, 1, 0.95))
    _save(fig, path)
    plt.close(fig)
    return data


def fig_category_auprc(per_cat, method, path):
    """Fold-averaged AUPRC among flaky tests per category, against the fold-mean base rate (dashed)."""
    fig, axes = plt.subplots(2, 1, figsize=(COLUMN_IN, 4.2))
    data = {}
    for ax, ds in zip(axes, ("FlakeBench", "ReproFlake")):
        d = per_cat["datasets"][ds]
        key = "auprc_flaky_only_fold_mean" if ds == "FlakeBench" else "auprc_fold_mean"
        cats = sorted(d["facts"], key=lambda c: d["facts"][c]["base_rate_flaky_fold_mean"])
        models = [n for n in d["models"] if n in MARKERS and n != "Length-only"]
        step = 0.8 / len(models)
        for j, n in enumerate(models):
            for i, c in enumerate(cats):
                v = d["models"][n][method][f"{c}|{key}"]
                data.setdefault(ds, []).append({"model": n, "category": c, **{k: v[k] for k in ("point", "lo", "hi")}})
                x = i - 0.4 + step * (j + 0.5)
                ax.errorbar(x, v["point"], yerr=[[v["point"] - v["lo"]], [v["hi"] - v["point"]]], fmt=MARKERS[n],
                            ms=3, color=GREYS[n], mfc=GREYS[n], elinewidth=0.6, label=n if i == 0 else None)
        for i, c in enumerate(cats):
            ax.hlines(d["facts"][c]["base_rate_flaky_fold_mean"], i - 0.42, i + 0.42, color="black",
                      linestyle="--", linewidth=0.8)
        ax.set_xticks(range(len(cats)), [c.replace(" ", "\n", 1) for c in cats])
        ax.set_xlim(-0.5, len(cats) - 0.5)
        ax.set_ylim(0, 1)
        ax.grid(False, axis="x")
        ax.set_title(f"{ds}, {'raw' if method == 'raw' else 'BCTS'}", loc="left")
        ax.set_ylabel("AUPRC, fold-averaged")
    h, l = [], []
    for ax in axes:
        for hh, ll in zip(*ax.get_legend_handles_labels()):
            if ll not in l:
                h.append(hh)
                l.append(ll)
    fig.legend(h, l, frameon=False, loc="lower center", ncol=3, handletextpad=0.2, columnspacing=0.8)
    fig.tight_layout(pad=0.3, rect=(0, 0.11, 1, 1))
    _save(fig, path)
    plt.close(fig)
    return data


def fig_reliability(reliability, path, seed="42"):
    fig, axes = plt.subplots(2, 2, figsize=(COLUMN_IN, 3.6))
    for col, (panel, models) in enumerate(reliability.items()):
        for row, name in enumerate(("Kev-4B", "Jev")):
            ax = axes[row, col]
            s = seed if seed in models[name] else next(iter(models[name]))
            t = models[name][s]
            ax.plot([0, 1], [0, 1], color="#999999", linewidth=0.6, linestyle=":")
            for method, style in (("raw", dict(color="#666666", linestyle="--", marker="o", mfc="white")),
                                  ("calibrated", dict(color="black", linestyle="-", marker="s"))):
                b = t[method]["bins"]
                lab = f"{'raw' if method == 'raw' else mname(t['calibration'].lower())} (ECE {t[method]['ece']:.3f})"
                ax.plot([r["mean_score"] for r in b], [r["observed"] for r in b], ms=2.5, linewidth=0.9, label=lab,
                        **style)
            ax.set_xlim(0, 1)
            ax.set_ylim(0, 1)
            ax.set_aspect("equal")
            task = "FlakeBench P(flaky)" if panel.startswith("FlakeBench") else "ReproFlake top label"
            ax.set_title(f"{name}{' (seed ' + s + ')' if s != 'zero-shot' else ''}\n{task}", loc="left", fontsize=6)
            ax.legend(frameon=False, loc="upper left", fontsize=5, handlelength=1.5)
            if row == 1:
                ax.set_xlabel("Mean predicted probability")
            if col == 0:
                ax.set_ylabel("Observed rate")
    fig.tight_layout(pad=0.3)
    _save(fig, path)
    plt.close(fig)


# ---------------------------------------------------------------- worked examples

SECTION_MODELS = {"FlakeBench detection": ("Kev-4B", "Jev", "CodeBERT CE"),
                  "IDoFT detection": ("Kev-4B", "Jev", "CodeBERT CE"),
                  "FlakeBench categorization": ("Kev-4B", "Jev", "CodeBERT CE"),
                  "ReproFlake categorization": ("Kev-4B", "Jev", "CodeBERT CE")}
GROUP_NAMES = {"right": "every strong model right", "wrong": "every model wrong",
               "contrast": "Kev-4B or a hosted model right, CodeBERT CE wrong"}


def pick_examples(examples, max_lines=MAX_LINES):
    """Per task: the first "right" example of at most `max_lines` lines (else the first such "contrast" one), and
    the first such "wrong" one, in the worked examples' drawn order."""
    picked = []
    for section in SECTION_MODELS:
        ex = examples[section]["examples"]
        short = {g: [x for x in ex[g] if int(x["lines"]) <= max_lines] for g in ex}
        first = short["right"][:1] and ("right", short["right"][0]) or (short["contrast"][:1] and ("contrast", short["contrast"][0]))
        for g, x in [first] + ([("wrong", short["wrong"][0])] if short["wrong"] else []):
            if g:
                picked.append({"section": section, "group": g, **x})
    return picked


def _score(section, v):
    """Detection: P(flaky), and whether the 5% budget flags it (FlakeBench as flaky, IDoFT as non-flaky)."""
    if "p_flaky" in v:
        side = "non-flaky" if section.startswith("IDoFT") else "flaky"
        return f"{v['p_flaky']:.2f}" + (f" (flagged {side})" if v.get("flagged") else "")
    return f"{v['top']} {v['p']:.2f}"


def render_examples(picked):
    out = ["# Worked examples (the second preliminary analysis)", "",
           "From the rule-drawn worked examples (`results/examples/`): per task, the first example every strong "
           f"model gets right (else the first where Kev-4B or a hosted model is right and CodeBERT CE wrong) and the first every "
           f"model gets wrong, of at most {MAX_LINES} lines. Code is the model input: canonical layout, comments "
           "removed, the test's own name replaced by `testMethod`; a long line is one source line and may be wrapped "
           "for print. Scores are before calibration. Detection: P(flaky); \"flagged\" means inside the model's 5% "
           "review budget, which on FlakeBench takes its highest P(flaky) as flaky and on IDoFT (85% flaky) its "
           "lowest as non-flaky. Categorization: the model's top category and that category's probability out of "
           "all classes (FlakeBench's include non-flaky, so a low value means the model leans to non-flaky). "
           "\"Strong\" models are Kev-4B, Clef, Clef-flash and Jev. The cue is a match of the worked examples' fixed "
           "pattern list, not a diagnosis.", ""]
    for i, x in enumerate(picked, 1):
        models = SECTION_MODELS[x["section"]]
        scores = "; ".join(f"{m} {_score(x['section'], x['scores'][m])}" for m in models if m in x["scores"])
        out += [f"## Example {i}. {x['section']}, {GROUP_NAMES[x['group']]}", "",
                f"**{x['test_id']}** ({x['project']}), label **{x['label']}**. {scores}.", "",
                f"Visible cue: {x['cue_line'] or 'none from the pattern list'}.", "", "```java", x["excerpt"], "```", ""]
    return "\n".join(out)


def check_examples(picked, examples, names):
    """Problems as strings; empty when the examples pass."""
    problems = []
    kept = ({c["test_id"] for c in names["cases"] if c.get("kind") == "declaration kept"}
            if isinstance(names.get("cases"), list) else set())
    fb = [x for x in picked if x["test_id"].startswith("fb-")]
    codes = {}
    for x in fb:
        if x["excerpt"] in codes and codes[x["excerpt"]] != x["test_id"]:
            problems.append(f"{x['test_id']} shows the same code as {codes[x['excerpt']]} (a FlakeBench pair side by side)")
        codes[x["excerpt"]] = x["test_id"]
    for x in picked:
        if int(x["lines"]) > MAX_LINES:
            problems.append(f"{x['test_id']}: {x['lines']} lines")
        if x["test_id"] in kept:
            problems.append(f"{x['test_id']}: its own name reached the model")
        if "testMethod" not in x["excerpt"]:
            problems.append(f"{x['test_id']}: the test's name is not replaced")
        if re.search(r"whitespace|indent|format|layout|comment", x["cue_line"] or "", re.I):
            problems.append(f"{x['test_id']}: the cue is about formatting")
    return problems


def scan_shared(paths):
    """{path: [words]} of avoided words in shared prose (code blocks left out of the scan)."""
    hits = {}
    for p in paths:
        text = re.sub(r"```.*?```", "", p.read_text(encoding="utf-8"), flags=re.S)
        found = [w for w in AVOIDED if re.search(rf"\b{w}", text, re.I)]
        if found:
            hits[str(p.relative_to(ROOT))] = found
    return hits


# ---------------------------------------------------------------- main

COMMAND = "python scripts/report_package.py"


def readme(tables, figures, examples, problems, hits, pending):
    out = ["# Preliminary analysis package", "",
           f"Every file here is written by `{COMMAND}` (CPU, under a minute, 300 MB) from the saved outputs listed below; "
           "nothing is retrained and no hosted model is queried. Tables come as Markdown (`tables.md`) and LaTeX "
           "(`tex/`, booktabs). Figures are PDF, 3.33 in wide (one ACM sigconf column), with every series told "
           "apart by marker or line style so they read in grayscale.", "",
           "| File | What | Source |", "|---|---|---|"]
    out += [f"| `tex/{t.key}.tex` | {t.title} | {src} |" for t, src in tables]
    out += [f"| `{f}` | {what} | {src} |" for f, what, src in figures]
    out += [f"| `examples.md` | {len(examples)} worked examples | `results/examples/examples.json` |", "",
            "## Conventions", "",
            "- Ranking uses fold-averaged AUPRC; budget columns rank the four test folds together.",
            "- BCTS is the fix-absent fit throughout; the earlier default fit is superseded and left out.",
            "- ReproFlake ranks on ID/OD/TD macro-F1, four-way flagged; the category transfer's primary column is raw, "
            "BCTS flagged.",
            "- The detection AUPRC column is computed here for every model; on the rows "
            "`results/names_in_input/names.json` also has, it matches those values exactly "
            "(`tests/test_report_package.py`).", "",
            ""]
    if pending:
        out += ["## Pending", ""] + [f"- {p}" for p in pending] + [""]
    out += ["## Shared-text check", "",
            "- Worked examples: " + ("pass (no FlakeBench pair side by side, no cue about formatting, every name "
                                   "replaced, none from the tests whose own name reached the model, all within "
                                   "the line limit)."
                                   if not problems else "**fail**: " + "; ".join(problems)),
            "- Shared prose (code blocks excluded): " + ("no avoided word." if not hits
                                                        else "**hits**: " + json.dumps(hits)), ""]
    return "\n".join(out)


FL_FB = "FlakyLens focal"


def _strip_in_dataset(o):
    """Drop every key naming the in-dataset arm (the category transfer's FlakyLens row gained one on FlakeBench at the FL release)."""
    if isinstance(o, dict):
        return {k: _strip_in_dataset(v) for k, v in o.items() if "in_dataset" not in k}
    return o


def report2_view(f4, f6, a2_margins, t, a12):
    """The inputs as a preliminary analysis saw them (project decision, 2026-11-24: the preliminary analysis's tables stay as submitted). The preliminary analysis had no
    FlakyLens run on FlakeBench (FL was held until 2026-11-24), so FL's FlakeBench rows, margin and the category transfer's in-dataset arm
    for it are removed; FlakyLens on IDoFT, ReproFlake and in the transfer stays, as a preliminary analysis had it."""
    f4, f6, m, t, a12 = (copy.deepcopy(x) for x in (f4, f6, a2_margins, t, a12))
    f4["datasets"]["FlakeBench"]["models"].pop(FL_FB, None)
    f6["detection"]["flakebench"]["models"].pop(FL_FB, None)
    f6["detection"]["flakebench"].get("best_of_family", {}).pop("FlakyLens", None)
    f6["categorization"]["FlakeBench"]["models"].pop(FL_FB, None)
    for per in m.values():
        if FL_FB in per:
            per[FL_FB]["flakebench"] = None
    for arm in t.values():
        mod = arm.get("reproflake_to_flakebench", {}).get("models", {}) if isinstance(arm, dict) else {}
        if FL_FB in mod:
            mod[FL_FB] = {**_strip_in_dataset(mod[FL_FB]), "transfer_only": True}
    for arm in a12["arms"].values():                 # A12 computes FlakyLens's ReproFlake-to-FlakeBench row only since the release
        arm.get("reproflake_to_flakebench", {}).get("models", {}).pop(FL_FB, None)
    return f4, f6, m, t, a12


def main(out=OUT):
    out.mkdir(parents=True, exist_ok=True)
    (out / "tex").mkdir(exist_ok=True)
    f4, f6, a2_margins, t, a12 = report2_view(J("f4"), J("f6"), J("a2")["margins"], J("t"), J("a12"))
    fold_ap = {ds: fold_auprc(ds, exclude=(FL_FB,) if ds == "flakebench" else ()) for ds in ("flakebench", "idoft")}
    t_fb, t_rf = category_tables(f4)
    t_det, t_nf, t_cat = usefulness_tables(f6, fold_ap)
    tables = [(drops_table(J("f2")), "`results/dedup_drops/drops.json` (F2)"),
              (t_fb, "`results/per_category/per_category.json` (F4)"), (t_rf, "`results/per_category/per_category.json` (F4)"),
              (t_det, "`results/usefulness/usefulness.json` (F6); AUPRC computed here"),
              (t_nf, "`results/usefulness/usefulness.json` (F6)"), (t_cat, "`results/usefulness/usefulness.json` (F6)"),
              (context_table({"reproflake": J("f7_reproflake"), "idoft": J("context_idoft")}, J("j")),
               "`results/context/score_*.json` (F7), `results/jev_repeat/repeat.json` (J)"),
              (transfer_table(t, a12), "`results/category_transfer/transfer.json` (T); `results/transfer_overlap/transfer_overlap.json` (A12)")]
    for t, _ in tables:
        (out / "tex" / f"{t.key}.tex").write_text(t.tex(), encoding="utf-8")
    (out / "tables.md").write_text("# Preliminary analysis tables\n\nGenerated by `" + COMMAND + "`.\n\n"
                                   + "\n".join(t.md() for t, _ in tables), encoding="utf-8")
    _setup()
    figs = {"g1": fig_margins(a2_margins, out / "margins.pdf"),
            "g2_raw": fig_category_auprc(f4, "raw", out / "category_auprc_raw.pdf"),
            "g2_bcts": fig_category_auprc(f4, "bcts", out / "category_auprc_bcts.pdf")}
    fig_reliability(J("g")["reliability"], out / "reliability.pdf")
    figures = [("margins.pdf", "G1: margin over the floor, FlakeBench flaky-only against ReproFlake ID/OD/TD, "
                "raw and BCTS", "`results/reproflake_idodtd/reproflake_idodtd.json` (A2: S1 with ReproFlake on ID/OD/TD)"),
               ("category_auprc_raw.pdf", "G2: per-category AUPRC against base rate, raw", "F4"),
               ("category_auprc_bcts.pdf", "G2: the same, BCTS", "F4"),
               ("reliability.pdf", "G3: reliability, Kev-4B (seed 42) and Jev, raw and calibrated",
                "`results/figures/figures.json` (G3)")]
    f5 = J("f5")
    picked = pick_examples(f5)
    (out / "examples.md").write_text(render_examples(picked), encoding="utf-8")
    problems = check_examples(picked, examples, J("names_in_input"))
    pending = []
    readme_path = out / "README.md"
    readme_path.write_text("placeholder", encoding="utf-8")
    hits = scan_shared([out / "tables.md", out / "examples.md"] + list((out / "tex").glob("*.tex")))
    readme_path.write_text(readme(tables, figures, picked, problems, hits, pending), encoding="utf-8")
    (out / "values.json").write_text(json.dumps({"fold_auprc": fold_ap, "figures": figs,
                                                 "examples": [x["test_id"] for x in picked],
                                                 "problems": problems, "hits": hits}, indent=1, default=float) + "\n",
                                     encoding="utf-8")
    return {"fold_auprc": fold_ap, "examples": picked, "problems": problems, "hits": hits}


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--preview":
        PREVIEW = sys.argv[2]
    r = main()
    print("examples:", [x["test_id"] for x in r["examples"]])
    print("problems:", r["problems"] or "none", "| hits:", r["hits"] or "none")
