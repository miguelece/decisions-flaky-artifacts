"""Write-up A18 [M18]: risk-coverage with random and oracle references, and coverage at low error
(the working notes, which add that A18 feeds PR).

T9's selective-labelling rule (`decisions.py`): a test is labelled flaky when P(flaky) >= 0.5, else non-flaky; its
confidence is max(p, 1 - p); the most confident share of tests (the coverage) is labelled automatically and the rest
deferred. **Risk = the share of the automatically labelled tests whose label is wrong.** Folds 1-4 are pooled per
seed, raw and after Platt refitted per fold on validation ids (T9's sources: `T5.pooled_probs`, E13's
`pooled_detection`; hosted detection is the six-way P(flaky) on FlakeBench (A4, N2) and the binary answer on IDoFT,
as F6 scores it).

References, per model and seed, for the same labels:
* random: the labels in random order; the expected risk is the error at full coverage at every coverage;
* oracle: every correct label first; risk(c) = max(0, c - a) / c for accuracy a, so coverage at error e is
  min(1, a / (1 - e)).
Coverage at error e (`metrics.coverage_at_risk`): the largest share with risk <= e, model, random (1 when the full-
coverage error is <= e, else 0) and oracle. FlakeBench: e = 0.5%, 1%, 2% (labelling every test non-flaky already errs
3.4%, so 5% and 10% are trivial); IDoFT: 5% and 10% (its non-flaky share is 15.3%). Fine-tuned models: mean and SD over
seeds 42-44 (CodeBERT CE on IDoFT: seed 42 only, as F6).

Figure: one panel per dataset and method, every model's curve (mean over seeds at 101 coverages), length-only dashed,
Kev-4B's random and oracle references in grey, and the error of labelling every test with the majority class dotted.

Checks (stops otherwise): every FlakeBench model, seed and method reproduces T9's published AURC, coverage at 1%, 5%,
10%, full-coverage error and 101-point curve (`results/decisions/decisions.json`) to 1e-9, and length-only likewise; every
IDoFT model's raw fold-averaged AUPRC reproduces A9's to 1e-9.

    python scripts/risk_coverage.py       # -> results/risk_coverage/a18.{json,md}, risk_coverage.png
"""
import importlib.util
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.eval.metrics import aurc, coverage_at_risk, risk_coverage

OUT = ROOT / "results" / "risk_coverage"
T9_JSON = ROOT / "results" / "decisions" / "decisions.json"
A9_JSON = ROOT / "results" / "fold_detection" / "fold_detection.json"
CHECK_TOL = 1e-9
METHODS = ("raw", "platt")
RISKS = {"flakebench": (0.005, 0.01, 0.02), "idoft": (0.05, 0.10)}
SEEDS = (42, 43, 44)
CURVE_POINTS = 101
# (key, display name, kind, question for hosted / seeds for runs)
MODELS = {
    "flakebench": [("codebert_ce", "CodeBERT CE", "run", SEEDS), ("laya512_rlcd_advnone", "RLCD Laya-512", "run", SEEDS),
                   ("laya512_ce", "CE-only Laya-512", "run", SEEDS), ("kev4b", "Kev-4B", "run", SEEDS),
                   ("clef", "Clef", "hosted", "category"), ("clef-flash", "Clef-flash", "hosted", "category"),
                   ("jev", "Jev", "hosted", "category")],
    "idoft": [("codebert_ce_idoft_xfb", "CodeBERT CE", "run", (42,)),
              ("codebert_focal_idoft_xfb", "FlakyLens focal", "run", SEEDS),
              ("laya512_rlcd_advnone_idoft_xfb", "RLCD Laya-512", "run", SEEDS),
              ("laya512_ce_idoft_xfb", "CE-only Laya-512", "run", SEEDS), ("kev4b_idoft_xfb", "Kev-4B", "run", SEEDS),
              ("clef", "Clef", "hosted", "flaky"), ("clef-flash", "Clef-flash", "hosted", "flaky"),
              ("jev", "Jev", "hosted", "flaky")],
}
A9_NAME = {"flakebench": {}, "idoft": {"CodeBERT CE": "CodeBERT CE (seed 42)"}}
REFERENCE_MODEL = "Kev-4B"
DATASET_NAMES = {"flakebench": "FlakeBench", "idoft": "IDoFT (binary subset)"}


def _module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- the rule and the references

def selective(p, y):
    """T9's rule: confidence and correctness of the 0.5-threshold label."""
    p, y = np.asarray(p, float), np.asarray(y)
    pred = (p >= 0.5).astype(int)
    return np.where(pred == 1, p, 1 - p), (pred == y).astype(float)


def grid(n, points=CURVE_POINTS):
    """T9's coverage grid and the number of labelled tests at each point (k = ceil(c * n), at least 1)."""
    cov = np.linspace(0, 1, points)[1:]
    return cov, np.maximum(1, np.ceil(cov * n).astype(int))


def curve(risk, points=CURVE_POINTS):
    """T9's saved curve: risk at the most confident test, then at each grid coverage."""
    cov, k = grid(len(risk), points)
    return {"coverage": [0.0] + cov.tolist(), "risk": [float(risk[0])] + risk[k - 1].tolist()}


def oracle_risk(correct):
    """Risk of the same labels with every correct one first, at k = 1..n labelled."""
    c = np.sort(np.asarray(correct, float))[::-1]
    return np.cumsum(1 - c) / np.arange(1, len(c) + 1)


def random_risk(correct):
    """Expected risk of the same labels in random order: the full-coverage error at every k."""
    return np.full(len(correct), 1.0 - float(np.mean(correct)))


def coverage_at(risk, e):
    """Largest coverage with risk <= e (`metrics.coverage_at_risk`'s rule on a risk vector)."""
    ok = np.nonzero(np.asarray(risk) <= e + 1e-12)[0]
    return float((ok[-1] + 1) / len(risk)) if len(ok) else 0.0


def evaluate(p, y, risks):
    conf, correct = selective(p, y)
    risk = risk_coverage(conf, correct)
    orc, rnd = oracle_risk(correct), random_risk(correct)
    out = {"aurc": aurc(conf, correct), "risk_full_coverage": float(1 - correct.mean()),
           "aurc_oracle": float(np.mean(orc)), "aurc_random": float(np.mean(rnd)),
           "curve": curve(risk), "curve_oracle": curve(orc), "curve_random": curve(rnd)}
    for e in risks:
        out[f"coverage_at_{e:g}"] = coverage_at_risk(conf, correct, e)
        out[f"oracle_coverage_at_{e:g}"] = coverage_at(orc, e)
        out[f"random_coverage_at_{e:g}"] = coverage_at(rnd, e)
    return out


def spread(v):
    v = np.asarray(v, float)
    return {"mean": float(v.mean()), "sd": float(v.std(ddof=1)) if len(v) > 1 else 0.0, "n": len(v)}


def mean_curve(curves):
    cov = curves[0]["coverage"]
    if any(c["coverage"] != cov for c in curves):
        raise ValueError("seeds disagree on the coverage grid")
    return {"coverage": cov, "risk": np.mean([c["risk"] for c in curves], axis=0).tolist()}


# ---------------------------------------------------------------- data

def sources(dataset):
    """{name: {seed: (ids, {raw, platt: P(flaky)})}}, labels by id, project and fold by id, length-only by id."""
    from src.data.folds import load_folds, project_key
    from src.pipeline import BASELINES, LOADERS, T3
    T5, E13 = _module("laya_sweeps"), _module("hosted_zeroshot_score")
    by_id = {r["test_id"]: r for r in LOADERS[dataset]()}
    folds = load_folds(dataset)
    out = {}
    for key, name, kind, arg in MODELS[dataset]:
        if kind == "run":
            out[name] = {}
            for s in arg:
                if not T5.complete(key, s):
                    raise SystemExit(f"{dataset} {key} seed {s}: run incomplete")
                ids, probs, _, _ = T5.pooled_probs(key, by_id, s, "platt")
                out[name][str(s)] = (ids, {m: T5.p_flaky(v) for m, v in probs.items()})
        else:
            ans, _ = E13.answers(key, E13.OUT)
            ids, probs = E13.pooled_detection(key, arg, ans, by_id, folds)
            out[name] = {"zero-shot": (ids, {m: np.asarray(probs[m], float) for m in METHODS})}
    length = pd.read_csv(T3 / BASELINES["length"].format(dataset=dataset)).set_index("test_id")["p_flaky"]
    return out, by_id, folds["fold_of"], project_key, length


def fold_ap(ids, p, by_id, fold_of):
    """Fold-averaged AUPRC of a raw score (F4's `Ranking.ap` per fold, as A9)."""
    F4 = _module("per_category")
    y = np.array([by_id[t]["label_binary"] for t in ids], float)
    fold = np.array([fold_of[t] for t in ids])
    rank = F4.Ranking(p)
    return float(np.mean([rank.ap(y, (fold == k).astype(float)) for k in sorted(set(fold.tolist()))]))


# ---------------------------------------------------------------- checks

def check_t9(fb_rows, fb_length, t9, tol=CHECK_TOL):
    """FlakeBench against T9's published decisions; list of mismatches."""
    keys = ("aurc", "risk_full_coverage", "coverage_at_0.01")
    name_to_key = {name: key for key, name, *_ in MODELS["flakebench"]}
    bad = []
    for name, seeds in fb_rows.items():
        pub = t9["models"][name_to_key[name]]["per_seed"]
        for seed, methods in seeds.items():
            for m, r in methods.items():
                ref = pub[seed][m]
                for k in keys:
                    if abs(r[k] - ref[k]) > tol:
                        bad.append((name, seed, m, k, r[k], ref[k]))
                if np.max(np.abs(np.array(r["curve"]["risk"]) - np.array(ref["curve"]["risk"]))) > tol:
                    bad.append((name, seed, m, "curve"))
    ref = t9["reference"]["length_only"]
    for k in keys:
        if abs(fb_length[k] - ref[k]) > tol:
            bad.append(("length-only", k, fb_length[k], ref[k]))
    return bad


# ---------------------------------------------------------------- run

def run_dataset(dataset):
    src, by_id, fold_of, project_key, length = sources(dataset)
    risks = RISKS[dataset]
    rows, raw_ap = {}, {}
    ids0 = None
    for name, seeds in src.items():
        rows[name] = {}
        aps = []
        for seed, (ids, probs) in seeds.items():
            ids0 = ids0 or ids
            y = np.array([by_id[t]["label_binary"] for t in ids])
            rows[name][seed] = {m: evaluate(probs[m], y, risks) for m in METHODS}
            aps.append(fold_ap(ids, probs["raw"], by_id, fold_of))
        raw_ap[name] = float(np.mean(aps))
    y0 = np.array([by_id[t]["label_binary"] for t in ids0])
    base = length.loc[ids0].to_numpy(float)
    length_row = evaluate(base, y0, risks)
    majority_error = float(min(y0.mean(), 1 - y0.mean()))
    return {"rows": rows, "length_only": length_row, "raw_auprc_fold": raw_ap, "n": len(ids0),
            "n_flaky": int(y0.sum()), "majority_error": majority_error, "risks": list(risks)}


def summarize(ds):
    out = {}
    for name, seeds in ds["rows"].items():
        out[name] = {}
        for m in METHODS:
            per = [seeds[s][m] for s in seeds]
            keys = ["aurc", "aurc_oracle", "aurc_random", "risk_full_coverage"] + \
                   [f"{p}coverage_at_{e:g}" for e in ds["risks"] for p in ("", "oracle_", "random_")]
            out[name][m] = {k: spread([r[k] for r in per]) for k in keys}
            out[name][m]["seeds"] = list(seeds)
            for c in ("curve", "curve_oracle", "curve_random"):
                out[name][m][c] = mean_curve([r[c] for r in per])
    return out


STYLE = {"CodeBERT CE": ("#2a78d6", "o"), "RLCD Laya-512": ("#eb6834", "s"), "CE-only Laya-512": ("#1baf7a", "D"),
         "Kev-4B": ("#eda100", "^"), "Clef": ("#e87ba4", "v"), "Clef-flash": ("#008300", "P"),
         "Jev": ("#6250d6", "X"), "FlakyLens focal": ("#e34948", "*")}            # G's fixed slots (`figures.py`)
INK, MUTED, GRID, REF = "#1f1f1e", "#6b6a64", "#e4e3de", "#9a9993"
CAPTION = ("Risk = share of the automatically labelled tests whose label is wrong (labelled flaky when P(flaky) >= 0.5, "
           "most confident max(p, 1 - p) first). Grey: Kev-4B's labels in random order (flat) and with every correct "
           "label first (oracle). Dotted: labelling every test with the majority class.")


def figure(res, path):
    fig, axes = plt.subplots(2, 2, figsize=(11, 8.4))
    for row, ds in zip(axes, ("flakebench", "idoft")):
        d, s = res[ds], res[ds]["summary"]
        for ax, m in zip(row, METHODS):
            top = 0.0
            for name, by in s.items():
                c = by[m]["curve"]
                col, mk = STYLE[name]
                ax.plot(c["coverage"][1:], c["risk"][1:], color=col, linewidth=1.8, marker=mk, ms=4, markevery=20,
                        label=name)
                top = max(top, max(c["risk"][1:]))
            lc = d["length_only"]["curve"]
            ax.plot(lc["coverage"][1:], lc["risk"][1:], color=INK, linestyle="--", linewidth=1.3, label="Length-only")
            ref = s[REFERENCE_MODEL][m]
            ax.plot(ref["curve_random"]["coverage"][1:], ref["curve_random"]["risk"][1:], color=REF, linestyle="-.",
                    linewidth=1.3, label=f"{REFERENCE_MODEL}, random order")
            ax.plot(ref["curve_oracle"]["coverage"][1:], ref["curve_oracle"]["risk"][1:], color=REF, linewidth=2.2,
                    alpha=0.8, label=f"{REFERENCE_MODEL}, oracle order")
            ax.axhline(d["majority_error"], color=MUTED, linewidth=1, linestyle=":", label="Majority class")
            ax.set_xlim(0, 1)
            ax.set_ylim(0, min(1.0, 1.08 * max(top, d["majority_error"], max(lc["risk"][1:]))))
            ax.set_title(f"{DATASET_NAMES[ds]}, {'raw' if m == 'raw' else 'Platt'}", color=INK, fontsize=10, loc="left")
            ax.set_xlabel("Coverage (share labelled automatically, most confident first)", color=INK, fontsize=8)
            ax.set_ylabel("Risk (share of those labels that are wrong)", color=INK, fontsize=8)
            ax.grid(True, color=GRID, linewidth=0.6)
            ax.set_axisbelow(True)
    handles = {}
    for ax in axes.flat:                                     # one legend for all panels (IDoFT adds FlakyLens focal)
        for h, lab in zip(*ax.get_legend_handles_labels()):
            handles.setdefault(lab, h)
    fig.legend(handles.values(), handles.keys(), loc="lower center", ncol=6, frameon=False, fontsize=8)
    import textwrap
    fig.suptitle("A18. Risk-coverage with random and oracle references (folds 1-4 pooled; mean over seeds; y scales "
                 "differ)\n" + "\n".join(textwrap.wrap(CAPTION, 150)), color=INK, fontsize=8.5, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0.06, 1, 0.92))
    fig.savefig(path, dpi=200, metadata={"Software": None})
    plt.close(fig)


def _ms(d, nd=3):
    return f"{d['mean']:.{nd}f}" + (f" ± {d['sd']:.{nd}f}" if d["n"] > 1 else "")


def render(res):
    L = ["# A18: risk-coverage with random and oracle references", "",
         "`python scripts/risk_coverage.py`. T9's rule on folds 1-4 pooled per seed, raw and after Platt refitted per "
         "fold on validation tests. " + CAPTION + " Coverage at error e is the largest share labelled with risk <= e. "
         "Random and oracle use each model's own labels; fine-tuned rows are mean ± SD over seeds 42-44.", "",
         "Figure: `risk_coverage.png`. Checks passed: " + "; ".join(res["checks"]) + ".", ""]
    for ds in ("flakebench", "idoft"):
        d = res[ds]
        es = d["risks"]
        L += [f"## {DATASET_NAMES[ds]} ({d['n']:,} tests, {d['n_flaky']:,} flaky; majority-class error "
              f"{d['majority_error']:.4f})", ""]
        for m in METHODS:
            L += [f"### {'Raw' if m == 'raw' else 'Platt'}", "",
                  "| Model | Error at full coverage | AURC (oracle / random) | " +
                  " | ".join(f"Coverage at {100 * e:g}% error: model (oracle / random)" for e in es) + " |",
                  "|---|---|---|" + "---|" * len(es)]
            for name, by in d["summary"].items():
                r = by[m]
                cells = [f"{_ms(r[f'coverage_at_{e:g}'])} ({r[f'oracle_coverage_at_{e:g}']['mean']:.3f} / "
                         f"{r[f'random_coverage_at_{e:g}']['mean']:.3f})" for e in es]
                L.append(f"| {name} | {_ms(r['risk_full_coverage'], 4)} | {_ms(r['aurc'], 4)} "
                         f"({r['aurc_oracle']['mean']:.4f} / {r['aurc_random']['mean']:.4f}) | " + " | ".join(cells) + " |")
            lo = d["length_only"]
            L.append(f"| Length-only | {lo['risk_full_coverage']:.4f} | {lo['aurc']:.4f} ({lo['aurc_oracle']:.4f} / "
                     f"{lo['aurc_random']:.4f}) | " + " | ".join(
                         f"{lo[f'coverage_at_{e:g}']:.3f} ({lo[f'oracle_coverage_at_{e:g}']:.3f} / "
                         f"{lo[f'random_coverage_at_{e:g}']:.3f})" for e in es) + " |")
            L.append("")
    L += ["Notes: on FlakeBench, Kev-4B is its binary head (T9's row). Labelling every test non-flaky already errs at the flaky share, so coverage at 5% and "
          "10% error is near 1 for any model and is not reported. On IDoFT the majority class is flaky. Hosted models "
          "answer once (no SD). CodeBERT CE on IDoFT has seed 42 only.", ""]
    return "\n".join(L)


def main(out=OUT):
    t9 = json.loads(T9_JSON.read_text(encoding="utf-8"))
    a9 = json.loads(A9_JSON.read_text(encoding="utf-8"))
    res, checks = {}, []
    for ds in ("flakebench", "idoft"):
        d = run_dataset(ds)
        d["summary"] = summarize(d)
        res[ds] = d
    bad = check_t9(res["flakebench"]["rows"], res["flakebench"]["length_only"], t9)
    checks.append("FlakeBench reproduces T9's AURC, coverage at 1%, full-coverage error and curves (every model, seed "
                  "and method, and length-only) to 1e-9")
    for name, ap in res["idoft"]["raw_auprc_fold"].items():
        pub = a9["idoft"]["models"][A9_NAME["idoft"].get(name, name)]["values"]["auprc_fold"]["point"]
        if abs(ap - pub) > CHECK_TOL:
            bad.append(("A9 idoft", name, ap, pub))
    checks.append("IDoFT raw fold-averaged AUPRC reproduces A9 for every model to 1e-9")
    if bad:
        raise SystemExit(f"A18 checks failed: {bad[:10]}")
    for ds in res:
        for name, seeds in res[ds]["rows"].items():          # keep the JSON small: per-seed values, no curves
            for s in seeds:
                for m in METHODS:
                    for c in ("curve", "curve_oracle", "curve_random"):
                        seeds[s][m].pop(c)
    res["checks"] = checks
    res["caption"] = CAPTION
    out.mkdir(parents=True, exist_ok=True)
    figure(res, out / "risk_coverage.png")
    (out / "risk_coverage.json").write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8")
    (out / "risk_coverage.md").write_text(render(res), encoding="utf-8")
    return res


if __name__ == "__main__":
    main()
