"""Cue catalogue, flags, selection rules and draws on hand-built data."""
import importlib.util
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("examples", ROOT / "scripts" / "examples.py")
examples = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(examples)


def test_cues_find_each_pattern_and_nothing():
    code = ("public void testMethod() {\n Thread.sleep(100);\n long t = System.currentTimeMillis();\n"
            " Map<String, Integer> m = new HashMap<>();\n static int counter;\n ExecutorService e = Executors.newFixedThreadPool(2);\n"
            " File f = new File(\"x\");\n}")
    found = dict(examples.cues(code))
    assert list(found) == [c for c, _ in examples.CUES]
    assert found["sleep or wait"] == "Thread.sleep" and found["clock or date"] == "System.currentTimeMillis"
    assert examples.cues("public void testMethod() {\n assertEquals(1, f());\n}") == [(examples.NOTHING, "")]
    assert examples.cue_line([(examples.NOTHING, "")]) == examples.NOTHING
    assert examples.cue_line([("threads", "Thread")]) == "threads (`Thread`)"


def test_cues_ignore_words_inside_identifiers():
    assert examples.cues("void testMethod() { fileName(); pathology(); asleep(); }") == [(examples.NOTHING, "")]


def test_excerpt_caps_lines():
    text = "\n".join(f"line {i}" for i in range(40))
    out = examples.excerpt(text)
    assert out.count("\n") == 30 and out.endswith("(10 more lines)")
    assert examples.excerpt("a\nb") == "a\nb"


def test_flags_top_budget_with_hashed_ties():
    import hashlib
    ids = [f"t{i}" for i in range(40)]
    score = {t: 0.5 for t in ids}
    score["t7"] = 0.9
    f = examples.flags(score, ids, budget=0.05)                    # 2 of 40: t7, then the first tie by hash
    first_tie = min((t for t in ids if t != "t7"), key=lambda t: hashlib.sha256(t.encode()).hexdigest())
    assert {t for t in ids if f[t]} == {"t7", first_tie}


def test_threads_cue_skips_a_bare_sleep_and_late_cues_are_marked():
    assert [c for c, _ in examples.cues("void testMethod() { Thread.sleep(5); }")] == ["sleep or wait"]
    text = "\n".join(["void testMethod() {"] + ["x();"] * 40 + ["Thread.sleep(1);", "}"])
    assert "after the excerpt" in examples.cue_line(examples.cues(text, with_line=True))


def test_mixed_fills_from_the_minority_when_the_majority_is_empty():
    out = examples.mixed([f"a{i}" for i in range(10)], [], 3, np.random.default_rng(0))
    assert len(out) == 3 and all(t.startswith("a") for t in out)


def test_excluded_names_and_both_label_code_across_datasets():
    recs = {"fb": {"fb-1": {"test_id": "fb-1", "raw_code": "void a() { x(); }", "class_name": None},
                   "fb-2": {"test_id": "fb-2", "raw_code": "void b() { x(); }", "class_name": None},
                   "fb-3": {"test_id": "fb-3", "raw_code": "class K { void c() { y(); } }", "class_name": None}},
            "rf": {"rf-1": {"test_id": "rf-1", "raw_code": "void z() { x(); }", "class_name": None}}}
    out = examples.excluded(recs, {"fb": {"fb-1": 1, "fb-2": 0, "fb-3": 1}, "rf": {"rf-1": "OD"}})
    assert out == {"fb-1": "code also appears with the other label", "fb-2": "code also appears with the other label",
                   "fb-3": "name not removed", "rf-1": "code also appears with the other label"}


def _det_task():
    ids = [f"t{i:02d}" for i in range(20)]
    y = {t: int(i < 4) for i, t in enumerate(ids)}            # 4 flaky: the minority
    models = list(examples.STRONG) + ["CodeBERT CE"]
    flagged = {m: {t: False for t in ids} for m in models}
    for m in examples.STRONG:
        flagged[m]["t00"] = flagged[m]["t01"] = True          # caught by every strong model
    flagged["Kev-4B"]["t02"] = True                           # contrast: Kev catches, CodeBERT does not
    flagged["CodeBERT CE"]["t01"] = True
    for m in models:
        flagged[m]["t10"] = True                              # false alarm by every model
    return {"ids": ids, "y": y, "models": {m: {} for m in models}, "flagged": flagged}


def test_select_detection_rules():
    task = _det_task()
    sel, pools = examples.select_detection(task, np.random.default_rng(0), 3)
    assert pools["right"] == ["t00", "t01"] and sel["right"] == ["t00", "t01"]
    assert pools["contrast"] == ["t00", "t02"]
    wrong_min, wrong_maj = pools["wrong"]
    assert wrong_min == ["t03"] and wrong_maj == ["t10"]       # t03: missed by all; t10: flagged by all
    assert sel["wrong"] == ["t03", "t10"]


def test_mixed_takes_two_thirds_from_the_minority():
    rng = np.random.default_rng(1)
    out = examples.mixed([f"a{i}" for i in range(10)], [f"b{i}" for i in range(10)], 3, rng)
    assert sum(t.startswith("a") for t in out) == 2 and len(out) == 3
    out = examples.mixed(["a0"], [f"b{i}" for i in range(10)], 3, rng)
    assert out.count("a0") == 1 and len(out) == 3


def test_select_categorization_rules_and_seeded_draw():
    ids = ["t1", "t2", "t3", "t4"]
    y = {"t1": "ID", "t2": "OD", "t3": "TD", "t4": "ID"}
    top = {m: dict(y) for m in examples.STRONG}
    top["CodeBERT CE"] = {"t1": "ID", "t2": "ID", "t3": "ID", "t4": "OD"}
    for m in examples.STRONG:
        top[m]["t3"] = "ID"                                   # every model wrong on t3
    task = {"ids": ids, "y": y, "top": top}
    sel, pools = examples.select_categorization(task, np.random.default_rng(0), 3)
    assert pools["right"] == ["t1", "t2", "t4"] and pools["wrong"] == ["t3"] and pools["contrast"] == ["t2", "t4"]
    a = examples.draw([f"x{i}" for i in range(20)], 3, np.random.default_rng(5))
    assert a == examples.draw([f"x{i}" for i in range(20)][::-1], 3, np.random.default_rng(5)) and len(a) == 3


def test_detection_on_a_majority_flaky_dataset_flags_the_lowest_scores():
    ids = [f"t{i:02d}" for i in range(20)]
    y = {t: int(i >= 4) for i, t in enumerate(ids)}            # 4 non-flaky: the minority
    score = {t: 0.9 for t in ids}
    score["t00"] = 0.1                                          # lowest: flagged as non-flaky (5% of 20 = 1)
    f = examples.flags(score, ids, side="bottom")
    assert [t for t in ids if f[t]] == ["t00"]
    task = {"ids": ids, "y": y, "models": {m: {} for m in list(examples.STRONG) + ["CodeBERT CE"]},
            "flagged": {m: dict(f) for m in list(examples.STRONG) + ["CodeBERT CE"]}, "minority": 0}
    task["flagged"]["CodeBERT CE"]["t00"] = False
    sel, pools = examples.select_detection(task, np.random.default_rng(0), 3)
    assert pools["right"] == ["t00"] and pools["contrast"] == ["t00"]
    wrong_min, wrong_maj = pools["wrong"]
    assert wrong_min == ["t01", "t02", "t03"] and wrong_maj == []
