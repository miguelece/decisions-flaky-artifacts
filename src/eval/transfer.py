"""The FlakeBench <-> ReproFlake category mapping approved (2026-10-29;
`results/category_transfer/mapping.md`), and a model's scores carried onto it.

Three mapped classes on both sides: ID (unordered collections), OD (test order dependency), TD (async wait and
concurrency, the one many-to-one merge). FlakeBench's time, ReproFlake's NIO and FlakeBench's non-flaky class map to
nothing. The "without_concurrency" variant (the sensitivity) maps FlakeBench's concurrency to nothing too.

A model's logits over its own (source) labels become logits over the mapped classes by log-sum-exp within each class.
Their softmax is the source probabilities restricted to the mapped source labels, merged classes summed, and
renormalized. BCTS is fitted on these mapped logits.
"""
import numpy as np
from scipy.special import logsumexp

MAPPED = ["ID", "OD", "TD"]
_FLAKEBENCH = {"unordered collections": "ID", "test order dependency": "OD", "async wait": "TD", "concurrency": "TD"}
_REPROFLAKE = {"ID": "ID", "OD": "OD", "TD": "TD"}
VARIANTS = ("main", "without_concurrency")


def mapping(dataset, variant="main"):
    """{category: mapped class} for `dataset`'s categories that map to one; every other category maps to nothing."""
    if variant not in VARIANTS:
        raise ValueError(f"unknown variant {variant!r}")
    if dataset == "flakebench":
        m = dict(_FLAKEBENCH)
        if variant == "without_concurrency":
            del m["concurrency"]
        return m
    if dataset == "reproflake":
        return dict(_REPROFLAKE)
    raise ValueError(f"no category mapping for {dataset!r}")


def mapped_label(category, dataset, variant="main"):
    """The mapped class index of a test's category, or None when the category is left out."""
    c = mapping(dataset, variant).get(category)
    return None if c is None else MAPPED.index(c)


def mapped_logits(logits, labels, dataset, variant="main"):
    """(n, 3) logits over MAPPED from (n, len(labels)) logits over a `dataset` model's own label order."""
    z = np.asarray(logits, dtype=float)
    m = mapping(dataset, variant)
    cols = [[j for j, lab in enumerate(labels) if m.get(lab) == c] for c in MAPPED]
    if any(not c for c in cols):
        raise ValueError(f"a mapped class has no {dataset} label: {dict(zip(MAPPED, cols))}")
    return np.stack([logsumexp(z[:, c], axis=1) for c in cols], axis=1)


def source_question_label(category, target):
    """The source model's label that a `target` test's category stands for in its transfer record. Kev's record
    needs one of the question's own labels; the category transfer's scoring reads the target category, never this label."""
    c = mapped_label(category, target)
    if c is None:
        return None
    source = {"reproflake": "flakebench", "flakebench": "reproflake"}[target]
    return next(lab for lab, cls in mapping(source).items() if cls == MAPPED[c])
