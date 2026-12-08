"""Unit spans, per-mutant test selection, exit-code mapping, cache reading and the report."""
import importlib.util
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("mutation", ROOT / "scripts" / "mutation.py")
mutation = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mutation)

SOURCE = '''import numpy as np
N = 15


def f(x, n=N):
    def inner(y):
        return y + 1
    return inner(x) * n


class C:
    name = "c"

    @staticmethod
    def g(z):
        return z
'''


def test_units_cover_functions_methods_and_decorators_only():
    spans = mutation.units(SOURCE)
    assert spans == [(5, 8, "f"), (14, 16, "C.g")]
    assert [mutation.unit_at(spans, n) for n in (2, 5, 7, 12, 14, 16)] == [None, "f", "f", None, "C.g", "C.g"]


TM = {"seconds": {"tests/a.py": 9.0, "tests/b.py": 1.0, "tests/c.py": 2.0, "tests/d.py": 0.5, "tests/e.py": 300.0},
      "calls": {"tests/a.py": {"m.py": ["f", "f.<locals>.inner"]}, "tests/b.py": {"m.py": ["f.<locals>.inner"]},
                "tests/c.py": {"m.py": ["fx", "C.g"]}, "tests/d.py": {"other.py": ["f"]},
                "tests/e.py": {"m.py": ["f", "h"]}}}


def test_select_takes_fast_callers_of_the_unit_fastest_first_and_everything_at_module_level():
    assert mutation.select(TM, "m.py", "f") == ["tests/b.py", "tests/a.py"]          # nested calls count; `fx` does not
    assert mutation.select(TM, "m.py", "C.g") == ["tests/c.py"]
    assert mutation.select(TM, "m.py", None) == ["tests/b.py", "tests/c.py", "tests/a.py"]
    assert mutation.select(TM, "m.py", "h") == []                                     # its only caller is over SLOW
    assert mutation.select(TM, "m.py", "h", slow=1000) == ["tests/e.py"]


def test_command_for_a_unit_no_test_calls_is_the_import_check():
    assert mutation.command_for(TM, "m.py", "f").endswith("mutation.py pytest tests/b.py tests/a.py")
    assert mutation.command_for(TM, "m.py", None).endswith("pytest tests/b.py tests/c.py tests/a.py")
    assert mutation.command_for(TM, "m.py", "h").endswith("mutation.py importcheck m.py")
    assert mutation.import_module("src/eval/bootstrap.py") == 0
    assert mutation.import_module("src/eval/no_such_module.py") == 1


def test_function_calls_drop_class_bodies_and_unknown_names():
    names = {"m.py": ["f", "C.g"]}
    calls = {"m.py": ["C", "f", "f.<locals>.inner", "C.g", "fx"], "n.py": ["f"], "o.py": ["C"]}
    assert mutation.function_calls(calls, {**names, "o.py": ["f"]}) == {"m.py": ["f", "f.<locals>.inner", "C.g"]}


def test_every_mutant_has_exactly_one_owner_shard():
    owners = [[k for k in range(4) if mutation.owns(f"{k}/4", line, i)] for line in range(200) for i in range(3)]
    assert all(len(o) == 1 for o in owners)
    assert min(sum(o == [k] for o in owners) for k in range(4)) > 100            # 600 mutants spread over 4


def test_merge_prefers_a_tested_status_over_skipped_and_untested():
    def m(key, status):
        return {"key": key, "line": int(key[1:]), "index": 0, "status": status}

    base = [m("k1", "ok_killed"), m("k2", "untested"), m("k3", "untested")]
    s0 = [m("k1", "ok_killed"), m("k2", "bad_survived"), m("k3", "skipped")]
    s1 = [m("k1", "ok_killed"), m("k2", "skipped"), m("k3", "bad_timeout")]
    assert [x["status"] for x in mutation.merge([base, s0, s1])] == ["ok_killed", "bad_survived", "bad_timeout"]
    assert [x["status"] for x in mutation.merge([base, s1[:2]])] == ["ok_killed", "skipped", "untested"]


def test_import_errors_count_as_killed_and_nothing_else_changes():
    assert [mutation.mutmut_exit(rc) for rc in (0, 1, 2, 5)] == [0, 1, 1, 5]


def _cache(path, rows):
    """A mutmut 2 cache; rows (0-based line, index, status[, tested-against hash]); the current test hash is "h"."""
    con = sqlite3.connect(path)
    con.executescript('CREATE TABLE SourceFile (id INTEGER PRIMARY KEY, filename TEXT, hash TEXT);'
                      'CREATE TABLE Line (id INTEGER PRIMARY KEY, sourcefile INTEGER, line TEXT, line_number INTEGER);'
                      'CREATE TABLE Mutant (id INTEGER PRIMARY KEY, line INTEGER, "index" INTEGER, '
                      'tested_against_hash TEXT, status TEXT);'
                      "CREATE TABLE MiscData (key TEXT PRIMARY KEY, value TEXT);"
                      "INSERT INTO MiscData VALUES ('hash_of_tests', 'h');")
    con.execute("INSERT INTO SourceFile VALUES (1, 'm.py', 'h'), (2, 'other.py', 'h')")
    for k, (n, i, status, *tested) in enumerate(rows, 1):
        con.execute("INSERT INTO Line VALUES (?, 1, ?, ?)", (k, f"line {n}", n))
        con.execute("INSERT INTO Mutant VALUES (?, ?, ?, ?, ?)", (k, k, i, (tested or ["h"])[0], status))
    con.execute("INSERT INTO Line VALUES (99, 2, 'x', 0)")
    con.execute("INSERT INTO Mutant VALUES (99, 99, 0, 'h', 'bad_survived')")
    con.commit()
    con.close()


def test_read_cache_and_score(tmp_path):
    _cache(tmp_path / "c.db", [(4, 0, "ok_killed"), (4, 1, "bad_survived"), (6, 0, "bad_timeout"),
                               (7, 0, "ok_suspicious"), (9, 0, "skipped")])
    muts = mutation.read_cache(tmp_path / "c.db", "m.py")
    assert [m["key"] for m in muts] == ["m.py:5:0", "m.py:5:1", "m.py:7:0", "m.py:8:0", "m.py:10:0"]
    s = mutation.score(muts)
    assert (s["mutants"], s["tested"], s["detected"], s["bad_survived"]) == (5, 4, 3, 1)
    assert s["score"] == 0.75


def test_stale_finds_owned_mutants_not_rerun_against_the_current_tests(tmp_path):
    _cache(tmp_path / ".mutmut-cache", [(1, 0, "bad_survived", "old"), (2, 0, "ok_killed", "old"),
                                        (3, 0, "untested", None), (4, 0, "bad_survived"), (5, 0, "skipped", "old"),
                                        (6, 0, "bad_timeout", "old")])
    assert mutation.stale(tmp_path, "m.py") == [1, 3, 5]
    assert mutation.owned(tmp_path, "m.py") == [1, 3, 4, 5]                          # every survivor, current or not
    mine = [k for k in range(2) if mutation.owns(f"{k}/2", 1, 0)][0]
    assert 1 in mutation.stale(tmp_path, "m.py", f"{mine}/2")
    assert 1 not in mutation.stale(tmp_path, "m.py", f"{1 - mine}/2")


def test_report_says_what_happened_to_each_first_run_survivor(monkeypatch):
    def mut(key, status, diff="- a\n+ b"):
        return {"key": key, "line": 1, "index": 0, "status": status, "source_line": "", "diff": diff}

    def module(muts):
        return {"path": "src/eval/metrics.py", "score": mutation.score(muts), "mutants": muts}

    initial = {"metrics": module([mut("k1", "ok_killed"), mut("k2", "bad_survived"), mut("k3", "bad_survived"),
                                  mut("k4", "bad_survived")])}
    final = {"metrics": module([mut("k1", "ok_killed"), mut("k2", "ok_killed"), mut("k3", "bad_survived"),
                                mut("k4", "bad_survived")])}
    monkeypatch.setattr(mutation, "NEW_TESTS", {"src/eval/metrics.py": {"": ["tests/test_metrics.py::test_x"]}})
    monkeypatch.setattr(mutation, "EXPLAINED", {"k3": ("equivalent", "same output for every input")})
    text = "\n".join(mutation.md_lines(initial, final, ["tests/test_slow.py"]))
    assert "| `src/eval/metrics.py` | 4 | 1 of 4 | 25.0% | 2 of 4 | 50.0% | 2 | 1 |" in text
    assert "| **All five** | 4 | 1 of 4 | 25.0% | 2 of 4 | 50.0% | 2 | 1 |" in text and "`test_slow.py`" in text
    assert "`k2` (bad_survived): killed in the final run (tests added for module level: " \
           "`tests/test_metrics.py::test_x`)" in text
    assert "`k3` (bad_survived): equivalent: same output for every input" in text
    assert "`k4` (bad_survived): **not yet explained**" in text
