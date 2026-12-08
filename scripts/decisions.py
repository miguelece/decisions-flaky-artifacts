"""The decision analysis: risk-coverage, AURC, coverage at fixed error and expected cost, FlakeBench.

Every model's P(flaky) on FlakeBench folds 1-4, pooled per seed, raw and after its primary calibration (refitted per
fold on validation ids only; ADR 0002): local runs as in `scripts/laya_sweeps.py` (CodeBERT CE, RLCD and CE-only
Laya, Kev-4B when its runs exist; detection heads), hosted models from the saved zero-shot answers with one detection
score, since 2026-11-01 six-way P(flaky) for all three, calibrated with Platt as a binary score (project decision,
2026-11-02; the earlier choice was Clef binary + Platt and BCTS for the others; `results/hosted_score`). Length-only is the
reference curve. A seed is scored only when all four folds have finished.

Decision rule and metrics (project design, "Decision analysis"):

* selective labelling: predict flaky iff P(flaky) >= 0.5, confidence max(p, 1 - p); sort by confidence, auto-label
  the most confident fraction and defer the rest. Risk-coverage curve (101 coverage points kept for figures), AURC
  (lower is better; minus length-only by project-clustered paired bootstrap), coverage at error 1%, 5%, 10%, and the
  error at full coverage. On FlakeBench (3.4% flaky) labelling every test non-flaky already has 3.4% error, so
  coverage at 5% and 10% is near 1 for any model; the 1% point and AURC carry the comparison.
* expected cost, under two ASSUMED ratios (illustrations, not measurements): a missed real failure costs 10x or
  50x an unnecessary review. A test labelled flaky has its failures dismissed (cost C if it is not flaky); a test
  labelled non-flaky has its failures reviewed (cost 1 if it is flaky). Taking P(flaky) at face value, the
  cost-minimising label is flaky iff P(flaky) > C / (C + 1). Reported per 1,000 tests beside "review every
  failure" (cost = number of flaky tests), so a value below it means the model's labels save review effort.

    python scripts/decisions.py            # writes results/decisions/decisions.{json,md}
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data.folds import load_folds, project_key
from src.eval.bootstrap import paired_bootstrap
from src.eval.metrics import aurc, coverage_at_risk, risk_coverage
from src.pipeline import BASELINES, LOADERS, LENGTH_BASELINES_DIR


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


laya_sweeps = _load("laya_sweeps")
zeroshot = _load("hosted_zeroshot_score")

OUT = ROOT / "results" / "decisions"
SEEDS = (42, 43, 44)
RUN_MODELS = {"codebert_ce": "platt", "codebert_focal_flakebench": "platt", "laya512_rlcd_advnone": "platt",
              "laya512_ce": "platt", "kev4b": "platt"}                    # FL joined on its release (project decision, 2026-11-24)
# {hosted model: (E13 question, primary)}: the six-way P(flaky) for all three (A4), calibrated as a binary detection
# score with Platt (project decision, 2026-11-02, N2; T2 had chosen BCTS on the six-way answer, results/hosted_score/hosted_score.md)
HOSTED = {"clef": ("category", "platt"), "clef-flash": ("category", "platt"), "jev": ("category", "platt")}
RISKS = (0.01, 0.05, 0.10)
COST_RATIOS = (10, 50)          # ASSUMED: a missed real failure costs C unnecessary reviews
CURVE_POINTS = 101


def selective(p, y):
    """Confidence and correctness of the 0.5-threshold label."""
    pred = (p >= 0.5).astype(int)
    return np.where(pred == 1, p, 1 - p), (pred == y).astype(float)


def curve(p, y, points=CURVE_POINTS):
    """Risk at `points` evenly spaced coverages in (0, 1] (the k most confident tests, k = ceil(c * n))."""
    risk = risk_coverage(*selective(p, y))
    cov = np.linspace(0, 1, points)[1:]
    k = np.maximum(1, np.ceil(cov * len(risk)).astype(int))
    return {"coverage": [0.0] + cov.tolist(), "risk": [float(risk[0])] + risk[k - 1].tolist()}


def expected_cost(p, y, ratio):
    """Per 1,000 tests: cost of the cost-minimising labels from P(flaky) at face value, and of reviewing everything."""
    flag = p > ratio / (ratio + 1)
    cost = ratio * (flag & (y == 0)) + (~flag & (y == 1))
    return {"cost_per_1000": float(1000 * cost.mean()), "review_all_per_1000": float(1000 * y.mean()),
            "n_labelled_flaky": int(flag.sum()), "missed_real_failures": int((flag & (y == 0)).sum()),
            "threshold": ratio / (ratio + 1)}


def decision_metrics(p, y, groups, base):
    conf, correct = selective(p, y)
    a = aurc(conf, correct)
    diff = paired_bootstrap(lambda i: aurc(*selective(p[i], y[i])), lambda i: aurc(*selective(base[i], y[i])), groups)
    return {"aurc": a, "aurc_minus_length": {k: diff[k] for k in ("point", "lo", "hi", "dropped")},
            **{f"coverage_at_{r:g}": coverage_at_risk(conf, correct, r) for r in RISKS},
            "risk_full_coverage": float(1 - correct.mean()),
            **{f"cost_{c}x": expected_cost(p, y, c) for c in COST_RATIOS}, "curve": curve(p, y)}


def run_sources(by_id, models=RUN_MODELS, seeds=SEEDS):
    """{model: {seed: (ids, {method: P(flaky)})}} for every complete seed; missing (model, seed) listed."""
    out, missing = {}, []
    for name, primary in models.items():
        for seed in seeds:
            if not laya_sweeps.complete(name, seed):
                missing.append(f"{name} seed {seed}")
                continue
            ids, probs, _, _ = laya_sweeps.pooled_probs(name, by_id, seed, primary)
            out.setdefault(name, {})[seed] = (ids, {m: laya_sweeps.p_flaky(v) for m, v in probs.items()}, primary)
    return out, missing


def hosted_sources(by_id, models=HOSTED):
    folds = load_folds("flakebench")
    out = {}
    for name, (question, primary) in models.items():
        ans, _ = zeroshot.answers(name, zeroshot.OUT)
        ids, probs = zeroshot.pooled_detection(name, question, ans, by_id, folds)        # raw and Platt P(flaky)
        out[name] = {"zero-shot": (ids, {m: probs[m] for m in ("raw", primary)}, primary)}
    return out


def spread(v):
    v = np.asarray(v, float)
    return {"mean": float(v.mean()), "sd": float(v.std(ddof=1)) if len(v) > 1 else 0.0, "n": len(v)}


def main(run_models=RUN_MODELS, hosted=HOSTED, seeds=SEEDS):
    by_id = {r["test_id"]: r for r in LOADERS["flakebench"]()}
    length = pd.read_csv(LENGTH_BASELINES_DIR / BASELINES["length"].format(dataset="flakebench")).set_index("test_id")["p_flaky"]
    runs, missing = run_sources(by_id, run_models, seeds)
    sources = {**runs, **hosted_sources(by_id, hosted)}
    out = {"cost_ratios_are_assumptions": True, "missing": missing, "models": {}}
    ref = None
    for name, per_seed in sources.items():
        res = {}
        for seed, (ids, probs, primary) in per_seed.items():
            y = np.array([by_id[t]["label_binary"] for t in ids])
            groups = np.array([project_key(by_id[t]["project"]) for t in ids])
            base = length.loc[ids].to_numpy(float)
            res[seed] = {m: decision_metrics(p, y, groups, base) for m, p in probs.items()}
            if ref is None:
                ref = {"n": len(ids), "n_flaky": int(y.sum()),
                       "length_only": {k: v for k, v in decision_metrics(base, y, groups, base).items()
                                       if k != "aurc_minus_length"}}
        methods = list(next(iter(res.values())))
        over = {m: {k: spread([r[m][k] for r in res.values()])
                    for k in ("aurc", "risk_full_coverage", *(f"coverage_at_{r:g}" for r in RISKS))}
                for m in methods}
        for m in methods:
            over[m]["aurc_minus_length"] = spread([r[m]["aurc_minus_length"]["point"] for r in res.values()])
            over[m]["aurc_minus_length_seeds_below_zero"] = sum(r[m]["aurc_minus_length"]["hi"] < 0
                                                                for r in res.values())
            for c in COST_RATIOS:
                over[m][f"cost_{c}x"] = spread([r[m][f"cost_{c}x"]["cost_per_1000"] for r in res.values()])
        out["models"][name] = {"primary": next(iter(per_seed.values()))[2], "per_seed": res, "over_seeds": over}
    out["reference"] = ref
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "decisions.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8")
    lines = md_lines(out)
    (OUT / "decisions.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return out


def md_lines(out):
    def ms(d, digits=3, signed=False):
        f = f"{{:{'+' if signed else ''}.{digits}f}}"
        return f.format(d["mean"]) + ("" if d["n"] == 1 else f" ± {d['sd']:.{digits}f}")

    ref = out["reference"]
    lo = ref["length_only"]
    lines = ["# Decision analysis", "",
             f"FlakeBench folds 1-4 pooled ({ref['n']} tests, {ref['n_flaky']} flaky). Mean ± SD over seeds for local "
             "models (one value when one seed); hosted models are zero-shot. Label = flaky iff P(flaky) >= 0.5; "
             "tests auto-labelled most confident first. AURC: lower is better; minus length-only by project-clustered "
             "paired bootstrap (1,000 resamples).",
             "", "**Cost ratios are assumptions for illustration, not measurements.**"]
    if out["missing"]:
        lines += ["", f"Not yet complete, not scored: {'; '.join(out['missing'])}."]
    lines += ["", "| Model | Variant | Seeds | AURC | AURC minus length-only | Coverage at 1% / 5% / 10% error | "
                  "Error at full coverage | Cost per 1,000, 10x / 50x |", "|---|---|---|---|---|---|---|---|"]
    for name, m in out["models"].items():
        for meth, o in m["over_seeds"].items():
            seeds = ", ".join(map(str, m["per_seed"]))
            lines.append(f"| {name} | {meth} | {seeds} | {ms(o['aurc'], 4)} | {ms(o['aurc_minus_length'], 4, True)} "
                         f"({o['aurc_minus_length_seeds_below_zero']}/{o['aurc']['n']} with interval below zero) | "
                         f"{ms(o['coverage_at_0.01'])} / {ms(o['coverage_at_0.05'])} / {ms(o['coverage_at_0.1'])} | "
                         f"{ms(o['risk_full_coverage'], 4)} | {ms(o['cost_10x'], 1)} / {ms(o['cost_50x'], 1)} |")
    lines.append(f"| length-only | — | — | {lo['aurc']:.4f} | — | {lo['coverage_at_0.01']:.3f} / "
                 f"{lo['coverage_at_0.05']:.3f} / {lo['coverage_at_0.1']:.3f} | {lo['risk_full_coverage']:.4f} | "
                 f"{lo['cost_10x']['cost_per_1000']:.1f} / {lo['cost_50x']['cost_per_1000']:.1f} |")
    lines += ["", f"Review every failure: {lo['cost_10x']['review_all_per_1000']:.1f} per 1,000 tests at either ratio "
                  "(one unnecessary review per flaky test). Cost-minimising thresholds on P(flaky): "
                  + ", ".join(f"{c}x > {c / (c + 1):.3f}" for c in COST_RATIOS) + "."]
    return lines


if __name__ == "__main__":
    main()
