"""CodeBERT patience check.

Every CodeBERT run whose best epoch was >= 5 at patience 5 was rerun at patience 20, max 40
epochs, same seed, fold and data (`configs/<run>_p20.yaml`). Per pair, from each run's own outputs: best
(restored) epoch, epochs run, raw AUPRC (the six-way head's P(flaky) = 1 - P(non-flaky)) and Brier skill after
the primary calibration (Platt binary, BCTS six-way; `metrics.json`). Beside each AUPRC change, the seed spread
of that fold's patience-5 AUPRC where three seeds exist (label smoothing, FlakeBench); the IDoFT runs ran one seed.

The IDoFT detection release rule recomputed with CodeBERT CE's fold 4 replaced by the patience-20 rerun, pooled as in
`scripts/detection_stage1.py::pooled` (Platt refitted per fold on validation ids only): raw AUPRC minus IDoFT
length-only by project-clustered paired bootstrap (1,000 resamples). The Javadoc comparison (kept minus stripped, fold 4 of both
arms at patience 20) is recomputed the same way and reported only.

    python scripts/codebert_patience.py             # -> results/codebert_patience/patience.{json,md}
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data.folds import project_key
from src.eval.bootstrap import paired_bootstrap
from src.pipeline import BASELINES, LOADERS, RUNS, LENGTH_BASELINES_DIR, _lean, calibrate, read_predictions

OUT = ROOT / "results" / "codebert_patience"
# (patience-5 run, seed, fold); the patience-20 rerun is "<run>_p20".
PAIRS = [("codebert_ce_idoft", 42, 4), ("codebert_ce_idoft_comments", 42, 4), ("codebert_ls", 42, 2),
         ("codebert_ls_sixway", 42, 2), ("codebert_ls_sixway", 43, 2), ("codebert_ls_sixway", 44, 2)]
SEEDS = (42, 43, 44)


def run_dir(run, seed, fold):
    return RUNS / run / f"fold{fold}_seed{seed}"


def summary(run, seed, fold):
    d = run_dir(run, seed, fold)
    info = json.loads((d / "train_info.json").read_text(encoding="utf-8"))
    m = json.loads((d / "metrics.json").read_text(encoding="utf-8"))["methods"]
    primary = "platt" if "platt" in m else "bcts"
    return {"best_epoch": info["best_epoch"], "epochs_run": len(info["history"]), "patience": info["patience"],
            "auprc": m["raw"]["detection"]["overall"]["auprc"], "primary": primary,
            "brier_skill_primary": m[primary]["detection"]["overall"]["brier_skill"]}


def restored_epoch(history, patience):
    """Epoch the trainer restores (lowest validation loss) when it stops after `patience` epochs without one
    (`src/models/codebert.py::train`). Replaying it on one history isolates patience from run-to-run noise."""
    best, epoch, bad = float("inf"), -1, 0
    for h in history:
        if h["val_loss"] < best:
            best, epoch, bad = h["val_loss"], h["epoch"], 0
        else:
            bad += 1
            if bad >= patience:
                break
    return epoch


def seed_sd(run, fold):
    """SD (ddof 1) over seeds 42-44 of the fold's patience-5 raw AUPRC, or None with fewer than three seeds."""
    vals = [summary(run, s, fold)["auprc"] for s in SEEDS if (run_dir(run, s, fold) / "metrics.json").exists()]
    return float(np.std(vals, ddof=1)) if len(vals) == len(SEEDS) else None


def pooled(runs_by_fold, by_id, seed=42):
    """test ids, raw P(flaky), Platt P(flaky) over folds 1-4, each fold from its own run."""
    ids, p_raw, p_platt = [], [], []
    for k, run in sorted(runs_by_fold.items()):
        d = run_dir(run, seed, k)
        val, test = read_predictions(d / "predictions_val.jsonl"), read_predictions(d / "predictions_test.jsonl")
        zv, zt = (np.array([r["logits"] for r in s], float) for s in (val, test))
        cfg = {"task": "binary", "model": "", "calibration": ["raw", "platt"]}
        probs, _ = calibrate(cfg, [by_id[r["test_id"]] for r in val], zv, [by_id[r["test_id"]] for r in test], zt, [])
        ids += [r["test_id"] for r in test]
        p_raw.append(probs["raw"][:, 1])
        p_platt.append(probs["platt"][:, 1])
    return ids, np.concatenate(p_raw), np.concatenate(p_platt)


def diff(a, b, y, groups, key="auprc"):
    d = paired_bootstrap(lambda i: _lean(a[i], y[i])[key], lambda i: _lean(b[i], y[i])[key], groups)
    return {k: d[k] for k in ("point", "lo", "hi", "dropped", "excludes_zero")}


def idoft_detection_and_javadoc(by_id):
    length = pd.read_csv(LENGTH_BASELINES_DIR / BASELINES["length"].format(dataset="idoft")).set_index("test_id")["p_flaky"]
    out = {}
    for label, fold4 in (("patience 5 (as run)", "codebert_ce_idoft"), ("fold 4 at patience 20", "codebert_ce_idoft_p20")):
        ids, pr, pp = pooled({1: "codebert_ce_idoft", 2: "codebert_ce_idoft", 3: "codebert_ce_idoft", 4: fold4}, by_id)
        y = np.array([by_id[t]["label_binary"] for t in ids])
        groups = np.array([project_key(by_id[t]["project"]) for t in ids])
        base = length.loc[ids].to_numpy(float)
        out[label] = {"auprc": _lean(pr, y)["auprc"], "brier_skill_platt": _lean(pp, y)["brier_skill"],
                      "vs_length": diff(pr, base, y, groups)}
        out[label]["release_rule_met"] = out[label]["vs_length"]["lo"] > 0
    javadoc = {}
    for label, sfx in (("patience 5 (as run)", ""), ("fold 4 of both arms at patience 20", "_p20")):
        kept = pooled({**{k: "codebert_ce_idoft_comments" for k in (1, 2, 3)}, 4: "codebert_ce_idoft_comments" + sfx}, by_id)
        strip = pooled({**{k: "codebert_ce_idoft" for k in (1, 2, 3)}, 4: "codebert_ce_idoft" + sfx}, by_id)
        assert kept[0] == strip[0]
        y = np.array([by_id[t]["label_binary"] for t in kept[0]])
        groups = np.array([project_key(by_id[t]["project"]) for t in kept[0]])
        javadoc[label] = {"auprc_kept_minus_stripped": diff(kept[1], strip[1], y, groups),
                      "brier_skill_platt_kept_minus_stripped": diff(kept[2], strip[2], y, groups, "brier_skill")}
    return out, javadoc


def main(out=OUT):
    by_id = {r["test_id"]: r for r in LOADERS["idoft"]()}
    rows = []
    for run, seed, fold in PAIRS:
        p5, p20 = summary(run, seed, fold), summary(run + "_p20", seed, fold)
        hist = json.loads((run_dir(run + "_p20", seed, fold) / "train_info.json").read_text(encoding="utf-8"))["history"]
        rows.append({"run": run, "seed": seed, "fold": fold, "p5": p5, "p20": p20,
                     "replay_on_p20_history": {"p5": restored_epoch(hist, 5), "p20": restored_epoch(hist, 20)},
                     "auprc_change": p20["auprc"] - p5["auprc"],
                     "brier_skill_change": p20["brier_skill_primary"] - p5["brier_skill_primary"],
                     "seed_sd_auprc_p5": seed_sd(run, fold)})
    detection, javadoc = idoft_detection_and_javadoc(by_id)
    result = {"pairs": rows, "idoft_detection": detection, "javadoc": javadoc}
    Path(out).mkdir(parents=True, exist_ok=True)
    (Path(out) / "patience.json").write_text(json.dumps(result, indent=1, default=float) + "\n", encoding="utf-8")
    lines = md_lines(result)
    (Path(out) / "patience.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return result


def md_lines(r):
    def c(d):
        return f"{d['point']:+.3f} [{d['lo']:+.3f}, {d['hi']:+.3f}]"

    lines = ["# CodeBERT patience check", "",
             "| Run | Seed | Fold | Best (restored) epoch p5 / p20 | Epochs run p5 / p20 | AUPRC p5 / p20 | Change | "
             "Seed SD of fold AUPRC (p5) | Brier skill p5 / p20 (primary) | Replay on the p20 history: restored p5 / p20 |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for x in r["pairs"]:
        a, b, rp = x["p5"], x["p20"], x["replay_on_p20_history"]
        sd = "—" if x["seed_sd_auprc_p5"] is None else f"{x['seed_sd_auprc_p5']:.3f}"
        lines.append(f"| {x['run']} | {x['seed']} | {x['fold']} | {a['best_epoch']} / {b['best_epoch']} | "
                     f"{a['epochs_run']} / {b['epochs_run']} | {a['auprc']:.3f} / {b['auprc']:.3f} | "
                     f"{x['auprc_change']:+.3f} | {sd} | {a['brier_skill_primary']:.3f} / {b['brier_skill_primary']:.3f} "
                     f"({a['primary']}) | {rp['p5']} / {rp['p20']} |")
    lines += ["", "IDoFT detection release rule (CodeBERT CE, canonical IDoFT, folds 1-4, seed 42; raw AUPRC minus length-only):", "",
              "| Fold 4 | AUPRC | vs length-only [95% CI] | Rule met | Brier skill Platt |", "|---|---|---|---|---|"]
    for label, e in r["idoft_detection"].items():
        lines.append(f"| {label} | {e['auprc']:.3f} | {c(e['vs_length'])} | {'yes' if e['release_rule_met'] else 'no'} | "
                     f"{e['brier_skill_platt']:.3f} |")
    lines += ["", "Javadoc kept minus stripped (reported only), CodeBERT CE:", "",
              "| Fold 4 | AUPRC difference [95% CI] | Brier skill Platt difference [95% CI] |", "|---|---|---|"]
    for label, e in r["javadoc"].items():
        lines.append(f"| {label} | {c(e['auprc_kept_minus_stripped'])} | {c(e['brier_skill_platt_kept_minus_stripped'])} |")
    return lines


if __name__ == "__main__":
    main()
