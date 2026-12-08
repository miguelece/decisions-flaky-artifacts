"""RLCD collapse time box on the dev fold (the pilot split; development only).

Reproduces Laya-512 RLCD + CE on one-hot targets, logs per-step diagnostics, then tries the planned candidate
fixes one at a time, smallest first. A fix counts only if, on validation, P(flaky) separates the classes
(AUPRC above the length-only baseline on the same validation tests) and does not collapse.

Diagnostics per micro-batch: reward mean and variance, within-item reward spread, advantage size before and
after normalization, mean P(true option) on the batch's flaky and non-flaky items; every DIAG_EVERY steps
also the gradient norms of the REINFORCE and CE terms (all trainable parameters) and the cosine between
them on the head's parameters.

Dev data: the test ids of the pilot's train and validation splits (`flaky-calibration/data/processed/
pilot/flakebench_{train,val}.jsonl`, read-only), rebuilt from today's records so model input goes through
`model_input`. The pilot's test split is not used. Budget: no new variant starts after BUDGET_HOURS.

    python scripts/rlcd_diagnosis.py [variant ...]
"""
import json
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("USE_TF", "0")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np
import torch
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.preprocessing import StandardScaler

from src.data.datasets import load_flakebench, read_jsonl
from src.data.inputs import model_input
from src.features.length import length_features
from src.models import laya_rlcd as L

PILOT = ROOT.parent / "flaky-calibration" / "data" / "processed" / "pilot"
OUT = ROOT / "results" / "rlcd_diagnosis"
SEED = 42
DIAG_EVERY = 10
BUDGET_HOURS = 3.0
MICRO_BATCH, GRAD_ACCUM = 4, 4

# Candidate fixes in the planned order (smallest first), after the reproduction and a CE-only reference.
VARIANTS = {
    "repro": {"epochs": 1},                                  # upstream RLCD + CE, unweighted (the pilot)
    "warmstart": {"warmup_ce_epochs": 1},                     # CE only for epoch 1, then RLCD + CE
    "rl_0.1": {"rl_weight": 0.1},                             # REINFORCE term down-weighted 10x
    "adv_none": {"adv_norm": "none"},                         # no division by the micro-batch std
    "adv_item": {"adv_norm": "item"},                         # per-item std, floored at 1e-2
    "rl_balanced": {"rl_balanced": True},                     # class-balanced weights on the RL term only
    "sigma_low": {"sigma_start": 0.1, "sigma_end": 0.05},     # lower exploration noise
    "ce_only": {"rl_weight": 0.0},                            # reference: REINFORCE off, unweighted
}


def log(msg):
    print(time.strftime("%H:%M:%S"), msg, flush=True)


def dev_splits():
    by_id = {r["test_id"]: r for r in load_flakebench()}
    out = {}
    for s in ("train", "val"):
        rows = [by_id[r["test_id"]] for r in read_jsonl(PILOT / f"flakebench_{s}.jsonl")]
        out[s] = [r for r in rows if model_input(r)]
    return out


def length_baseline_auprc(splits):
    X = {s: np.array([length_features(str(model_input(r))) for r in rows], float) for s, rows in splits.items()}
    y = {s: np.array([r["label_binary"] for r in rows]) for s, rows in splits.items()}
    sc = StandardScaler().fit(X["train"])
    clf = LogisticRegression(max_iter=5000).fit(sc.transform(X["train"]), y["train"])
    return float(average_precision_score(y["val"], clf.predict_proba(sc.transform(X["val"]))[:, 1]))


def val_report(model, items, pad_id, device):
    z = L.predict_logits(model, items, pad_id, device)
    y = torch.tensor([it["label"] for it in items])
    p = torch.softmax(z, -1)[:, 1].numpy()
    yn = y.numpy()
    return {"val_ce": float(torch.nn.functional.cross_entropy(z, y)),
            "auprc": float(average_precision_score(yn, p)),
            "mean_p_flaky_on_flaky": float(p[yn == 1].mean()), "mean_p_flaky_on_nonflaky": float(p[yn == 0].mean()),
            "median_p_flaky": float(np.median(p)), "share_below_1e-4": float((p < 1e-4).mean()),
            "max_p_flaky": float(p.max())}


def collapsed(rep):
    return rep["mean_p_flaky_on_flaky"] < 1e-3 or rep["share_below_1e-4"] > 0.99


class Diagnostics:
    """on_stats hook for `L.train_epoch`: records every step and, every DIAG_EVERY steps, per-term gradient
    norms (it then accumulates that piece's gradients itself)."""

    def __init__(self, model):
        self.steps = []
        self.head = {id(p) for n, p in model.named_parameters() if not n.startswith("encoder.") and p.requires_grad}

    def __call__(self, step, stats, loss_rl, loss_ce, params, scale):
        rec = {"step": step, **stats, "loss_rl": loss_rl.item(), "loss_ce": loss_ce.item()}
        self.steps.append(rec)
        if step % DIAG_EVERY:
            return False
        norms, head_g = {}, {}
        for name, loss, retain in (("rl", loss_rl, True), ("ce", loss_ce, False)):
            grads = torch.autograd.grad(loss * scale, params, retain_graph=retain, allow_unused=True)
            sq = 0.0
            head_g[name] = []
            for p, g in zip(params, grads):
                if g is None:
                    continue
                sq += float(g.float().pow(2).sum())
                if id(p) in self.head:
                    head_g[name].append(g.detach().flatten().float())
                p.grad = g.detach().clone() if p.grad is None else p.grad + g.detach()
            norms[name] = (sq ** 0.5) / scale
        a, b = torch.cat(head_g["rl"]), torch.cat(head_g["ce"])
        rec.update(grad_norm_rl=norms["rl"], grad_norm_ce=norms["ce"],
                   head_grad_cosine_rl_ce=float(torch.dot(a, b) / (a.norm() * b.norm() + 1e-12)))
        return True


def run_variant(name, opts, splits, base_auprc, device):
    model_dir = L.laya_model_dir()
    tok, cfg = L.load_tokenizer_and_cfg(model_dir, 512, 192)
    items = {s: [L.build_item(tok, cfg, model_input(r), r["label_binary"]) for r in rows] for s, rows in splits.items()}
    prior = np.mean([it["label"] for it in items["train"]])
    torch.manual_seed(SEED)
    model = L.load_model(model_dir, cfg, device)
    epochs = opts.get("epochs", 3)
    n_micro = -(-len(items["train"]) // MICRO_BATCH)
    opt, sched = L.make_optimizer(model, -(-n_micro // GRAD_ACCUM) * epochs)
    s0, s1 = opts.get("sigma_start", L.SIGMA_START), opts.get("sigma_end", L.SIGMA_END)
    rl_cw = [1 / (2 * (1 - prior)), 1 / (2 * prior)] if opts.get("rl_balanced") else None
    diag = Diagnostics(model)
    epochs_out, best = [], None
    for ep in range(epochs):
        sigma = s0 + (s1 - s0) * ep / max(1, epochs - 1)
        rl_weight = 0.0 if ep < opts.get("warmup_ce_epochs", 0) else opts.get("rl_weight", 1.0)
        t0 = time.perf_counter()
        first = len(diag.steps)
        loss, _ = L.train_epoch(model, items["train"], opt, sched, tok.pad_token_id, device, sigma, MICRO_BATCH,
                                GRAD_ACCUM, seed=SEED + ep, rl_weight=rl_weight, adv_norm=opts.get("adv_norm", "global"),
                                rl_class_weights=rl_cw, on_stats=diag)
        rep = val_report(model, items["val"], tok.pad_token_id, device)
        steps = diag.steps[first:]
        gn = [s for s in steps if "grad_norm_rl" in s]
        summary = {"epoch": ep + 1, "sigma": sigma, "rl_weight": rl_weight, "train_loss": loss,
                   "seconds": time.perf_counter() - t0, "peak_GiB": torch.cuda.max_memory_allocated() / 2 ** 30,
                   **rep, "collapsed": collapsed(rep),
                   "mean_reward": float(np.mean([s["reward_mean"] for s in steps])),
                   "mean_adv_abs_before_norm": float(np.mean([s["adv_abs_before_norm"] for s in steps])),
                   "mean_adv_abs": float(np.mean([s["adv_abs"] for s in steps])),
                   "mean_grad_norm_rl": float(np.mean([s["grad_norm_rl"] for s in gn])) if gn else None,
                   "mean_grad_norm_ce": float(np.mean([s["grad_norm_ce"] for s in gn])) if gn else None}
        epochs_out.append(summary)
        log(f"[{name}] epoch {ep + 1}: val AUPRC {rep['auprc']:.3f} (length {base_auprc:.3f}) | val CE {rep['val_ce']:.4f} | "
            f"P(flaky) flaky {rep['mean_p_flaky_on_flaky']:.4g} / non-flaky {rep['mean_p_flaky_on_nonflaky']:.4g} | "
            f"<1e-4 {rep['share_below_1e-4']:.2f} | |adv| raw {summary['mean_adv_abs_before_norm']:.3g} -> "
            f"{summary['mean_adv_abs']:.3g} | grad rl {summary['mean_grad_norm_rl']} ce {summary['mean_grad_norm_ce']} | "
            f"{summary['seconds']:.0f}s")
        if best is None or rep["val_ce"] < best["val_ce"]:
            best = {**rep, "epoch": ep + 1, "collapsed": collapsed(rep)}
    best["fix_counts"] = bool(best["auprc"] > base_auprc and not best["collapsed"])
    result = {"variant": name, "options": opts, "length_baseline_val_auprc": base_auprc, "best_by_val_ce": best,
              "epochs": epochs_out, "steps": diag.steps, "n_train": len(items["train"]), "n_val": len(items["val"]),
              "train_prior": float(prior)}
    (OUT / f"{name}.json").write_text(json.dumps(result, indent=0) + "\n", encoding="utf-8")
    del model, opt
    torch.cuda.empty_cache()
    return result


def main(names):
    OUT.mkdir(parents=True, exist_ok=True)
    device = torch.device("cuda")
    splits = dev_splits()
    base = length_baseline_auprc(splits)
    log(f"dev fold: train {len(splits['train'])} / val {len(splits['val'])} "
        f"({sum(r['label_binary'] for r in splits['val'])} flaky); length-only val AUPRC {base:.3f}")
    start, summary = time.perf_counter(), {}
    path = OUT / "summary.json"
    if path.exists():                               # a later invocation continues the same time box
        summary = json.loads(path.read_text(encoding="utf-8"))
    before = summary.get("_hours_used", 0.0)
    for name in names:
        used = before + (time.perf_counter() - start) / 3600
        if used >= BUDGET_HOURS:
            log(f"budget of {BUDGET_HOURS} GPU-hours reached ({used:.2f} h); {name} not started")
            summary.setdefault("_not_started", []).append(name)
            continue
        r = run_variant(name, VARIANTS[name], splits, base, device)
        summary[name] = {"best_by_val_ce": r["best_by_val_ce"], "epochs": [
            {k: e[k] for k in ("epoch", "auprc", "val_ce", "mean_p_flaky_on_flaky", "mean_p_flaky_on_nonflaky",
                               "share_below_1e-4", "collapsed", "mean_adv_abs_before_norm", "mean_adv_abs",
                               "mean_grad_norm_rl", "mean_grad_norm_ce", "seconds")} for e in r["epochs"]]}
        summary["length_baseline_val_auprc"] = base
        summary["_hours_used"] = before + (time.perf_counter() - start) / 3600
        path.write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
        log(f"[{name}] best epoch {r['best_by_val_ce']['epoch']}: fix counts = {r['best_by_val_ce']['fix_counts']}")


if __name__ == "__main__":
    main(sys.argv[1:] or list(VARIANTS))
