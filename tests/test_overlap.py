"""FlakeBench / IDoFT overlap counts on hand-built records."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("overlap", ROOT / "scripts" / "overlap.py")
overlap_script = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(overlap_script)

CODE_A = "@Test public void testA() { assertEquals(1, f()); }"
CODE_B = "@Test public void testB() { assertTrue(g()); }"
CODE_C = "@Test public void testC() { h(); }"


def _rec(dataset, i, project, cls, method, code, flaky, category=None):
    return {"dataset": dataset, "test_id": f"{dataset}-{i}", "project": project, "class_name": cls,
            "method_name": method, "raw_code": code, "label_binary": flaky, "category": category}


def test_repo_key_matches_owner_repo_to_repo():
    assert overlap_script.repo_key({"dataset": "flakebench", "project": "apache_hadoop"}) == "hadoop"
    assert overlap_script.repo_key({"dataset": "flakebench", "project": "OpenLCB_OpenLCB_Java"}) == "openlcb_java"
    assert overlap_script.repo_key({"dataset": "idoft", "project": "Wikidata-Toolkit"}) == "wikidata-toolkit"
    assert overlap_script.repo_key({"dataset": "idoft", "project": "some_repo"}) == "some_repo"     # IDoFT is not split


def test_overlap_counts():
    fb = [_rec("flakebench", 0, "apache_hadoop", "FooTest", "testA", CODE_A, 0, "non-flaky"),
          _rec("flakebench", 1, "apache_hadoop", "BarTest", "testB", CODE_B, 1, "time"),
          _rec("flakebench", 2, "other_thing", "BazTest", "testC", CODE_C, 0, "non-flaky")]
    idoft = [_rec("idoft", 0, "hadoop", "FooTest", "testA", CODE_A, 1),          # same name, same code
             _rec("idoft", 1, "Hadoop", "QuxTest", "testQ", CODE_B, 1),          # same code, other name
             _rec("idoft", 2, "unrelated", "BazTest", "testC", CODE_A + " ", 0)]  # same name, other project
    r = overlap_script.overlap(fb, idoft)
    assert r["projects"]["shared"] == ["hadoop"]
    assert r["projects"]["flakebench_tests_in_shared"] == 2 and r["projects"]["flakebench_flaky_in_shared"] == 1
    assert r["projects"]["idoft_tests_in_shared"] == 2
    t = r["identical_code"]
    assert (t["n_flakebench_tests"], t["n_flaky"], t["label_agrees"], t["same_repo"]) == (2, 1, 1, 2)
    assert t["by_label"] == {"non-flaky / IDoFT flaky": 1, "time / IDoFT flaky": 1}
    assert r["matching_names"] == {"n_flakebench_tests": 1, "n_flaky": 0, "n_same_code": 1}
