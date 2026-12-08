"""The root-cause analysis: the category rule, the agreement statistics, the verdict rule and the saved output."""
import csv
import importlib.util
import json
from collections import Counter
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("root_cause", ROOT / "scripts" / "root_cause.py")
root_cause = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(root_cause)
OUT = ROOT / "results/root_cause"


def test_rule_is_the_fixed_one():
    for c in ("OD", "OD-Vic", "OD-Brit"):
        assert root_cause.category_group({c}) == root_cause.OUTSIDE
    assert root_cause.category_group({"NIO"}) == root_cause.INSIDE
    assert root_cause.category_group({"ID"}) == root_cause.ID
    for left_out in ({"NOD"}, {"UD"}, {"NDOD"}, {"NDOI"}, set(), {"NIO", "OD-Vic"}, {"OD", "OD-Vic"}):
        assert root_cause.category_group(left_out) is None, left_out


def test_kappa_and_weights():
    a, b = np.array([1, 1, 0, 0], bool), np.array([1, 0, 0, 0], bool)
    po, k = root_cause.kappa(a, b)
    assert po == pytest.approx(0.75) and k == pytest.approx(0.5)      # pe = .5 * .25 + .5 * .75 = .5
    assert root_cause.kappa(a, a)[1] == pytest.approx(1.0)
    w = np.array([2, 1, 3, 1])                                          # weights equal repetition
    rep = np.repeat(np.arange(4), w)
    assert root_cause.weighted_kappa(a, b, w) == pytest.approx(root_cause.kappa(a[rep], b[rep]))


def test_group_means_follow_the_weights():
    x = np.array([1.0, 0.0, 0.5, 0.5])
    mask = np.array([1.0, 1.0, 0.0, 0.0])
    W = np.array([[1, 1, 1, 1], [3, 1, 0, 0], [0, 0, 1, 1]], float)
    m = root_cause.group_means(x, mask, W)
    assert m[0] == pytest.approx(0.5) and m[1] == pytest.approx(0.75) and np.isnan(m[2])


def test_verdict_needs_interval_every_seed_and_holm():
    lower = {"difference": {"point": -0.1, "lo": -0.2, "hi": -0.01}, "k": 3, "n_seeds": 3, "holm": 0.01}
    assert root_cause.verdict(lower) == "lower"
    assert root_cause.verdict({**lower, "difference": {"point": 0.1, "lo": 0.01, "hi": 0.2}}) == "higher"
    assert root_cause.verdict({**lower, "k": 2}) == "not shown"
    assert root_cause.verdict({**lower, "holm": 0.2}) == "not shown"
    assert root_cause.verdict({**lower, "difference": {"point": -0.1, "lo": -0.2, "hi": 0.01}}) == "not shown"
    assert root_cause.verdict({**lower, "k": None, "n_seeds": 1}) == "lower"   # a hosted model's one interval decides


def _saved():
    if not (OUT / "root_cause.json").exists():
        pytest.skip("root-cause analysis not run")
    with open(OUT / "groups.csv", encoding="utf-8", newline="") as f:
        return json.loads((OUT / "root_cause.json").read_text(encoding="utf-8")), list(csv.DictReader(f))


def test_saved_groups_reproduce_the_summary():
    r, rows = _saved()
    assert len(rows) == r["pool"]["eligible"] == 3041 and len({x["test_id"] for x in rows}) == 3041
    for x in rows:                                                      # each row's group is the rule's
        cats = {c for c in x["categories"].split(";") if c}
        assert x["category_group"] == (root_cause.category_group(cats) or "")
    g = Counter(x["category_group"] or "(left out)" for x in rows)
    assert g == Counter(r["groups"])
    b = [x for x in rows if x["category_group"] in (root_cause.OUTSIDE, root_cause.INSIDE)]
    po, k = root_cause.kappa([x["regex"] == root_cause.NOT_VISIBLE for x in b],
                             [x["category_group"] == root_cause.OUTSIDE for x in b])
    assert r["agreement"]["n"] == len(b)
    assert r["agreement"]["agreement"]["point"] == pytest.approx(po) and r["agreement"]["kappa"]["point"] == pytest.approx(k)
    assert sum(int(x["flakyfix"]) for x in rows) == r["flakyfix"]["in_pool"]
    t = r["tables"]["pool_category"]
    assert (t["n_a"], t["n_b"]) == (g[root_cause.OUTSIDE], g[root_cause.INSIDE])

