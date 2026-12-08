"""Pilot run on the one pilot fold, one seed. Binary task only.

    python scripts/pilot.py codebert
    python scripts/pilot.py laya512 | laya1024 | laya8192
    Research variants (outputs under predictions/research, results/research):
    python scripts/pilot.py codebert_focal | codebert6_focal | laya512_weighted | laya512_logitadj

Saves val and test logits plus predictions/pilot/<model>.jsonl
({test_id, label, prob_flaky, truncated}; Laya adds prob_flaky_raw), and results/pilot/<model>_train.json.
Metrics and reliability diagrams come from scripts/pilot_report.py. No hyperparameter tuning.
"""
import json
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("USE_TF", "0")
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import torch

from src.calibration.temperature import p_flaky
from src.data.datasets import read_jsonl
from src.data.inputs import model_input

SEED = 42
PILOT = "data/processed/pilot"
LAYA = {"laya512": (512, 192), "laya1024": (1024, 256), "laya8192": (8192, 256)}
LAYA_EPOCHS = 3
LAYA_MICRO_BATCH, LAYA_GRAD_ACCUM = 4, 4          # Laya's training configuration
# Padded tokens per forward pass. Only binds at 8192: a shuffled batch of very long tests ran the
# 12 GB card out of memory (surfacing as "CUDA driver error: device not ready" under WSL).
LAYA_MAX_TOKENS = 8192


CATEGORIES = ["non-flaky", "async wait", "concurrency", "time", "unordered collections", "test order dependency"]
VARIANTS = {
    "codebert": {"kind": "codebert", "loss": "ce", "num_labels": 2},
    "codebert_focal": {"kind": "codebert", "loss": "focal", "num_labels": 2},     # FlakyLens loss, binary
    "codebert6_focal": {"kind": "codebert", "loss": "focal", "num_labels": 6},    # FlakyLens loss + 6-way task
    "laya512": {"kind": "laya", "setting": "laya512"},
    "laya1024": {"kind": "laya", "setting": "laya1024"},
    "laya8192": {"kind": "laya", "setting": "laya8192"},
    "laya512_weighted": {"kind": "laya", "setting": "laya512", "weighted": True},  # balanced class weights
    "laya512_logitadj": {"kind": "laya", "setting": "laya512", "logitadj": True},  # Menon et al. 2021, tau=1
    # diagnostic: weighted, REINFORCE term off (does cross-entropy alone fit the flaky class?)
    "laya512_ceonly_weighted": {"kind": "laya", "setting": "laya512", "weighted": True, "rl_weight": 0.0},
}
BASE = {"codebert", "laya512", "laya1024", "laya8192"}


def log(msg):
    print(time.strftime("%H:%M:%S"), msg, flush=True)


def _binary_logits(z):
    """6-way logits (index 0 = non-flaky) -> 2-column [non-flaky, flaky] with the same P(flaky)."""
    if z.shape[1] == 2:
        return z
    m = z[:, 1:].max(axis=1, keepdims=True)
    flaky = m[:, 0] + np.log(np.exp(z[:, 1:] - m).sum(axis=1))
    return np.stack([z[:, 0], flaky], axis=1)


def run_codebert(train, val, test, device, loss="ce", num_labels=2):
    from src.models import codebert as C
    lab = (lambda r: CATEGORIES.index(r["category"])) if num_labels == 6 else (lambda r: r["label_binary"])
    model, tok, info = C.train([model_input(r) for r in train], [lab(r) for r in train],
                               [model_input(r) for r in val], [lab(r) for r in val], device, log=log,
                               loss=loss, num_labels=num_labels)
    out = {}
    for name, rows in (("val", val), ("test", test)):
        ids, trunc = C.encode(tok, [model_input(r) for r in rows])
        out[name] = (_binary_logits(C.predict_logits(model, ids, tok.pad_token_id, device)), trunc)
    info.update(lr=1e-5, batch_size=8, max_epochs=5, patience=2,
                loss_desc=("focal (gamma 2, balanced alpha)" if loss == "focal" else "cross-entropy") + ", balanced class weights",
                effective_train_prior=0.5)   # balanced weights train as if both classes were equally frequent
    return out, info, None


def run_laya(name, train, val, test, device, setting=None, weighted=False, logitadj=False, rl_weight=1.0):
    from src.models import laya_rlcd as L
    max_len, head_max_len = LAYA[setting or name]
    pi = float(np.mean([r["label_binary"] for r in train]))
    class_weights = [1 / (2 * (1 - pi)), 1 / (2 * pi)] if weighted else None
    logit_offset = [float(np.log(1 - pi)), float(np.log(pi))] if logitadj else None
    off = torch.tensor(logit_offset) if logitadj else torch.zeros(2)
    model_dir = L.laya_model_dir()
    tok, cfg = L.load_tokenizer_and_cfg(model_dir, max_len, head_max_len)
    shipped_t = cfg["temperature_by_options"].get("noul:2", cfg["temperature"][2])
    items = {k: [L.build_item(tok, cfg, model_input(r), r["label_binary"]) for r in rows]
             for k, rows in (("train", train), ("val", val), ("test", test))}
    torch.manual_seed(SEED)
    model = L.load_model(model_dir, cfg, device)
    n_micro = -(-len(items["train"]) // LAYA_MICRO_BATCH)
    opt, sched = L.make_optimizer(model, -(-n_micro // LAYA_GRAD_ACCUM) * LAYA_EPOCHS)
    y_val = torch.tensor([it["label"] for it in items["val"]])
    best = {"val_loss": float("inf"), "epoch": -1, "state": None}
    history = []
    for ep in range(LAYA_EPOCHS):
        sigma = L.sigma_for_epoch(ep, LAYA_EPOCHS)
        t0 = time.perf_counter()
        loss, _ = L.train_epoch(model, items["train"], opt, sched, tok.pad_token_id, device, sigma,
                                LAYA_MICRO_BATCH, LAYA_GRAD_ACCUM, seed=SEED + ep, log_every=250,
                                max_tokens=LAYA_MAX_TOKENS, class_weights=class_weights, logit_offset=logit_offset,
                                rl_weight=rl_weight)
        val_logits = L.predict_logits(model, items["val"], tok.pad_token_id, device) + off
        val_loss = float(torch.nn.functional.cross_entropy(val_logits, y_val))
        fit = [it for it in items["train"] if it["label"] == 1] + [it for it in items["train"] if it["label"] == 0][:400]
        fz = L.predict_logits(model, fit, tok.pad_token_id, device) + off
        fp = torch.softmax(fz, -1)[:, 1]
        fy = torch.tensor([it["label"] for it in fit]).bool()
        train_fit = {"mean_p_train_flaky": float(fp[fy].mean()), "mean_p_train_nonflaky": float(fp[~fy].mean())}
        log(f"[{name}] train fit: mean P(flaky) on train flaky {train_fit['mean_p_train_flaky']:.4f} / non-flaky {train_fit['mean_p_train_nonflaky']:.4f}")
        history.append({"epoch": ep + 1, "train_loss": loss, "val_ce": val_loss, "sigma": sigma,
                        "seconds": time.perf_counter() - t0, "peak_GiB": torch.cuda.max_memory_allocated() / 2**30, **train_fit})
        log(f"[{name}] epoch {ep + 1}: train {loss:.4f} | val CE {val_loss:.4f} | {history[-1]['seconds']:.0f}s")
        if val_loss < best["val_loss"]:
            best = {"val_loss": val_loss, "epoch": ep + 1,
                    "state": {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}}
    model.load_state_dict(best["state"])
    out = {k: (L.predict_logits(model, items[k], tok.pad_token_id, device).numpy(),
               [it["truncated"] for it in items[k]]) for k in ("val", "test")}
    info = {"best_epoch": best["epoch"], "best_val_ce": best["val_loss"], "history": history,
            "max_len": max_len, "head_max_len": head_max_len, "micro_batch": LAYA_MICRO_BATCH,
            "grad_accum": LAYA_GRAD_ACCUM, "max_tokens_per_pass": LAYA_MAX_TOKENS, "max_epochs": LAYA_EPOCHS,
            "class_weights": class_weights, "logit_offset": logit_offset, "train_prior": pi, "rl_weight": rl_weight,
            "effective_train_prior": 0.5 if weighted else None,
            "selection": "lowest validation cross-entropy (unweighted; prior-adjusted logits for logitadj)",
            "shipped_noul_temperature": shipped_t}
    return out, info, shipped_t


def main(name):
    device = torch.device("cuda")
    train, val, test = (read_jsonl(f"{PILOT}/flakebench_{s}.jsonl") for s in ("train", "val", "test"))
    log(f"[{name}] train {len(train)} / val {len(val)} / test {len(test)}")
    t0 = time.perf_counter()
    v = VARIANTS[name]
    if v["kind"] == "codebert":
        out, info, shipped_t = run_codebert(train, val, test, device, v["loss"], v["num_labels"])
    else:
        out, info, shipped_t = run_laya(name, train, val, test, device, v["setting"],
                                        v.get("weighted", False), v.get("logitadj", False), v.get("rl_weight", 1.0))
    info.update(model=name, seed=SEED, wall_seconds=time.perf_counter() - t0,
                peak_GiB=torch.cuda.max_memory_allocated() / 2**30, torch=torch.__version__)

    sub = "pilot" if name in BASE else "research"
    PD, RD = Path("predictions") / sub, Path("results") / sub
    PD.mkdir(parents=True, exist_ok=True)
    RD.mkdir(parents=True, exist_ok=True)
    for split, rows in (("val", val), ("test", test)):
        logits, trunc = out[split]
        np.save(PD / f"{name}_{split}_logits.npy", logits)
        p_raw = p_flaky(logits, 1.0)
        p_ship = p_flaky(logits, shipped_t) if shipped_t else p_raw
        suffix = "" if split == "test" else "_val"
        with open(PD / f"{name}{suffix}.jsonl", "w") as f:
            for r, pr, ps, tr in zip(rows, p_raw, p_ship, trunc):
                rec = {"test_id": r["test_id"], "label": r["label_binary"], "prob_flaky": float(ps),
                       "truncated": bool(tr)}
                if shipped_t:
                    rec["prob_flaky_raw"] = float(pr)
                f.write(json.dumps(rec) + "\n")
    (RD / f"{name}_train.json").write_text(json.dumps(info, indent=1))
    log(f"[{name}] done in {info['wall_seconds'] / 60:.1f} min, best epoch {info['best_epoch']}, peak {info['peak_GiB']:.2f} GiB")


if __name__ == "__main__":
    main(sys.argv[1])
