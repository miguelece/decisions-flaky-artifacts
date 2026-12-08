"""Prevalence resampler for the prevalence experiment (calibration as a function of flaky share).

For each FlakeBench test fold and target flaky share, `N_DRAWS` bootstrap test sets that sample flaky and
non-flaky tests separately, with replacement. Each draw has the fold's own test count `n`, with
round(share * n) flaky tests, so the realized share is exact up to rounding and every share is scored on
sets of one size. Each (fold, share, draw) has its own seed, so any draw can be regenerated alone.

Draws are stored as indices into the fold's sorted test ids (`ids_of` turns them back into id lists), never
as copies of the data.
"""
import hashlib
from pathlib import Path

import numpy as np

SHARES = (0.015, 0.03, 0.046, 0.10, 0.50, 0.85)
N_DRAWS = 200
SEED = 20261013
RESAMPLE_DIR = Path("data/processed/resamples")


def draw_seed(fold, share, draw, seed=SEED):
    """Seed of one draw: a function of (fold, share in 0.1-percentage-point units, draw) only."""
    return np.random.SeedSequence([seed, int(fold), int(round(share * 1000)), int(draw)])


def draw_one(flaky_idx, nonflaky_idx, n, share, fold, draw, seed=SEED):
    """One bootstrap test set: indices, flaky ones first, each class sampled with replacement."""
    n_flaky = int(round(share * n))
    rng = np.random.default_rng(draw_seed(fold, share, draw, seed))
    return np.concatenate([rng.choice(flaky_idx, n_flaky, replace=True),
                           rng.choice(nonflaky_idx, n - n_flaky, replace=True)])


def resample_fold(test_ids, labels, fold, shares=SHARES, n_draws=N_DRAWS, size=None, seed=SEED):
    """Draws for one test fold. `labels`: test_id -> 0/1. Returns (sorted ids, int array [shares, draws, n])."""
    ids = sorted(test_ids)
    y = np.array([labels[t] for t in ids])
    flaky_idx, nonflaky_idx = np.where(y == 1)[0], np.where(y == 0)[0]
    if not len(flaky_idx) or not len(nonflaky_idx):
        raise ValueError(f"fold {fold} lacks one class")
    n = size or len(ids)
    dtype = np.int16 if len(ids) < 2 ** 15 else np.int32
    draws = np.empty((len(shares), n_draws, n), dtype=dtype)
    for i, share in enumerate(shares):
        for d in range(n_draws):
            draws[i, d] = draw_one(flaky_idx, nonflaky_idx, n, share, fold, d, seed)
    return ids, draws


def ids_of(ids, draw):
    """The test ids (with repeats) of one draw."""
    return [ids[i] for i in draw]


def content_digest(folds):
    """SHA-256 over the ids and draws in fold order. Stable across saves, unlike the .npz bytes (zip
    entries carry the write time)."""
    h = hashlib.sha256()
    for k in sorted(folds):
        ids, draws = folds[k]
        h.update("\n".join(ids).encode("utf-8"))
        h.update(np.ascontiguousarray(draws, dtype=np.int32).tobytes())
    return h.hexdigest()


def save(path, folds, shares=SHARES, seed=SEED):
    """`folds`: {fold: (ids, draws)} -> one compressed .npz; returns `content_digest(folds)`."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    arrays = {"shares": np.array(shares), "seed": np.array(seed)}
    for k, (ids, draws) in folds.items():
        arrays[f"ids_{k}"] = np.array(ids)
        arrays[f"draws_{k}"] = draws
    with open(path, "wb") as f:
        np.savez_compressed(f, **arrays)
    return content_digest(folds)


def load(path):
    """Inverse of `save`: (shares, {fold: (ids, draws)})."""
    z = np.load(path)
    folds = {int(k[4:]): (z[k].tolist(), z[f"draws_{k[4:]}"]) for k in z.files if k.startswith("ids_")}
    return tuple(z["shares"].tolist()), folds


def balanced_subsample(records, fold, seed, base_seed=SEED):
    """Balanced training for the prevalence experiment: every flaky training record plus as many non-flaky ones drawn without
    replacement, in the input order. The draw depends on (fold, training seed) only, so a seed's spread includes
    the subsample; validation and test stay at the natural mix."""
    y = np.array([r["label_binary"] for r in records])
    flaky, nonflaky = np.where(y == 1)[0], np.where(y == 0)[0]
    if not len(flaky) or len(nonflaky) < len(flaky):
        raise ValueError(f"fold {fold}: cannot balance {len(flaky)} flaky against {len(nonflaky)} non-flaky")
    rng = np.random.default_rng(np.random.SeedSequence([base_seed, 5, int(fold), int(seed)]))
    keep = np.sort(np.concatenate([flaky, rng.choice(nonflaky, len(flaky), replace=False)]))
    return [records[i] for i in keep]
