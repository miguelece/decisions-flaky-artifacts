"""CodeBERT baseline for binary flaky-test classification.

`microsoft/codebert-base` with a sequence-classification head, cross-entropy with sklearn-style
"balanced" class weights, AdamW, early stopping on validation loss (the same weighted criterion, as in
FlakyLens's own training loop), best epoch restored.

`loss="focal"` uses FlakyLens's focal loss (gamma 2, alpha = the balanced class weights,
`Bert_train_per_project.py:119-136`). With `num_labels=6` the labels are FlakeBench categories and
P(flaky) = 1 - P(non-flaky), as FlakyLens's 6-way model would be used for detection.
"""
import copy
import time

import numpy as np
import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from src.data.inputs import require_model_inputs

MODEL_ID = "microsoft/codebert-base"
# The Hub's `main` at the time of every run (project decision, 2026-11-11, at A30's checkpoint: pin it). The local cache's
# `refs/main` points here; its other snapshot (`refs/pr/9`, safetensors only) is never read.
MODEL_REVISION = "3b0952feddeffad0063f274080e3c23d75e7eb39"
MAX_LEN = 512


def encode(tok, codes):
    codes = require_model_inputs(codes)
    enc = tok(codes, truncation=True, max_length=MAX_LEN)
    full = tok(codes, add_special_tokens=False)["input_ids"]
    truncated = [len(f) > MAX_LEN - 2 for f in full]
    return enc["input_ids"], truncated


def _batches(ids, y, batch_size, pad_id, shuffle, rng):
    order = rng.permutation(len(ids)) if shuffle else np.arange(len(ids))
    for s in range(0, len(ids), batch_size):
        idx = order[s:s + batch_size]
        L = max(len(ids[i]) for i in idx)
        x = torch.full((len(idx), L), pad_id, dtype=torch.long)
        att = torch.zeros((len(idx), L), dtype=torch.long)
        for r, i in enumerate(idx):
            x[r, :len(ids[i])] = torch.tensor(ids[i])
            att[r, :len(ids[i])] = 1
        yield idx, x, att, torch.as_tensor(np.asarray(y)[idx], dtype=torch.long)


@torch.no_grad()
def predict_logits(model, ids, pad_id, device, batch_size=32):
    model.eval()
    out = None
    for idx, x, att, _ in _batches(ids, np.zeros(len(ids)), batch_size, pad_id, False, None):
        with torch.autocast("cuda", dtype=torch.bfloat16):
            logits = model(input_ids=x.to(device), attention_mask=att.to(device)).logits
        if out is None:
            out = np.zeros((len(ids), logits.shape[-1]), dtype=np.float32)
        out[idx] = logits.float().cpu().numpy()
    return out


class FocalLoss(torch.nn.Module):
    """FlakyLens's focal loss: (1 - p_t)^gamma * weighted CE, averaged over the batch."""

    def __init__(self, alpha, gamma=2.0):
        super().__init__()
        self.alpha, self.gamma = alpha, gamma

    def forward(self, logits, target):
        ce = torch.nn.functional.cross_entropy(logits, target, reduction="none", weight=self.alpha)
        pt = torch.exp(-ce)
        return ((1 - pt) ** self.gamma * ce).mean()


def loss_weights(y_train, num_labels, weighted):
    """Per-class loss weights: sklearn-style "balanced" (n / (K * count)) or all ones (unweighted CE)."""
    if not weighted:
        return torch.ones(num_labels, dtype=torch.float32)
    counts = np.bincount(np.asarray(y_train), minlength=num_labels)
    return torch.tensor(len(y_train) / (num_labels * counts), dtype=torch.float32)


def train(train_codes, y_train, val_codes, y_val, device, lr=1e-5, epochs=5, batch_size=8,
          patience=2, seed=42, log=print, loss="ce", num_labels=2, weighted=True, label_smoothing=0.0):
    """`weighted=False` trains with plain (unweighted) cross-entropy, the project's CE reference; early
    stopping then uses the same unweighted loss on validation. `label_smoothing` (cross-entropy only, e.g.
    0.1 for the label-smoothing variant) smooths the targets in training and in the early-stopping loss."""
    if loss == "focal" and label_smoothing:
        raise ValueError("label smoothing applies to cross-entropy only")
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    tok = AutoTokenizer.from_pretrained(MODEL_ID, revision=MODEL_REVISION)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL_ID, revision=MODEL_REVISION,
                                                               num_labels=num_labels).to(device)
    tr_ids, _ = encode(tok, train_codes)
    va_ids, _ = encode(tok, val_codes)
    y_train = np.asarray(y_train)
    weights = loss_weights(y_train, num_labels, weighted).to(device)
    loss_name = loss
    loss_fn = (FocalLoss(weights) if loss_name == "focal"
               else torch.nn.CrossEntropyLoss(weight=weights, label_smoothing=label_smoothing))
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=0.01)
    best = {"val_loss": float("inf"), "epoch": -1, "state": None}
    history, bad = [], 0
    for ep in range(epochs):
        model.train()
        t0, tot, n = time.perf_counter(), 0.0, 0
        for _, x, att, yb in _batches(tr_ids, y_train, batch_size, tok.pad_token_id, True, rng):
            with torch.autocast("cuda", dtype=torch.bfloat16):
                logits = model(input_ids=x.to(device), attention_mask=att.to(device)).logits
            loss = loss_fn(logits.float(), yb.to(device))
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step(); opt.zero_grad(set_to_none=True)
            tot += loss.item() * len(yb); n += len(yb)
        val_logits = predict_logits(model, va_ids, tok.pad_token_id, device)
        val_loss = float(loss_fn(torch.tensor(val_logits, device=device), torch.as_tensor(y_val, device=device)).item())
        history.append({"epoch": ep + 1, "train_loss": tot / n, "val_loss": val_loss, "seconds": time.perf_counter() - t0})
        log(f"[codebert/{loss_name}/{num_labels}] epoch {ep + 1}: train {tot / n:.4f} | val {val_loss:.4f} | {history[-1]['seconds']:.0f}s")
        if val_loss < best["val_loss"]:
            best = {"val_loss": val_loss, "epoch": ep + 1,
                    "state": {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}}
            bad = 0
        else:
            bad += 1
            if bad >= patience:
                log(f"[codebert] early stop after epoch {ep + 1}")
                break
    model.load_state_dict(best["state"])
    return model, tok, {"best_epoch": best["epoch"], "best_val_loss": best["val_loss"], "history": history,
                        "class_weights": weights.tolist(), "weighted": weighted, "loss": loss_name,
                        "num_labels": num_labels}
