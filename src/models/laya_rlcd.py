"""Laya fine-tuning on hard 0/1 flaky labels with the RLCD + cross-entropy recipe.

Adapted from laya@2e4d9c8 notebooks/laya_finetune_typed_decisions_mps.py (single device) and the
2xT4 notebook's train_ddp.py. Differences from upstream:
  * targets are one-hot [1-y, y] instead of teacher distributions;
  * bf16 autocast without a GradScaler (Blackwell supports bf16; upstream T4 path uses fp16);
  * optional LoRA on the encoder, for when the full fine-tune does not fit in memory;
  * probabilities are read from raw logits (no shipped temperatures, no 4-decimal rounding).
"""
import json
import math
import os
import random
import time
from pathlib import Path

os.environ.setdefault("USE_TF", "0")

import torch
from huggingface_hub import snapshot_download
from safetensors.torch import load_file
from transformers import AutoTokenizer

from laya.agent import _fix_tokenizer_config
from laya.common import QTYPES, build_model, build_sequence, proper_reward

from src.data.inputs import require_model_inputs

LAYA_ID = "convaiinnovations/laya"
LAYA_REVISION = "7b928d828b7b0e022f929d9bd2e44165aa270148"
FLAKY_QUESTION = {"t": "noul", "ins": "Is this test flaky?", "crit": {}}

# Upstream recipe constants (train_ddp.py)
GROUP_SIZE = 4
W_SPH = 0.75
W_RPS = 1.0
SIGMA_START, SIGMA_END = 0.4, 0.1
LR_ENCODER, LR_HEAD = 2.5e-5, 1.0e-4


def laya_model_dir():
    d = snapshot_download(LAYA_ID, revision=LAYA_REVISION,
                          ignore_patterns=["multilingual/*", "typed-decisions/*", "assets/*", "eval/*.png"])
    _fix_tokenizer_config(d)
    return d


def load_tokenizer_and_cfg(model_dir, max_len=512, head_max_len=192):
    tok = AutoTokenizer.from_pretrained(os.path.join(model_dir, "tokenizer"))
    with open(os.path.join(model_dir, "rl_agent_config.json")) as f:
        cfg = json.load(f)
    cfg.update({"max_len": max_len, "head_max_len": head_max_len})
    return tok, cfg


def build_item(tok, cfg, code, y, question=FLAKY_QUESTION):
    """One (state, Noul question) training item with a one-hot target."""
    require_model_inputs([code])
    ids, markers, trunc = build_sequence(tok, code, question, cfg["max_len"], cfg["head_max_len"],
                                         return_truncation_stats=True)
    assert len(markers) == 2, "Noul question lost an option marker"
    return {"ids": ids, "markers": markers, "qtype": QTYPES["noul"],
            "target": [1.0 - y, float(y)], "label": int(y), "truncated": trunc["truncated"]}


def choice_question(instructions, criteria):
    """A Laya Choice question; option index i is the i-th key of `criteria` (dict order)."""
    return {"t": "choice", "ins": instructions, "crit": dict(criteria)}


def build_choice_item(tok, cfg, code, label, question):
    """One (state, Choice question) item with a one-hot target over the question's options."""
    require_model_inputs([code])
    ids, markers, stats, trunc = build_sequence(tok, code, question, cfg["max_len"], cfg["head_max_len"],
                                                return_stats=True, return_truncation_stats=True)
    k = len(question["crit"])
    assert len(markers) == k and stats["options_distinct"] == k, "Choice question lost an option"
    target = [0.0] * k
    target[label] = 1.0
    return {"ids": ids, "markers": markers, "qtype": QTYPES["choice"], "target": target, "label": int(label),
            "truncated": trunc["truncated"]}


def collate(items, pad_id):
    n, L = len(items), max(len(it["ids"]) for it in items)
    kmax = max(len(it["markers"]) for it in items)
    ids = torch.full((n, L), pad_id, dtype=torch.long)
    att = torch.zeros((n, L), dtype=torch.long)
    mpos = torch.zeros((n, kmax), dtype=torch.long)
    mmask = torch.zeros((n, kmax), dtype=torch.bool)
    target = torch.zeros((n, kmax), dtype=torch.float32)
    for i, it in enumerate(items):
        ids[i, :len(it["ids"])] = torch.tensor(it["ids"])
        att[i, :len(it["ids"])] = 1
        k = len(it["markers"])
        mpos[i, :k] = torch.tensor(it["markers"])
        mmask[i, :k] = True
        target[i, :k] = torch.tensor(it["target"])
    qtype = torch.tensor([it["qtype"] for it in items])
    return ids, att, mpos, mmask, target, qtype


def load_model(model_dir, cfg, device, lora_rank=0, grad_checkpointing=True):
    model = build_model(cfg, encoder_dir=os.path.join(model_dir, "encoder"))
    model.load_state_dict(load_file(os.path.join(model_dir, "model.safetensors")), strict=True)
    model.float()
    if grad_checkpointing:
        model.encoder.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
        model.head_checkpointing = True
    if lora_rank:
        from peft import LoraConfig, get_peft_model
        lcfg = LoraConfig(r=lora_rank, lora_alpha=2 * lora_rank, lora_dropout=0.05,
                          target_modules=["Wqkv", "Wo"])  # ModernBERT attention projections
        model.encoder = get_peft_model(model.encoder, lcfg)
    return model.to(device)


def make_optimizer(model, total_updates):
    enc = [p for n, p in model.named_parameters() if n.startswith("encoder.") and p.requires_grad]
    head = [p for n, p in model.named_parameters() if not n.startswith("encoder.") and p.requires_grad]
    opt = torch.optim.AdamW([{"params": enc, "lr": LR_ENCODER}, {"params": head, "lr": LR_HEAD}],
                            weight_decay=0.01)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=max(1, total_updates), eta_min=1e-6)
    return opt, sched


def rlcd_loss(model, batch, sigma, device, class_weights=None, logit_offset=None, rl_weight=1.0):
    """Upstream loss: REINFORCE over noisy logits rewarded by proper scores + full-weight CE.

    Research options (both None = upstream):
      class_weights: per-class weights [w_nonflaky, w_flaky]; each item's RL and CE terms are scaled by
        its class weight (unnormalized mean, so all-negative micro-batches are still down-weighted).
      logit_offset: added to the option logits inside the loss only (logit adjustment, Menon et al. 2021,
        offset = tau * log prior). Raw logits then estimate balanced scores; raw + offset the prior-calibrated ones.
      rl_weight: scales the REINFORCE term (0 = cross-entropy only; a diagnostic).
    """
    loss_rl, loss_ce, act, _ = rlcd_terms(model, batch, sigma, device, class_weights=class_weights,
                                          logit_offset=logit_offset, rl_weight=rl_weight)
    return loss_rl, loss_ce, act


def rlcd_terms(model, batch, sigma, device, class_weights=None, logit_offset=None, rl_weight=1.0,
               adv_norm="global", rl_class_weights=None):
    """`rlcd_loss` plus the RLCD diagnosis options and per-batch diagnostics. Defaults reproduce the upstream recipe.

      adv_norm: "global" (upstream: group-centred advantage divided by its std over the whole micro-batch),
        "none" (group-centred only, so the update shrinks as the reward flattens), or "item" (divided by each
        item's own std over its GROUP_SIZE samples, floored at 1e-2).
      rl_class_weights: per-class weights on the REINFORCE term only (CE stays as `class_weights` sets it).
    Returns (loss_rl, loss_ce, act, stats) with reward mean/variance, advantage size before and after
    normalization, and the batch's mean P(true option) by class.
    """
    ids, att, mpos, mask, target, qtype = (t.to(device) for t in batch)
    with torch.autocast("cuda", dtype=torch.bfloat16):
        logits, act = model(ids, att, mpos, mask, qtype)
    logits = logits.float()
    if logit_offset is not None:
        logits = logits + torch.as_tensor(logit_offset, device=device, dtype=logits.dtype)[: logits.shape[-1]] * mask
    cls = target.argmax(-1)
    w = (torch.as_tensor(class_weights, device=device, dtype=logits.dtype)[cls]
         if class_weights is not None else torch.ones(logits.shape[0], device=device))
    w_rl = w * (torch.as_tensor(rl_class_weights, device=device, dtype=logits.dtype)[cls]
                if rl_class_weights is not None else 1.0)
    k = mask.sum(-1, keepdim=True).float()
    eps = torch.randn((GROUP_SIZE,) + logits.shape, device=device) * sigma * mask
    eps = (eps - eps.sum(-1, keepdim=True) / k) * mask
    z = logits.detach().unsqueeze(0) + eps
    q = torch.softmax(z.masked_fill(~mask, -1e4), -1)
    with torch.no_grad():
        r = proper_reward(q, target.unsqueeze(0), qtype, mask, w_sph=W_SPH, w_rps=W_RPS)
        centred = r - r.mean(0, keepdim=True)
        if adv_norm == "global":
            adv = centred / (centred.std() + 1e-6)
        elif adv_norm == "item":
            adv = centred / centred.std(0, keepdim=True).clamp_min(1e-2)
        elif adv_norm == "none":
            adv = centred
        else:
            raise ValueError(f"unknown adv_norm {adv_norm!r}")
        p = torch.softmax(logits.masked_fill(~mask, -1e4), -1)
        p_true = p.gather(-1, cls.unsqueeze(-1)).squeeze(-1)
        stats = {"reward_mean": float(r.mean()), "reward_var": float(r.var()),
                 "within_item_reward_std": float(r.std(0).mean()),
                 "adv_abs_before_norm": float(centred.abs().mean()), "adv_abs": float(adv.abs().mean()),
                 "p_true_flaky": float(p_true[cls == 1].mean()) if (cls == 1).any() else None,
                 "p_true_nonflaky": float(p_true[cls == 0].mean()) if (cls == 0).any() else None,
                 "n_flaky": int((cls == 1).sum())}
    logp = -(((z - logits.unsqueeze(0)) ** 2) * mask).sum(-1) / (2 * sigma ** 2)
    loss_rl = rl_weight * -(adv * logp * w_rl).mean()
    loss_ce = (-(target * torch.log_softmax(logits.masked_fill(~mask, -1e4), -1)).sum(-1) * w).mean()
    return loss_rl, loss_ce, act, stats


def sigma_for_epoch(epoch, epochs):
    return SIGMA_START + (SIGMA_END - SIGMA_START) * epoch / max(1, epochs - 1)


def _pieces(chunk, max_tokens):
    """Split a micro-batch so no forward pass exceeds `max_tokens` padded tokens (length-sorted)."""
    if not max_tokens or len(chunk) * max(len(it["ids"]) for it in chunk) <= max_tokens:
        return [chunk]
    chunk = sorted(chunk, key=lambda it: len(it["ids"]))
    pieces, cur = [], []
    for it in chunk:
        if cur and (len(cur) + 1) * len(it["ids"]) > max_tokens:
            pieces.append(cur); cur = []
        cur.append(it)
    return pieces + [cur]


def train_epoch(model, items, opt, sched, pad_id, device, sigma, micro_batch, grad_accum, seed,
                log_every=0, on_step=None, max_tokens=None, class_weights=None, logit_offset=None, rl_weight=1.0,
                adv_norm="global", rl_class_weights=None, on_stats=None):
    """One epoch. Returns (mean loss, list of per-micro-batch wall times).

    `max_tokens` caps padded tokens per forward pass: a micro-batch over it runs as smaller pieces
    whose gradients accumulate, weighted by piece size (the RLCD advantage is then normalized
    within each piece). Needed at long contexts on a 12 GB card.
    """
    model.train()
    items = list(items)
    random.Random(seed).shuffle(items)
    opt.zero_grad(set_to_none=True)
    total, n, times = 0.0, 0, []
    params = [p for p in model.parameters() if p.requires_grad]
    for start in range(0, len(items), micro_batch):
        t0 = time.perf_counter()
        chunk = items[start:start + micro_batch]
        loss_val = 0.0
        for piece in _pieces(chunk, max_tokens):
            w = len(piece) / len(chunk)
            loss_rl, loss_ce, act, stats = rlcd_terms(model, collate(piece, pad_id), sigma, device,
                                                      class_weights=class_weights, logit_offset=logit_offset,
                                                      rl_weight=rl_weight, adv_norm=adv_norm,
                                                      rl_class_weights=rl_class_weights)
            loss = w * (loss_rl + loss_ce) / grad_accum + 0.0 * act.sum()
            if on_stats and on_stats(n + 1, stats, loss_rl, loss_ce, params, w / grad_accum):
                pass    # on_stats accumulated this piece's gradients itself (per-term gradient norms)
            else:
                loss.backward()
            loss_val += loss.item()
        loss = torch.tensor(loss_val)
        n += 1
        if n % grad_accum == 0 or start + micro_batch >= len(items):
            torch.nn.utils.clip_grad_norm_(params, 1.0)
            opt.step()
            sched.step()
            opt.zero_grad(set_to_none=True)
        torch.cuda.synchronize()
        times.append(time.perf_counter() - t0)
        total += loss.item() * grad_accum
        if on_step:
            on_step(n)
        if log_every and n % log_every == 0:
            print(f"  step {n} | loss {loss.item() * grad_accum:.4f} (rl {loss_rl.item():.3f}, ce {loss_ce.item():.3f})",
                  flush=True)
    return total / max(1, n), times


def predict_batches(items, batch_size=16, max_tokens=None):
    """Index lists for prediction batches. Without `max_tokens`: consecutive runs of `batch_size`. With it:
    length-sorted batches of at most `batch_size` items and `max_tokens` padded tokens (one item minimum)."""
    if not max_tokens:
        return [list(range(s, min(s + batch_size, len(items)))) for s in range(0, len(items), batch_size)]
    order = sorted(range(len(items)), key=lambda i: len(items[i]["ids"]))
    batches, cur = [], []
    for i in order:
        if cur and (len(cur) == batch_size or (len(cur) + 1) * len(items[i]["ids"]) > max_tokens):
            batches.append(cur); cur = []
        cur.append(i)
    return batches + [cur] if cur else batches


@torch.no_grad()
def predict_logits(model, items, pad_id, device, batch_size=16, n_options=2, max_tokens=None):
    """Raw [n, n_options] logits in option order (Noul: false, true) and input order; no temperature,
    no rounding. `max_tokens` caps padded tokens per forward pass (needed at 8,192 tokens on a 12 GB card)."""
    model.eval()
    out = torch.empty(len(items), n_options)
    for idx in predict_batches(items, batch_size, max_tokens):
        ids, att, mpos, mask, _, qtype = collate([items[i] for i in idx], pad_id)
        with torch.autocast("cuda", dtype=torch.bfloat16):
            logits, _ = model(ids.to(device), att.to(device), mpos.to(device), mask.to(device), qtype.to(device))
        out[idx] = logits.float()[:, :n_options].cpu()
    return out
