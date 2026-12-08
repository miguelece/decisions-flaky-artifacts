"""Write-up A20: the blocked Jaccard scan against brute force, the threshold's edge, the fold-pair counts, letter-case
project sets, the cited group builders, and the saved report's consistency and wording."""
import csv
import importlib.util
import json
from itertools import combinations
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("near_duplicates", ROOT / "scripts" / "near_duplicates.py")
A20 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A20)


def _brute(sets, thr):
    out = []
    for i, j in combinations(range(len(sets)), 2):
        u = len(sets[i] | sets[j])
        jac = len(sets[i] & sets[j]) / u if u else 0.0
        if jac >= thr:
            out.append((i, j, jac))
    return out


def test_blocked_scan_matches_brute_force_across_block_edges():
    rng = np.random.default_rng(0)
    base = [frozenset(rng.choice(30, 12, replace=False).tolist()) for _ in range(6)]
    sets = []
    for s in base:                                   # each base set and two small edits of it
        sets += [s, s | {100}, frozenset(list(s)[1:])]
    sets.append(frozenset())
    for thr in (0.5, 0.8, 0.9):
        got = A20.similar_pairs(sets, thr, block=4)
        want = _brute(sets, thr)
        assert [(i, j) for i, j, _ in got] == [(i, j) for i, j, _ in want]
        assert np.allclose([x for *_, x in got], [x for *_, x in want])


def test_threshold_is_inclusive():
    a = frozenset(range(9))
    b = frozenset(range(10))                         # J = 9/10
    assert A20.similar_pairs([a, b], 0.9) == [(0, 1, 0.9)]
    assert A20.similar_pairs([a, b], 0.91) == []


PROJECT = {"a": "p", "b": "p", "c": "q", "d": "r"}


def _row(a, b, fa, fb, jac, la="non-flaky", lb="non-flaky"):
    return {"test_a": a, "test_b": b, "fold_a": fa, "fold_b": fb, "fold_pair": A20.fold_pair(fa, fb),
            "across_folds": fa != fb, "jaccard": jac, "project_a": PROJECT[a], "project_b": PROJECT[b],
            "tokens_a": 5, "tokens_b": 5,
            "label_a": la, "label_b": lb, "same_binary_label": (la == "non-flaky") == (lb == "non-flaky"),
            "same_label": la == lb, "b_when_a_tested": "train", "a_when_b_tested": "val"}


def test_counts_split_fold_pairs_thresholds_and_labels():
    ids = ["a", "b", "c", "d"]
    folds = {"fold_of": {"a": 1, "b": 1, "c": 2, "d": 4}}
    rows = [_row("a", "b", 1, 1, 0.95), _row("a", "c", 1, 2, 0.92, "non-flaky", "flaky"), _row("b", "c", 1, 2, 0.85),
            _row("c", "d", 2, 4, 1.0, "flaky", "flaky")]
    c = A20.counts(ids, rows, folds)
    assert c["pairs_possible"]["1-1"] == 1 and c["pairs_possible"]["1-2"] == 2 and c["pairs_possible"]["3-3"] == 0
    assert c["pairs"]["0.9"]["1-1"] == 1 and c["pairs"]["0.9"]["1-2"] == 1 and c["pairs"]["0.9"]["2-4"] == 1
    assert c["pairs"]["0.8"]["1-2"] == 2 and c["pairs"]["1"]["2-4"] == 1 and c["pairs"]["1"]["1-1"] == 0
    a = c["across"]
    assert (a["pairs"], a["tests"], a["same_binary_label"], a["flaky_flaky"], a["non_flaky_non_flaky"],
            a["identical_token_set"]) == (2, 3, 1, 1, 0, 1)
    assert a["hubs"] == [{"test_id": "c", "pairs": 2, "project": "q", "fold": 2, "tokens": 5}]
    assert c["across_context"]["0.8"]["pairs"] == 3


def test_case_sets_finds_projects_spelled_two_ways():
    recs = [{"project": "Struts"}, {"project": "struts"}, {"project": "hive"}, {"project": "Struts"}]
    assert A20.case_sets(recs) == {"struts": ["Struts", "struts"]}
    assert A20.case_sets([{"project": "hive"}]) == {}


def test_cited_group_builders_still_key_by_project_key():
    assert all(b["holds"] for b in A20.builders_hold())


def test_saved_report_is_consistent():
    if not (A20.OUT / "near_duplicates.json").exists():
        pytest.skip("A20 not run")
    r = json.loads((A20.OUT / "near_duplicates.json").read_text(encoding="utf-8"))
    struts = r["projects"]["idoft"]["struts"]
    assert struts["one_fold"] and struts["validation_whole"] and struts["bootstrap_groups"] == ["struts"]
    assert all(b["holds"] for b in r["group_builders"])
    with open(A20.OUT / "pairs.csv", encoding="utf-8") as f:
        pairs = list(csv.DictReader(f))
    assert all(float(p["jaccard"]) >= A20.THRESHOLD - 1e-9 for p in pairs)
    for ds in A20.DATASETS:
        cross = [p for p in pairs if p["dataset"] == ds and p["across_folds"] == "True"]
        assert len(cross) == r["datasets"][ds]["across"]["pairs"]
        assert all(p["fold_a"] != p["fold_b"] for p in cross)
    text = (A20.OUT / "near_duplicates.md").read_text(encoding="utf-8") + (A20.OUT / "near_duplicates.json").read_text(encoding="utf-8")
    for word in ("issue", "T4", "A22"):
        assert word not in text, word
