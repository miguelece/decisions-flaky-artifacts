"""Figures for the write-up (approved 2026-10-30).
Margins  Margin over the floor per model, FlakeBench against ReproFlake, raw and BCTS, read from the write-up
    statistics (`results/statistics/statistics.json` "margins"): point and 95% project-cluster interval; nothing is
    recomputed.
Category AUPRC  Per-category AUPRC against base rate, raw and BCTS, read from the per-category results
    (`results/per_category/per_category.json`). Both
    datasets use AUPRC among flaky tests (FlakeBench's `auprc_flaky_only`, the category against the other four;
    ReproFlake's `auprc`, every test being flaky), so the two rows share a scale; chance is the base rate.
Reliability  Reliability diagrams for Kev-4B and Jev, raw beside calibrated: FlakeBench detection P(flaky)
    (Kev-4B Platt, Jev six-way P(flaky) BCTS, as `decisions.py` loads them) and ReproFlake four-way top-label
    confidence (BCTS with fix_absent, as `per_category.py` and `writeup_statistics.py` load them). 15 equal-width
    bins; a bin under MIN_BIN predictions is merged into its neighbour. Kev-4B: seed 42 drawn, seeds 42-44 tabulated in the JSON.
Prevalence, risk-coverage  The earlier curves: prevalence (`results/prevalence/prevalence.json`; flaky-class
    ECE over all tests, the robustness metric, per share and method; line = mean over seeds of the per-draw mean, band = the widest 2.5-97.5%
    draw interval over seeds) and risk-coverage (`results/decisions/decisions.json`; mean over seeds at each of the
    101 coverages, length-only dashed).
Colours follow the model, never its rank (fixed slot per model), with a marker per model as second encoding.
    python scripts/figures.py            # -> results/figures/*.png, figures.json, figures.md
"""
import importlib.util
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from src.eval.metrics import MIN_BIN, ece, reliability_table

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "figures"
S_JSON = ROOT / "results" / "statistics" / "statistics.json"
PER_CATEGORY_JSON = ROOT / "results" / "per_category" / "per_category.json"
PREV_JSON = ROOT / "results" / "prevalence" / "prevalence.json"
DEC_JSON = ROOT / "results" / "decisions" / "decisions.json"
SEEDS = (42, 43, 44)

# One slot per model, never cycled (dataviz default categorical palette, light mode).
STYLE = {"CodeBERT CE": ("#2a78d6", "o"), "RLCD Laya-512": ("#eb6834", "s"), "CE-only Laya-512": ("#1baf7a", "D"),
         "Kev-4B": ("#eda100", "^"), "Clef": ("#e87ba4", "v"), "Clef-flash": ("#008300", "P"),
         "Jev": ("#6250d6", "X"), "FlakyLens focal": ("#e34948", "*")}
INK, MUTED, GRID = "#1f1f1e", "#6b6a64", "#e4e3de"
DECISION_NAMES = {"codebert_ce": "CodeBERT CE", "codebert_focal_flakebench": "FlakyLens focal", "laya512_rlcd_advnone": "RLCD Laya-512", "laya512_ce": "CE-only Laya-512",
                  "kev4b": "Kev-4B", "clef": "Clef", "clef-flash": "Clef-flash", "jev": "Jev"}
PREV_METHODS = {"raw": "raw", "ts": "TS", "cal": "Platt / BCTS", "cal_em": "Platt / BCTS + EM",
                "known_prior": "known prior"}


def _module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _style(ax):
    ax.grid(True, color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelcolor=INK, labelsize=8)


# ---------------------------------------------------------------- margins

def margin_rows(margins, method):
    """[(model, FlakeBench margin or None, ReproFlake margin)] in the statistics' row order; margins are
    {point, lo, hi}."""
    rows = []
    for name, r in margins[method]["rows"].items():
        fb = r["flakebench"]["margin"] if r["flakebench"] else None
        rows.append((name, fb, r["reproflake"]["margin"]))
    return rows


def margins_figure(margins, path):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True)
    data = {}
    for ax, method in zip(axes, ("raw", "bcts")):
        rows = margin_rows(margins, method)
        data[method] = {n: {"flakebench": fb, "reproflake": rf} for n, fb, rf in rows}
        for i, (name, fb, rf) in enumerate(rows):
            y = len(rows) - 1 - i
            for m, off, fill in ((fb, 0.15, True), (rf, -0.15, False)):
                if m is None:
                    continue
                c, mk = STYLE[name]
                ax.errorbar(m["point"], y + off, xerr=[[m["point"] - m["lo"]], [m["hi"] - m["point"]]], fmt=mk,
                            ms=7, color=c, mfc=c if fill else "white", mew=1.6, elinewidth=1.4, capsize=0)
        ax.axvline(0, color=MUTED, linewidth=1)
        ax.set_yticks(range(len(rows)), [n for n, _, _ in rows][::-1])
        ax.set_title({"raw": "Raw", "bcts": "BCTS"}[method], color=INK, fontsize=10, loc="left")
        ax.set_xlabel("Macro-F1 minus floor (95% project-cluster interval)", color=INK, fontsize=8)
        _style(ax)
    axes[0].plot([], [], "o", color=MUTED, label="FlakeBench (filled)")
    axes[0].plot([], [], "o", color=MUTED, mfc="white", label="ReproFlake (open)")
    axes[0].legend(frameon=False, fontsize=8, loc="upper right")
    fig.suptitle("Margin over the floor: FlakeBench flaky-only macro-F1 against ReproFlake four-way",
                 color=INK, fontsize=10, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return data


# ---------------------------------------------------------------- category AUPRC

def category_points(dataset, method):
    """[(model, category, base rate, {point, lo, hi})] among flaky tests (see module docstring)."""
    key, base = ("auprc_flaky_only", "base_rate_flaky") if "test order dependency" in dataset["facts"] \
        else ("auprc", "base_rate_flaky")
    pts = []
    for name, m in dataset["models"].items():
        if name not in STYLE or method not in m:
            continue
        for cat, fact in dataset["facts"].items():
            v = m[method][f"{cat}|{key}"]
            pts.append((name, cat, fact[base], {k: v[k] for k in ("point", "lo", "hi")}))
    return pts


def category_auprc_figure(per_category, path, width=0.8):
    fig, axes = plt.subplots(2, 2, figsize=(12, 8), sharey=True)
    data = {}
    for row, ds in enumerate(("FlakeBench", "ReproFlake")):
        for col, method in enumerate(("raw", "bcts")):
            ax = axes[row, col]
            pts = category_points(per_category["datasets"][ds], method)
            data.setdefault(ds, {})[method] = [{"model": n, "category": c, "base_rate": b, **v} for n, c, b, v in pts]
            models = list(dict.fromkeys(n for n, *_ in pts))
            cats = sorted({c: b for _, c, b, _ in pts}.items(), key=lambda cb: cb[1])     # by base rate
            where = {c: i for i, (c, _) in enumerate(cats)}
            step = width / len(models)
            for n, c, b, v in pts:
                x = where[c] - width / 2 + step * (models.index(n) + 0.5)                # models dodged per group
                col_, mk = STYLE[n]
                ax.errorbar(x, v["point"], yerr=[[v["point"] - v["lo"]], [v["hi"] - v["point"]]], fmt=mk, ms=6,
                            color=col_, elinewidth=1.2, label=n)
            for i, (c, b) in enumerate(cats):
                ax.hlines(b, i - width / 2, i + width / 2, color=INK, linestyle="--", linewidth=1.2)
            ax.set_xticks(range(len(cats)), [f"{c.replace(' ', chr(10), 1)}\n(base {b:.2f})" for c, b in cats])
            ax.set_xlim(-0.5, len(cats) - 0.5)
            ax.set_ylim(0, 1.0)
            ax.set_title(f"{ds}, {'raw' if method == 'raw' else 'BCTS'}", color=INK, fontsize=10, loc="left")
            if col == 0:
                ax.set_ylabel("AUPRC among flaky tests (95% interval)", color=INK, fontsize=8)
            _style(ax)
            ax.grid(False, axis="x")
    handles, labels = [], []
    for ax in axes.flat:
        for h, l in zip(*ax.get_legend_handles_labels()):
            if l not in labels:
                handles.append(h)
                labels.append(l)
    fig.legend(handles, labels, frameon=False, fontsize=8, loc="lower center", ncol=len(labels))
    fig.suptitle("Per-category AUPRC against base rate (dashed = the category's base rate, chance AUPRC)",
                 color=INK, fontsize=10, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return data


# ---------------------------------------------------------------- reliability

def merge_small(rows, min_n=MIN_BIN):
    """`reliability_table` rows with every bin under `min_n` predictions pooled into the next bin (the last
    remainder into the previous one). Pooled mean score and observed rate are n-weighted; `bins` lists the
    original bins each row holds."""
    out, pend = [], None
    for r in rows:
        r = {"bins": [r["bin"]], "n": r["n"], "mean_score": r["mean_score"], "observed": r["observed"]}
        pend = r if pend is None else _pool(pend, r)
        if pend["n"] >= min_n:
            out.append(pend)
            pend = None
    if pend is not None:
        if out:
            out[-1] = _pool(out[-1], pend)
        else:
            out.append(pend)
    return out


def _pool(a, b):
    n = a["n"] + b["n"]
    return {"bins": a["bins"] + b["bins"], "n": n,
            "mean_score": (a["mean_score"] * a["n"] + b["mean_score"] * b["n"]) / n,
            "observed": (a["observed"] * a["n"] + b["observed"] * b["n"]) / n}


def reliability(score, target):
    score, target = np.asarray(score, float), np.asarray(target, float)
    return {"n": len(score), "ece": ece(score, target), "bins": merge_small(reliability_table(score, target))}


def top_label(P, y):
    P = np.asarray(P, float)
    return P.max(axis=1), (P.argmax(axis=1) == np.asarray(y)).astype(float)


def reliability_sources():
    """{panel: {model: {seed: {method: (score, target)}}}} for the two tasks."""
    from src.pipeline import LOADERS
    decisions = _module("decisions")
    by_id = {r["test_id"]: r for r in LOADERS["flakebench"]()}
    det = {}
    runs, missing = decisions.run_sources(by_id, {"kev4b": "platt"}, SEEDS)
    if missing:
        raise FileNotFoundError(f"Kev-4B detection runs missing: {missing}")
    hosted = decisions.hosted_sources(by_id, {"jev": decisions.HOSTED["jev"]})
    for key, name in (("kev4b", "Kev-4B"), ("jev", "Jev")):
        src = runs if key in runs else hosted
        for seed, (ids, probs, primary) in src[key].items():
            y = np.array([by_id[t]["label_binary"] for t in ids])
            det.setdefault(name, {})[str(seed)] = {"raw": (probs["raw"], y), "calibrated": (probs[primary], y),
                                                   "calibration": primary}
    reproflake_scores = _module("reproflake_scores")
    data = reproflake_scores.Data()
    four = {"Kev-4B": {}}
    for seed in SEEDS:
        raw, cal, _ = reproflake_scores.probabilities(reproflake_scores.trained_logits("kev4b_reproflake", seed), data)
        four["Kev-4B"][str(seed)] = {"raw": top_label(raw, data.y), "calibrated": top_label(cal, data.y),
                                     "calibration": "bcts"}
    raw, cal, _ = reproflake_scores.probabilities(reproflake_scores.hosted_logits("jev", data), data)
    four["Jev"] = {"zero-shot": {"raw": top_label(raw, data.y), "calibrated": top_label(cal, data.y),
                                 "calibration": "bcts"}}
    return {"FlakeBench detection, P(flaky)": det, "ReproFlake four-way, top-label confidence": four}


def reliability_figure(sources, path, drawn_seed="42"):
    tables = {}
    for panel, models in sources.items():
        for name, seeds in models.items():
            for seed, d in seeds.items():
                tables.setdefault(panel, {}).setdefault(name, {})[seed] = {
                    "calibration": d["calibration"], "raw": reliability(*d["raw"]),
                    "calibrated": reliability(*d["calibrated"])}
    fig, axes = plt.subplots(2, 2, figsize=(9, 9))
    for col, (panel, models) in enumerate(tables.items()):
        for row, name in enumerate(("Kev-4B", "Jev")):
            ax = axes[row, col]
            seed = drawn_seed if drawn_seed in models[name] else next(iter(models[name]))
            t = models[name][seed]
            ax.plot([0, 1], [0, 1], color=MUTED, linestyle="--", linewidth=1)
            for method, colour, mk in (("raw", "#2a78d6", "o"), ("calibrated", "#eb6834", "s")):
                b = t[method]["bins"]
                x, yv = [r["mean_score"] for r in b], [r["observed"] for r in b]
                lab = f"{'raw' if method == 'raw' else t['calibration'].upper()}  (ECE {t[method]['ece']:.3f})"
                ax.plot(x, yv, marker=mk, color=colour, linewidth=2, ms=6, label=lab)
                for r in b:
                    ax.annotate(str(r["n"]), (r["mean_score"], r["observed"]), fontsize=6, color=MUTED,
                                xytext=(4, -9 if method == "raw" else 4), textcoords="offset points")
            ax.set_xlim(0, 1)
            ax.set_ylim(0, 1)
            ax.set_aspect("equal")
            who = f"{name}, seed {seed}" if seed != "zero-shot" else f"{name}, zero-shot"
            ax.set_title(f"{who}\n{panel}", color=INK, fontsize=9, loc="left")
            ax.set_xlabel("Mean predicted probability in bin", color=INK, fontsize=8)
            ax.set_ylabel("Observed rate in bin", color=INK, fontsize=8)
            ax.legend(frameon=False, fontsize=7, loc="upper left")
            _style(ax)
    fig.suptitle(f"Reliability diagrams (15 equal-width bins; bins under {MIN_BIN} merged; labels = bin n)",
                 color=INK, fontsize=10, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return tables


# ---------------------------------------------------------------- prevalence and risk-coverage

def prevalence_lines(model, metric="ece_flaky_class"):
    """{method: {"shares", "mean", "lo", "hi"}}: mean over seeds of the per-draw mean; lo/hi the widest
    2.5-97.5% draw interval over seeds."""
    per_seed = list(model["per_seed"].values())
    shares = sorted(per_seed[0]["per_share"], key=float)
    out = {}
    for method in per_seed[0]["per_share"][shares[0]]["methods"]:
        v = [[s["per_share"][sh]["methods"][method][metric] for s in per_seed] for sh in shares]
        out[method] = {"shares": [float(sh) for sh in shares],
                       "mean": [float(np.mean([x["mean"] for x in row])) for row in v],
                       "lo": [min(x["lo"] for x in row) for row in v],
                       "hi": [max(x["hi"] for x in row) for row in v]}
    return out


def prevalence_figure(prev, path):
    names = list(prev["models"])
    fig, axes = plt.subplots(2, 4, figsize=(13, 6.4), sharey=True)
    data = {}
    colours = dict(zip(PREV_METHODS, ("#2a78d6", "#1baf7a", "#eb6834", "#6250d6", "#e87ba4")))
    for ax, name in zip(axes.flat, names):
        m = prev["models"][name]
        lines = data[name] = prevalence_lines(m)
        for method, l in lines.items():
            c = colours[method]
            ax.fill_between(l["shares"], l["lo"], l["hi"], color=c, alpha=0.12, linewidth=0)
            ax.plot(l["shares"], l["mean"], marker="o", ms=4, color=c, linewidth=2, label=PREV_METHODS[method])
        ax.set_xscale("log")
        ax.set_xticks(lines["raw"]["shares"], [f"{s:g}" for s in lines["raw"]["shares"]], rotation=45)
        ax.minorticks_off()
        ax.set_title(f"{m['label']} ({len(m['per_seed'])} {'seeds' if m['kind'] == 'trained' else 'run'})",
                     color=INK, fontsize=9, loc="left")
        _style(ax)
    for ax in axes[:, 0]:
        ax.set_ylabel("Flaky-class ECE, all tests", color=INK, fontsize=8)
    for ax in axes[-1]:
        ax.set_xlabel("Flaky share of the test draw (log)", color=INK, fontsize=8)
    last = axes.flat[len(names)] if len(names) < axes.size else None
    handles = {}
    for ax in axes.flat[:len(names)]:
        for h, l in zip(*ax.get_legend_handles_labels()):
            handles.setdefault(l, h)
    if last is not None:
        last.axis("off")
        last.legend(handles.values(), handles.keys(), frameon=False, fontsize=8, loc="center")
        for ax in axes.flat[len(names) + 1:]:
            ax.axis("off")
    fig.suptitle(f"Prevalence: flaky-class ECE by flaky share (FlakeBench, {prev['n_draws']} draws per fold "
                 "and share; band = widest 95% draw interval over seeds)", color=INK, fontsize=10, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return data


def mean_curve(per_seed, method, start=1):
    """Mean over seeds of the risk at each saved coverage, from index `start` on: `decisions.py`'s point 0 is the
    single most confident test (coverage 1/n), drawn as 0 coverage, so it is left out of the figure."""
    curves = [s[method]["curve"] for s in per_seed.values()]
    cov = curves[0]["coverage"]
    if any(c["coverage"] != cov for c in curves):
        raise ValueError("seeds disagree on the coverage grid")
    return {"coverage": cov[start:], "risk": np.mean([c["risk"] for c in curves], axis=0)[start:].tolist()}


def risk_coverage_figure(dec, path):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))      # own y scales: raw Clef-flash would flatten the rest
    data = {}
    ref = mean_curve({"length": {"raw": dec["reference"]["length_only"]}}, "raw")
    for ax, which in zip(axes, ("raw", "primary")):
        for key, m in dec["models"].items():
            name = DECISION_NAMES[key]
            method = "raw" if which == "raw" else m["primary"]
            c = mean_curve(m["per_seed"], method)
            data.setdefault(which, {})[name] = {"method": method, **c}
            col, mk = STYLE[name]
            ax.plot(c["coverage"], c["risk"], color=col, linewidth=2, marker=mk, ms=5, markevery=20, label=name)
        ax.plot(ref["coverage"], ref["risk"], color=INK, linestyle="--", linewidth=1.4, label="Length-only")
        ax.axhline(dec["reference"]["n_flaky"] / dec["reference"]["n"], color=MUTED, linewidth=1, linestyle=":")
        ax.set_xlim(0, 1)
        ax.set_ylim(bottom=0)
        ax.set_ylabel("Risk (error rate of the labelled share)", color=INK, fontsize=8)
        ax.set_title("Raw" if which == "raw" else "Primary calibration (Platt; BCTS for Clef-flash and Jev)",
                     color=INK, fontsize=10, loc="left")
        ax.set_xlabel("Coverage (share auto-labelled, most confident first)", color=INK, fontsize=8)
        _style(ax)
    data["length_only"] = ref
    axes[1].legend(frameon=False, fontsize=8, loc="upper left")
    fig.suptitle(f"Risk-coverage on FlakeBench ({dec['reference']['n']:,} tests, folds 1-4 pooled; mean over "
                 "seeds; coverage 1% to 100%; dotted = flaky share; y scales differ)", color=INK, fontsize=10,
                 x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return data


# ---------------------------------------------------------------- main

FIGURES = {"margins.png": "margins, from `results/statistics/statistics.json` (write-up statistics)",
           "category_auprc.png": "category AUPRC, from `results/per_category/per_category.json` (per-category results)",
           "reliability.png": "reliability, from the saved predictions (the decision and ReproFlake loaders)",
           "prevalence.png": "prevalence, from `results/prevalence/prevalence.json` (prevalence experiment)",
           "risk_coverage.png": "risk-coverage, from `results/decisions/decisions.json` (decision analysis)"}


def render(out):
    lines = ["# Figures", "", "`python scripts/figures.py`. Every plotted value is in "
             "`figures.json` under the figure's key.", "", "| Figure | Source |", "|---|---|"]
    lines += [f"| `{f}` | {s} |" for f, s in FIGURES.items()]
    lines += ["", "## Reliability, every seed", "",
              "| Task | Model | Seed | Calibration | ECE raw | ECE calibrated | Bins drawn raw / calibrated |",
              "|---|---|---|---|---|---|---|"]
    for panel, models in out["reliability"].items():
        for name, seeds in models.items():
            for seed, t in seeds.items():
                lines.append(f"| {panel} | {name} | {seed} | {t['calibration'].upper()} | {t['raw']['ece']:.3f} | "
                             f"{t['calibrated']['ece']:.3f} | {len(t['raw']['bins'])} / {len(t['calibrated']['bins'])} |")
    return "\n".join(lines) + "\n"


def main(out_dir=OUT, reliability_data=None):
    out_dir.mkdir(parents=True, exist_ok=True)
    s = json.loads(S_JSON.read_text(encoding="utf-8"))
    per_category = json.loads(PER_CATEGORY_JSON.read_text(encoding="utf-8"))
    prev = json.loads(PREV_JSON.read_text(encoding="utf-8"))
    dec = json.loads(DEC_JSON.read_text(encoding="utf-8"))
    out = {"margins": margins_figure(s["margins"], out_dir / "margins.png"),
           "category_auprc": category_auprc_figure(per_category, out_dir / "category_auprc.png"),
           "reliability": reliability_figure(reliability_data if reliability_data is not None
                                             else reliability_sources(), out_dir / "reliability.png"),
           "prevalence": prevalence_figure(prev, out_dir / "prevalence.png"),
           "risk_coverage": risk_coverage_figure(dec, out_dir / "risk_coverage.png")}
    (out_dir / "figures.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8")
    (out_dir / "figures.md").write_text(render(out), encoding="utf-8")
    return out


if __name__ == "__main__":
    main()
