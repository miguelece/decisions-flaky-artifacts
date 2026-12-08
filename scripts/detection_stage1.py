"""Stage-1 detection table from the four-fold runs of `scripts/run_model.py`.

For each model, the test predictions of folds 1-4 (results/runs/<name>/fold<k>_seed<s>/) are pooled. Raw
P(flaky) gives AUPRC; Platt and Platt + EM are refitted per fold from the saved validation and test
predictions (fit on that fold's validation ids only), and Brier skill is reported raw, after Platt (the
primary method on natural folds, ADR 0002) and after Platt + EM. The stage-1 detection
rule compares AUPRC with the length-only baseline (`results/length_baselines/predictions_flakebench_fresh_length.csv`)
by a project-clustered paired bootstrap (1,000 resamples):

    Go: at least one deciding model's 95% interval excludes zero, above length-only;
    Ambiguous: a deciding model leads on the point estimate but its interval includes zero;
    No-go: otherwise.

The same comparison against length + surface features is reported only. Sensitivity: the conflicting-label rows
(`conflicting_groups` in the fold file; 94 on FlakeBench) removed. The stage-1 detection call is a project decision; this script
states which rule outcome the numbers meet.

`--dataset idoft` applies the same rule to canonical IDoFT (detection on IDoFT): the IDoFT release rule is the
stage-1 detection rule on the second sample (project decision, 2026-10-14). IDoFT has no categories; it writes
results/detection_stage1/idoft.{json,md} (FlakeBench: results/detection_stage1/flakebench.{json,md}).

    python scripts/detection_stage1.py --decide codebert_ce laya512_ce [--report laya512_ce_weighted]
    python scripts/detection_stage1.py --dataset idoft --decide codebert_ce_idoft laya512_rlcd_advnone_idoft laya512_ce_idoft
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data.folds import load_folds, project_key
from src.eval.bootstrap import cluster_bootstrap, paired_bootstrap
from src.eval.metrics import report
from src.pipeline import RUNS, LENGTH_BASELINES_DIR as BASELINE_DIR, BASELINES, LOADERS, _lean, calibrate, read_predictions

OUT = ROOT / "results" / "detection_stage1"
OUTPUTS = {"flakebench": "flakebench", "idoft": "idoft"}   # {dataset: file stem under OUT}
SEED = 42


def pooled(name, by_id, seed=SEED):
    """test ids, raw P(flaky), Platt P(flaky), Platt + EM P(flaky), per-fold info, over folds 1-4."""
    ids, p_raw, p_platt, p_cal, folds = [], [], [], [], {}
    for k in range(1, 5):
        d = RUNS / name / f"fold{k}_seed{seed}"
        val, test = read_predictions(d / "predictions_val.jsonl"), read_predictions(d / "predictions_test.jsonl")
        zv = np.array([r["logits"] for r in val], float)
        zt = np.array([r["logits"] for r in test], float)
        vrows, trows = [by_id[r["test_id"]] for r in val], [by_id[r["test_id"]] for r in test]
        cfg = {"task": "binary" if zt.shape[1] == 2 else "sixway", "model": "",
               "calibration": ["raw", "platt", "platt_em"]}
        if cfg["task"] == "sixway":
            cfg["calibration"] = ["raw", "bcts", "bcts_em"]
        probs, info = calibrate(cfg, vrows, zv, trows, zt, [])
        _, primary, em = cfg["calibration"]
        flaky = (lambda p: p[:, 1]) if cfg["task"] == "binary" else (lambda p: 1.0 - p[:, 0])
        ids += [r["test_id"] for r in test]
        p_raw.append(flaky(probs["raw"]))
        p_platt.append(flaky(probs[primary]))
        p_cal.append(flaky(probs[em]))
        folds[k] = {"n": len(test), "em_estimated_prior": info[em]["em"]["estimated_prior"],
                    "em_converged": info[em]["em"]["converged"]}
    return ids, np.concatenate(p_raw), np.concatenate(p_platt), np.concatenate(p_cal), folds


def compare(p, base, y, groups):
    d = paired_bootstrap(lambda i: _lean(p[i], y[i])["auprc"], lambda i: _lean(base[i], y[i])["auprc"], groups)
    return {k: d[k] for k in ("point", "lo", "hi", "dropped")}


def rule(diffs):
    """Stage-1 detection rule outcome from {model: AUPRC difference vs length-only}."""
    if any(d["lo"] > 0 for d in diffs.values()):
        return "Go"
    if any(d["point"] > 0 for d in diffs.values()):
        return "Ambiguous"
    return "No-go"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--decide", nargs="+", required=True, help="models the stage-1 detection rule is applied to")
    ap.add_argument("--report", nargs="*", default=[], help="models reported alongside, not deciding")
    ap.add_argument("--dataset", default="flakebench", choices=sorted(OUTPUTS))
    args = ap.parse_args()
    fb = args.dataset == "flakebench"
    out_dir = OUT
    stem = OUTPUTS[args.dataset]
    by_id = {r["test_id"]: r for r in LOADERS[args.dataset]()}
    folds = load_folds(args.dataset)
    conflicting = {t for g in folds["conflicting_groups"] for t in g}
    base = {n: pd.read_csv(BASELINE_DIR / f.format(dataset=args.dataset)).set_index("test_id")["p_flaky"]
            for n, f in BASELINES.items()}
    out = {"dataset": args.dataset, "seed": SEED, "decide": args.decide, "report": args.report, "models": {}}
    for name in args.decide + args.report:
        ids, p_raw, p_platt, p_cal, finfo = pooled(name, by_id)
        y = np.array([by_id[t]["label_binary"] for t in ids])
        cat = np.array([by_id[t]["category"] for t in ids], dtype=object) if fb else None
        groups = np.array([project_key(by_id[t]["project"]) for t in ids])
        fold_of = np.array([folds["fold_of"][t] for t in ids])
        keep = np.array([t not in conflicting for t in ids])
        b = {n: s.loc[ids].to_numpy(float) for n, s in base.items()}
        rep_raw, rep_platt, rep_cal = report(p_raw, y, cat), report(p_platt, y, cat), report(p_cal, y, cat)
        m = {"n": len(ids), "n_flaky": int(y.sum()), "folds": finfo,
             "auprc": rep_raw["overall"]["auprc"],
             "auprc_ci": [cluster_bootstrap(lambda i: _lean(p_raw[i], y[i])["auprc"], groups)[k] for k in ("lo", "hi")],
             "auprc_nonflaky_positive": _lean(p_raw, y)["auprc_nonflaky_positive"],
             "auprc_nonflaky_positive_ci": [cluster_bootstrap(lambda i: _lean(p_raw[i], y[i])["auprc_nonflaky_positive"],
                                                              groups)[k] for k in ("lo", "hi")],
             "mcc_raw": rep_raw["overall"]["mcc"], "mcc_platt": rep_platt["overall"]["mcc"],
             "signed_gap_raw": rep_raw["overall"]["signed_gap_flaky_class"],
             "signed_gap_platt": rep_platt["overall"]["signed_gap_flaky_class"],
             "brier_skill_raw": rep_raw["overall"]["brier_skill"],
             "brier_skill_platt": rep_platt["overall"]["brier_skill"],
             "brier_skill_platt_ci": [cluster_bootstrap(lambda i: _lean(p_platt[i], y[i])["brier_skill"], groups)[k]
                                      for k in ("lo", "hi")],
             "brier_resolution_platt": rep_platt["overall"]["brier_resolution"],
             "ece_flaky_class_platt": rep_platt["overall"]["ece_flaky_class"],
             "brier_skill_platt_em": rep_cal["overall"]["brier_skill"],
             "brier_skill_platt_em_ci": [cluster_bootstrap(lambda i: _lean(p_cal[i], y[i])["brier_skill"], groups)[k]
                                         for k in ("lo", "hi")],
             "brier_resolution_platt_em": rep_cal["overall"]["brier_resolution"],
             "ece_flaky_class_raw": rep_raw["overall"]["ece_flaky_class"],
             "ece_flaky_class_platt_em": rep_cal["overall"]["ece_flaky_class"],
             "per_fold_auprc": {int(k): _lean(p_raw[fold_of == k], y[fold_of == k])["auprc"] for k in range(1, 5)},
             "per_category_auprc": {c: v["auprc"] for c, v in rep_raw.get("per_category", {}).items()},
             "vs": {n: compare(p_raw, b[n], y, groups) for n in base},
             "vs_without_conflicting": {n: compare(p_raw[keep], b[n][keep], y[keep], groups[keep]) for n in base},
             "baseline_auprc": {n: _lean(b[n], y)["auprc"] for n in base},
             "baseline_auprc_nonflaky_positive": {n: _lean(b[n], y)["auprc_nonflaky_positive"] for n in base},
             "baseline_auprc_without_conflicting": {n: _lean(b[n][keep], y[keep])["auprc"] for n in base},
             "n_without_conflicting": int(keep.sum())}
        out["models"][name] = m
    out["outcome"] = rule({n: out["models"][n]["vs"]["length"] for n in args.decide})
    out["outcome_without_conflicting"] = rule({n: out["models"][n]["vs_without_conflicting"]["length"]
                                               for n in args.decide})
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{stem}.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8")

    def ci(d):
        return f"{d['point']:+.3f} [{d['lo']:+.3f}, {d['hi']:+.3f}]"

    lines = (flakebench_lines if fb else idoft_lines)(out, args.decide, ci)
    (out_dir / f"{stem}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


def idoft_lines(out, decide, ci):
    """IDoFT table (canonical IDoFT): AUPRC for both positive classes, MCC, Brier skill, signed gap."""
    lines = ["| Model | AUPRC [95% CI] | AUPRC, non-flaky positive [95% CI] | vs length-only: difference [95% CI] | "
             "MCC raw / Platt | Brier skill raw / Platt [95% CI] | Resolution (Platt) | ECE flaky-class raw / Platt | "
             "Signed gap raw / Platt | Platt+EM Brier skill (estimated priors) | Per-fold AUPRC |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for name, m in out["models"].items():
        tag = name + ("" if name in decide else " (reported only)")
        priors = ", ".join(f"{f['em_estimated_prior'][1]:.3f}" if isinstance(f["em_estimated_prior"], list)
                           else f"{f['em_estimated_prior']:.3f}" for f in m["folds"].values())
        lines.append(f"| {tag} | {m['auprc']:.3f} [{m['auprc_ci'][0]:.3f}, {m['auprc_ci'][1]:.3f}] | "
                     f"{m['auprc_nonflaky_positive']:.3f} [{m['auprc_nonflaky_positive_ci'][0]:.3f}, "
                     f"{m['auprc_nonflaky_positive_ci'][1]:.3f}] | {ci(m['vs']['length'])} | "
                     f"{m['mcc_raw']:.3f} / {m['mcc_platt']:.3f} | {m['brier_skill_raw']:.3f} / "
                     f"{m['brier_skill_platt']:.3f} [{m['brier_skill_platt_ci'][0]:.3f}, {m['brier_skill_platt_ci'][1]:.3f}] | "
                     f"{m['brier_resolution_platt']:.4f} | {m['ece_flaky_class_raw']:.4f} / {m['ece_flaky_class_platt']:.4f} | "
                     f"{m['signed_gap_raw']:+.4f} / {m['signed_gap_platt']:+.4f} | {m['brier_skill_platt_em']:.3f} ({priors}) | "
                     f"{' / '.join(f'{v:.3f}' for v in m['per_fold_auprc'].values())} |")
    first = next(iter(out["models"].values()))
    n_conf = first["n"] - first["n_without_conflicting"]
    lines += ["", f"Baselines on the same {first['n']} tests ({first['n_flaky']} flaky): length-only AUPRC "
                  f"{first['baseline_auprc']['length']:.3f} (non-flaky positive "
                  f"{first['baseline_auprc_nonflaky_positive']['length']:.3f}), length + surface features "
                  f"{first['baseline_auprc']['length+boundary']:.3f} (reported only).",
              "", "vs length + surface features (reported only), and without the "
                  f"{n_conf} conflicting-label rows:", "",
              "| Model | vs length + surface features | n without conflicting | vs length-only without conflicting |",
              "|---|---|---|---|"]
    for name, m in out["models"].items():
        lines.append(f"| {name} | {ci(m['vs']['length+boundary'])} | {m['n_without_conflicting']} | "
                     f"{ci(m['vs_without_conflicting']['length'])} |")
    lines += ["", f"IDoFT release rule (the stage-1 detection rule on IDoFT, length-only, deciding models {', '.join(decide)}): "
                  f"**{'met' if out['outcome'] == 'Go' else 'not met'}** ({out['outcome']}); without the conflicting "
                  f"rows: {out['outcome_without_conflicting']}. The call is made on the three-seed sweeps.",
              "IDoFT's fixed twins are near-copies of flaky tests, so a model can learn the fix rather than "
              "flakiness; these results are reported separately from FlakeBench, never pooled."]
    return lines


def flakebench_lines(out, decide, ci):
    lines = ["| Model | AUPRC [95% CI] | vs length-only: difference [95% CI] | vs length + surface features: difference [95% CI] | "
             "Brier skill raw / Platt (primary, ADR 0002) [95% CI] / Platt+EM [95% CI] | Per-fold AUPRC | "
             "Per-category AUPRC |", "|---|---|---|---|---|---|---|"]
    for name, m in out["models"].items():
        tag = name + ("" if name in decide else " (reported only)")
        cats = ", ".join(f"{c} {v:.3f}" for c, v in m["per_category_auprc"].items())
        lines.append(f"| {tag} | {m['auprc']:.3f} [{m['auprc_ci'][0]:.3f}, {m['auprc_ci'][1]:.3f}] | {ci(m['vs']['length'])} | "
                     f"{ci(m['vs']['length+boundary'])} | {m['brier_skill_raw']:.3f} / {m['brier_skill_platt']:.3f} "
                     f"[{m['brier_skill_platt_ci'][0]:.3f}, {m['brier_skill_platt_ci'][1]:.3f}] / "
                     f"{m['brier_skill_platt_em']:.3f} "
                     f"[{m['brier_skill_platt_em_ci'][0]:.3f}, {m['brier_skill_platt_em_ci'][1]:.3f}] | "
                     f"{' / '.join(f'{v:.3f}' for v in m['per_fold_auprc'].values())} | {cats} |")
    first = next(iter(out["models"].values()))
    lines += ["", f"Baselines on the same tests: length-only AUPRC {first['baseline_auprc']['length']:.3f}, "
                  f"length + surface features {first['baseline_auprc']['length+boundary']:.3f}.",
              "", "Sensitivity without the 94 conflicting-label rows:", "",
              "| Model | n | vs length-only | vs length + surface features |", "|---|---|---|---|"]
    for name, m in out["models"].items():
        lines.append(f"| {name} | {m['n_without_conflicting']} | {ci(m['vs_without_conflicting']['length'])} | "
                     f"{ci(m['vs_without_conflicting']['length+boundary'])} |")
    lines += ["", f"Rule outcome (length-only, deciding models {', '.join(decide)}): **{out['outcome']}**; "
                  f"without the conflicting rows: **{out['outcome_without_conflicting']}**. The stage-1 detection call is a project decision."]
    return lines


if __name__ == "__main__":
    main()
