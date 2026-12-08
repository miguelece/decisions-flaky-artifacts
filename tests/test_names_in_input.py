"""Tests whose own method name reached the model: case kinds, dropped sets, fold-averaged AUPRC and verdict changes on
hand-built data."""
import importlib.util
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("names_in_input", ROOT / "scripts" / "names_in_input.py")
names_in_input = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(names_in_input)
per_category = names_in_input._module("per_category")


def rec(code, method, class_name=None, dataset="idoft", label=1):
    return {"test_id": "t-0", "dataset": dataset, "class_name": class_name, "method_name": method, "raw_code": code,
            "label_binary": label, "category": None}


def test_classify_declaration_kept():
    code = "@Test\npublic class Test {\n public void testFoo() { x(); }\n}"
    kind, detail, wrapper = names_in_input.classify(rec(code, "testFoo"))
    assert kind == names_in_input.KEPT and "testFoo" in detail and wrapper


def test_classify_member_access_is_mentioned_not_kept():
    kind, detail, wrapper = names_in_input.classify(rec("@Test public void test() { super.test(5); }", "test"))
    assert kind == names_in_input.MENTIONED and "member access" in detail and not wrapper


def test_classify_inner_method_named_by_metadata():
    code = "@Test public void testA() { new Thread() { public void run() { y(); } }.start(); }"
    kind, detail, _ = names_in_input.classify(rec(code, "run"))
    assert kind == names_in_input.MENTIONED and "metadata `run` (unqualified)" in detail


def test_classify_clean_and_empty():
    assert names_in_input.classify(rec("@Test public void testFoo() { assertTrue(ok()); }", "testFoo"))[0] is None
    assert names_in_input.classify(rec("", "testFoo"))[:2] == (None, "empty")
    assert names_in_input.classify(rec("}\n}", "testFoo"))[:2] == (None, "no top-level declaration, name absent")


def test_dropped_by_arm():
    cases = [{"test_id": "a", "kind": names_in_input.KEPT}, {"test_id": "b", "kind": names_in_input.MENTIONED}]
    assert names_in_input.dropped(cases, "all") == frozenset()
    assert names_in_input.dropped(cases, "without_kept") == {"a"}


def test_fold_mean_ap_is_the_mean_of_per_fold_ap():
    from sklearn.metrics import average_precision_score
    rng = np.random.default_rng(0)
    y = np.r_[1, 0, 0, 1, 0, 0, 1, 0, 1, 0, 0, 0].astype(float)
    s = rng.random(len(y))
    fold = np.r_[[1] * 6, [2] * 6]
    expected = np.mean([average_precision_score(y[fold == k], s[fold == k]) for k in (1, 2)])
    got = names_in_input.fold_mean_ap(per_category.Ranking(s), y, np.ones(len(y)), fold, [1, 2])
    assert abs(got - expected) < 1e-12
    w = np.ones(len(y)); w[[1, 2]] = 0                       # a dropped test weighs 0, as if removed
    keep = w > 0
    expected = np.mean([average_precision_score(y[keep & (fold == k)], s[keep & (fold == k)]) for k in (1, 2)])
    assert abs(names_in_input.fold_mean_ap(per_category.Ranking(s), y, w, fold, [1, 2]) - expected) < 1e-12


def test_output_view_lists_kept_cases_and_counts_the_others():
    case = {"dataset": "flakebench", "label": "non-flaky", "detail": "", "project": "p", "fold": 1,
            "class_wrapper": False}
    cases = [{**case, "test_id": "a", "kind": names_in_input.KEPT},
             {**case, "test_id": "b", "kind": names_in_input.MENTIONED}]
    r = {"cases": cases, "n_scored": 2, "unplaced": {},
         "detection": {"flakebench": {arm: {"n": 1, "n_flaky": 0, "models": {}} for arm in names_in_input.ARMS}},
         "categories": [], "changes": []}
    v = names_in_input.output_view(r)
    assert [c["test_id"] for c in v["cases"]] == ["a"] and v["mentioned_per_dataset"] == {"flakebench": 1}
    assert set(v["detection"]["flakebench"]) == {"all", "without_kept"}
    assert v["changes"] == []
    text = names_in_input.render({**v, "unplaced": {}})
    assert names_in_input.MENTIONED + " |" not in text


def test_changes_reports_only_differing_verdicts():
    d = lambda lo, k: {"diff": {"point": 0.1, "lo": lo, "hi": 0.2}, "k_ahead": k, "k_of": 3}
    det = {"flakebench": {arm: {"models": {"M": {"value": {}, "minus B": d(lo, k)}}}
                          for arm, lo, k in (("all", 0.01, 3), ("without_kept", -0.01, 2))}}
    cat = [{"arm": arm, "dataset": "ReproFlake", "metric": "four-way macro-F1", "model": "M", "method": "raw",
            "reference": "floor", "margin": {"point": 0.1, "lo": 0.02, "hi": 0.2}, "k_ahead": 3, "k_of": 3}
           for arm in names_in_input.ARMS]
    out = names_in_input.changes(det, cat)
    assert [(c["arm"], c["all"], c["without"]) for c in out] == [("without_kept", (True, 3), (False, 2))]
