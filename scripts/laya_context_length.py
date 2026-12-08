"""Does longer context help RLCD Laya? FlakeBench detection at 512, 1,024 and 8,192 tokens.

Scope B (project decision, 2026-10-16): `laya512_rlcd_advnone` (the three-seed sweep runs),
`laya1024_rlcd_advnone`, `laya8192_rlcd_advnone`, seeds 42-44, folds 1-4. Each run and seed is scored exactly as
the Laya sweeps' FlakeBench detection table (`scripts/laya_sweeps.py::score_seed`: Platt refitted per fold on validation
ids only; raw AUPRC with a project interval, vs length-only and length + surface features, Brier skill and resolution).
Added here:

* longer minus 512 (and 8,192 minus 1,024) on the same seed and tests, by project-clustered paired bootstrap
  (raw AUPRC, Platt Brier skill), with the count of seeds whose interval excludes zero;
* the share of test inputs truncated at each length (the `truncated` field of the prediction files).

A seed is scored only when all four folds have `metrics.json`; missing ones are listed.

    python scripts/laya_context_length.py          # writes results/laya_context_length/context.{json,md}
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data.folds import load_folds
from src.pipeline import BASELINES, LOADERS, LENGTH_BASELINES_DIR, _lean, read_predictions

_spec = importlib.util.spec_from_file_location("laya_sweeps", ROOT / "scripts" / "laya_sweeps.py")
laya_sweeps = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(laya_sweeps)

OUT = ROOT / "results" / "laya_context_length"
RUNS = {512: "laya512_rlcd_advnone", 1024: "laya1024_rlcd_advnone", 8192: "laya8192_rlcd_advnone"}
SEEDS = (42, 43, 44)
PAIRS = ((1024, 512), (8192, 512), (8192, 1024))


def truncated_share(run, seed):
    flags = [r["truncated"] for k in laya_sweeps.FOLDS
             for r in read_predictions(laya_sweeps.RUNS / run / f"fold{k}_seed{seed}" / "predictions_test.jsonl")]
    return float(np.mean(flags))


def main(runs=RUNS, seeds=SEEDS):
    by_id = {r["test_id"]: r for r in LOADERS["flakebench"]()}
    load_folds("flakebench")                                   # checks the fold file's SHA-256
    base = {n: pd.read_csv(LENGTH_BASELINES_DIR / f.format(dataset="flakebench")).set_index("test_id")["p_flaky"]
            for n, f in BASELINES.items()}
    out = {"seeds": list(seeds), "runs": {str(L): r for L, r in runs.items()}, "lengths": {}, "missing": [],
           "differences": {}}
    kept = {}
    for L, run in runs.items():
        per_seed = {}
        for seed in seeds:
            if not laya_sweeps.complete(run, seed):
                out["missing"].append(f"{run} seed {seed}")
                continue
            per_seed[seed], kept[L, seed] = laya_sweeps.score_seed(run, "flakebench", "platt", seed, by_id, base)
            per_seed[seed]["truncated_share"] = truncated_share(run, seed)
        if per_seed:
            out["lengths"][str(L)] = {"run": run, "per_seed": per_seed, "over_seeds": laya_sweeps.summarise(per_seed)}
    for a, b in PAIRS:
        d = {s: laya_sweeps.a_minus_b(kept[a, s], kept[b, s]) for s in seeds if (a, s) in kept and (b, s) in kept}
        if d:
            out["differences"][f"{a}-{b}"] = {
                "per_seed": d,
                "auprc": laya_sweeps.spread([v["auprc"]["point"] for v in d.values()]),
                "brier_skill_cal": laya_sweeps.spread([v["brier_skill_cal"]["point"] for v in d.values()]),
                "auprc_seeds_excluding_zero": {"above": sum(v["auprc"]["lo"] > 0 for v in d.values()),
                                               "below": sum(v["auprc"]["hi"] < 0 for v in d.values())}}
    first = next(iter(kept.values()), None)
    if first:
        out["baseline_auprc"] = {n: _lean(b.loc[first[0]].to_numpy(float), first[1])["auprc"] for n, b in base.items()}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "context.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8")
    lines = md_lines(out)
    (OUT / "context.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return out


def md_lines(out):
    def ms(d, digits=3, signed=False):
        f = f"{{:{'+' if signed else ''}.{digits}f}}"
        if d["n"] == 1:
            return f"{f.format(d['mean'])} (one seed)"
        return f"{f.format(d['mean'])} ± {d['sd']:.{digits}f} ({f.format(d['min'])} to {f.format(d['max'])})"

    def c(d):
        return f"{d['point']:+.3f} [{d['lo']:+.3f}, {d['hi']:+.3f}]"

    lines = ["# RLCD Laya context length, FlakeBench detection", "",
             f"Mean ± SD (min to max) over the scored seeds of {', '.join(map(str, out['seeds']))}; each seed pools "
             "folds 1-4. Platt refitted per fold on validation ids only. Differences: project-clustered paired "
             "bootstrap, 1,000 resamples, 95% intervals.", ""]
    if out["missing"]:
        lines += [f"Not yet complete, not scored: {'; '.join(out['missing'])}.", ""]
    if not out["lengths"]:
        return lines + ["No complete seed."]
    lines += ["| Tokens | Run | Seeds | Test inputs truncated | AUPRC | vs length-only | vs length + surface features | "
              "Brier skill raw | Brier skill Platt | Resolution Platt |",
              "|---|---|---|---|---|---|---|---|---|---|"]
    for L, m in out["lengths"].items():
        o, n = m["over_seeds"], len(m["per_seed"])
        lines.append(f"| {L} | {m['run']} | {', '.join(map(str, m['per_seed']))} | {o['truncated_share']['mean']:.1%} | "
                     f"{ms(o['auprc'])} | {ms(o['vs_length'], signed=True)} "
                     f"({o['vs_length_seeds_excluding_zero_above']}/{n}) | {ms(o['vs_length+boundary'], signed=True)} "
                     f"({o['vs_length+boundary_seeds_excluding_zero_above']}/{n}) | {ms(o['brier_skill_raw'])} | "
                     f"{ms(o['brier_skill_cal'])} | {ms(o['brier_resolution_cal'], 4)} |")
    b = out["baseline_auprc"]
    lines += ["", f"Baselines on the same tests: length-only AUPRC {b['length']:.3f}, length + surface features "
                  f"{b['length+boundary']:.3f}. (k/n): seeds whose interval vs the baseline excludes zero, above."]
    if out["differences"]:
        lines += ["", "Longer minus shorter context, same seed and tests:", "",
                  "| Comparison | Raw AUPRC, mean ± SD | Seeds excluding zero (above / below) | Brier skill Platt, mean ± SD |",
                  "|---|---|---|---|"]
        for k, d in out["differences"].items():
            z = d["auprc_seeds_excluding_zero"]
            lines.append(f"| {k} | {ms(d['auprc'], signed=True)} | {z['above']} / {z['below']} of {d['auprc']['n']} | "
                         f"{ms(d['brier_skill_cal'], signed=True)} |")
        lines += ["", "| Comparison | Seed | Raw AUPRC | Brier skill Platt |", "|---|---|---|---|"]
        for k, d in out["differences"].items():
            for seed, v in d["per_seed"].items():
                lines.append(f"| {k} | {seed} | {c(v['auprc'])} | {c(v['brier_skill_cal'])} |")
    lines += ["", "Per seed (raw AUPRC [95% CI]):", "",
              "| Run | Seed | AUPRC [95% CI] | vs length-only | Truncated | Best epoch, folds 1-4 |",
              "|---|---|---|---|---|---|"]
    for m in out["lengths"].values():
        for seed, s in m["per_seed"].items():
            lines.append(f"| {m['run']} | {seed} | {s['auprc']:.3f} [{s['auprc_ci'][0]:.3f}, {s['auprc_ci'][1]:.3f}] | "
                         f"{c(s['vs']['length'])} | {s['truncated_share']:.1%} | "
                         f"{' / '.join(str(e) for e in s['best_epoch'].values())} |")
    return lines


if __name__ == "__main__":
    main()
