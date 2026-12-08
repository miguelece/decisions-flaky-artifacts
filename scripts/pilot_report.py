"""Metrics, temperature scaling and reliability diagrams for the pilot predictions.

For each model: MCC, flaky-class F1, AUPRC, ECE (15 equal-width bins; top-label and flaky-class),
signed confidence-accuracy gap, Brier, NLL on the test split, from raw logits (T=1). Laya is also
scored with its shipped Noul temperature. Temperature scaling is fitted on the validation split and
applied to test. Writes results/pilot/metrics.json, results/pilot/metrics.md and
results/pilot/reliability_<model>.png.

    python scripts/pilot_report.py [pred_dir] [out_dir] [model ...]   (defaults: predictions/pilot results/pilot, the four pilot models)
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from src.calibration.temperature import em_prior_shift, fit_platt, fit_temperature, p_flaky, platt_p
from src.data.datasets import read_jsonl
from src.eval.metrics import binary_metrics, reliability_table

MODELS = ["codebert", "laya512", "laya1024", "laya8192"]


def load(name, P, R):
    if not (P / f"{name}_test_logits.npy").exists():
        return None
    test = read_jsonl(P / f"{name}.jsonl")
    val = read_jsonl(P / f"{name}_val.jsonl")
    info = json.loads(Path(f"{R}/{name}_train.json").read_text())
    return {"test_logits": np.load(P / f"{name}_test_logits.npy"), "val_logits": np.load(P / f"{name}_val_logits.npy"),
            "y_test": np.array([r["label"] for r in test]), "y_val": np.array([r["label"] for r in val]),
            "trunc": np.array([r["truncated"] for r in test]), "info": info}


def diagram(name, variants, y, path):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5))
    for ax, kind in zip(axes, ("flaky-class", "top-label")):
        ax.plot([0, 1], [0, 1], color="#999", lw=1, ls="--")
        for label, p in variants.items():
            if kind == "flaky-class":
                rows = reliability_table(p, y)
            else:
                pred = (p >= 0.5).astype(int)
                rows = reliability_table(np.where(pred == 1, p, 1 - p), (pred == y).astype(float))
            xs = [r["mean_score"] for r in rows]; ys = [r["observed"] for r in rows]; ns = [r["n"] for r in rows]
            ax.plot(xs, ys, marker="o", lw=1.5, label=label)
            for x_, y_, n_ in zip(xs, ys, ns):
                ax.annotate(str(n_), (x_, y_), fontsize=6, alpha=0.6, xytext=(2, 2), textcoords="offset points")
        ax.set_xlim(0, 1); ax.set_ylim(0, 1)
        ax.set_xlabel("mean predicted P(flaky)" if kind == "flaky-class" else "mean confidence")
        ax.set_ylabel("observed flaky rate" if kind == "flaky-class" else "accuracy")
        ax.set_title(f"{name}: {kind} reliability (15 bins, n per bin)", fontsize=9)
        ax.legend(fontsize=7)
    fig.tight_layout(); fig.savefig(path, dpi=130); plt.close(fig)


TRAIN_PRIOR = 170 / 5330   # pilot train split flaky rate


def prior_offset(info):
    """Logit offset that maps a model's outputs back to the training prevalence, or None.

    Balanced class weights (and FlakyLens's balanced-alpha focal loss) train as if the classes were
    equally frequent, so P(flaky) is shifted by the prior ratio (Saerens et al. 2002); logit-adjusted
    training learns balanced logits that need + log prior (Menon et al. 2021)."""
    if info.get("logit_offset"):
        return np.array(info["logit_offset"])
    if info.get("effective_train_prior") == 0.5:
        pi = info.get("train_prior", TRAIN_PRIOR)
        return np.array([0.0, np.log(pi / (1 - pi))])
    return None


def main(pred_dir="predictions/pilot", out_dir="results/pilot", models=None):
    P, R = Path(pred_dir), Path(out_dir)
    results = {}
    for name in models or MODELS:
        d = load(name, P, R)
        if d is None:
            print(f"skip {name}: no predictions"); continue
        T = fit_temperature(d["val_logits"], d["y_val"])
        variants = {"raw (T=1)": p_flaky(d["test_logits"], 1.0), f"TS (T={T:.2f}, fit on val)": p_flaky(d["test_logits"], T)}
        shipped = d["info"].get("shipped_noul_temperature")
        if shipped:
            variants[f"shipped (T={shipped:.2f})"] = p_flaky(d["test_logits"], shipped)
        r = {"fitted_T": T, "shipped_T": shipped, "best_epoch": d["info"]["best_epoch"],
             "wall_min": d["info"]["wall_seconds"] / 60, "peak_GiB": d["info"]["peak_GiB"],
             "truncation_rate": float(d["trunc"].mean()),
             "truncation_rate_flaky": float(d["trunc"][d["y_test"] == 1].mean())}
        r["raw"] = binary_metrics(variants["raw (T=1)"], d["y_test"])
        r["ts"] = binary_metrics(p_flaky(d["test_logits"], T), d["y_test"])
        if shipped:
            r["shipped"] = binary_metrics(p_flaky(d["test_logits"], shipped), d["y_test"])
        off = prior_offset(d["info"])
        if off is not None:
            zt, zv = d["test_logits"] + off, d["val_logits"] + off
            Tc = fit_temperature(zv, d["y_val"])
            variants["prior-corrected"] = p_flaky(zt, 1.0)
            r["prior_offset"] = off.tolist()
            r["corrected"] = binary_metrics(p_flaky(zt, 1.0), d["y_test"])
            r["ts_corrected"] = binary_metrics(p_flaky(zt, Tc), d["y_test"])
            r["fitted_T_corrected"] = Tc
        # Alexandari et al. 2020 recipe: Platt (binary BCTS) on val -> source prior = mean calibrated val
        # prediction -> Saerens EM to the (unlabeled) test prevalence.
        a, b = fit_platt(d["val_logits"], d["y_val"])
        p_platt = platt_p(d["test_logits"], a, b)
        src = float(platt_p(d["val_logits"], a, b).mean())
        p_em, pi_hat = em_prior_shift(p_platt, src)
        r["platt"] = binary_metrics(p_platt, d["y_test"])
        r["platt_em"] = binary_metrics(p_em, d["y_test"])
        r["platt_params"] = {"a": a, "b": b, "source_prior": src, "em_test_prior": pi_hat,
                             "true_test_prior": float(d["y_test"].mean())}
        variants["Platt (val)"] = p_platt
        variants[f"Platt+EM (prior {pi_hat:.3f})"] = p_em
        results[name] = r
        diagram(name, variants, d["y_test"], f"{R}/reliability_{name}.png")

    (R / "metrics.json").write_text(json.dumps(results, indent=1))
    lines = ["| Model | MCC | Flaky F1 | AUPRC | ECE raw (top / flaky-class) | Signed gap raw (top / flaky-class) | ECE after TS (top / flaky-class) | T (val) | Brier raw | Pred. flaky / true | Truncation (all / flaky) | Best ep | Wall min |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for name, r in results.items():
        a, t = r["raw"], r["ts"]
        lines.append(f"| {name} | {a['mcc']:.3f} | {a['f1_flaky']:.3f} | {a['auprc']:.3f} | {a['ece_top_label']:.4f} / {a['ece_flaky_class']:.4f} | "
                     f"{a['signed_gap_top_label']:+.4f} / {a['signed_gap_flaky_class']:+.4f} | {t['ece_top_label']:.4f} / {t['ece_flaky_class']:.4f} | "
                     f"{r['fitted_T']:.2f} | {a['brier']:.4f} | {a['n_pred_flaky']} / {a['n_flaky']} | {r['truncation_rate']:.1%} / {r['truncation_rate_flaky']:.1%} | {r['best_epoch']} | {r['wall_min']:.0f} |")
    shipped_rows = [(n, r) for n, r in results.items() if r.get("shipped")]
    if shipped_rows:
        lines += ["", "Laya with its shipped Noul temperature (vs raw):", "",
                  "| Model | T shipped | MCC | ECE top / flaky-class | Signed gap top / flaky-class | Brier | mean P(flaky) on flaky / non-flaky |",
                  "|---|---|---|---|---|---|---|"]
        for n, r in shipped_rows:
            s = r["shipped"]
            lines.append(f"| {n} | {r['shipped_T']:.2f} | {s['mcc']:.3f} | {s['ece_top_label']:.4f} / {s['ece_flaky_class']:.4f} | "
                         f"{s['signed_gap_top_label']:+.4f} / {s['signed_gap_flaky_class']:+.4f} | {s['brier']:.4f} | {s['mean_p_on_flaky']:.3f} / {s['mean_p_on_nonflaky']:.3f} |")
    corr = [(n, r) for n, r in results.items() if r.get("corrected")]
    if corr:
        lines += ["", "Prior-corrected to the training prevalence (balanced-weight / logit-adjusted models):", "",
                  "| Model | MCC | Flaky F1 | ECE flaky-class | Signed gap flaky-class | Brier | NLL | ECE after TS on corrected (T) | mean P(flaky) on flaky / non-flaky |",
                  "|---|---|---|---|---|---|---|---|---|"]
        for n, r in corr:
            c, t = r["corrected"], r["ts_corrected"]
            lines.append(f"| {n} | {c['mcc']:.3f} | {c['f1_flaky']:.3f} | {c['ece_flaky_class']:.4f} | {c['signed_gap_flaky_class']:+.4f} | "
                         f"{c['brier']:.4f} | {c['nll']:.4f} | {t['ece_flaky_class']:.4f} ({r['fitted_T_corrected']:.2f}) | {c['mean_p_on_flaky']:.3f} / {c['mean_p_on_nonflaky']:.3f} |")
    lines += ["", "Platt scaling on val, then Saerens EM to the unlabeled test prevalence (Alexandari et al. 2020):", "",
              "| Model | ECE flaky-class raw / TS / Platt / Platt+EM | Signed gap Platt / Platt+EM | Brier raw / Platt+EM | NLL raw / Platt+EM | EM prevalence (true) |",
              "|---|---|---|---|---|---|"]
    for n, r in results.items():
        a, t, pl, pe, pp = r["raw"], r["ts"], r["platt"], r["platt_em"], r["platt_params"]
        lines.append(f"| {n} | {a['ece_flaky_class']:.4f} / {t['ece_flaky_class']:.4f} / {pl['ece_flaky_class']:.4f} / {pe['ece_flaky_class']:.4f} | "
                     f"{pl['signed_gap_flaky_class']:+.4f} / {pe['signed_gap_flaky_class']:+.4f} | {a['brier']:.4f} / {pe['brier']:.4f} | "
                     f"{a['nll']:.4f} / {pe['nll']:.4f} | {pp['em_test_prior']:.4f} ({pp['true_test_prior']:.4f}) |")
    lines += ["", "| Model | mean P(flaky) raw on flaky / non-flaky | NLL raw | NLL after TS |", "|---|---|---|---|"]
    for n, r in results.items():
        lines.append(f"| {n} | {r['raw']['mean_p_on_flaky']:.3f} / {r['raw']['mean_p_on_nonflaky']:.3f} | {r['raw']['nll']:.4f} | {r['ts']['nll']:.4f} |")
    (R / "metrics.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main(*sys.argv[1:3], models=sys.argv[3:] or None)
