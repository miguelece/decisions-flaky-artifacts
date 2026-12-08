"""The context experiment: the file index, reading a commit tree, the pass loop and the resolution statistics."""
import importlib.util
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("context", ROOT / "scripts" / "context.py")
context = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(context)

TREE = ["core/src/main/java/a/b/Foo.java", "core/src/test/java/a/b/FooTest.java", "other/src/main/java/a/b/Foo.java",
        "x/a/b/Bar.java", "Bar.java", "core/src/main/java/a/b/FooBar.java"]


def test_class_files_on_the_index_match_reproflake_tests():
    index = context.file_index(TREE)
    for module in ("core", "other", "", ".", "nowhere"):
        for fq in ("a.b.Foo", "a.b.Bar", "Bar", "a.b.FooTest", "a.b.Missing"):
            assert context.class_files(index, module, fq) == context.reproflake_tests.class_files(TREE, module, fq), (module, fq)


def _git(d, *args):
    subprocess.run(["git", "-C", str(d), *args], check=True, capture_output=True)


def test_git_tree_reads_blobs_of_its_commit_and_notes_what_it_does_not_hold(tmp_path):
    _git(tmp_path, "init", "-q")
    (tmp_path / "A.java").write_text("class A {}\n", encoding="utf-8")
    (tmp_path / "B.java").write_text("class A {}\n", encoding="utf-8")       # same blob, two paths
    _git(tmp_path, "add", ".")
    _git(tmp_path, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "c")
    commit = subprocess.run(["git", "-C", str(tmp_path), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    tree = context.GitTree(tmp_path, commit)
    assert sorted(tree.paths) == ["A.java", "B.java"] and tree.read("A.java") == "" and tree.missing == {"A.java"}
    tree.load(["A.java", "B.java", "C.java"])
    assert tree.read("A.java") == tree.read("B.java") == "class A {}\n" and tree.fetched == 0


class FakeTree:
    def __init__(self, files):
        self.files, self.paths = files, list(files)
        self.text, self.missing, self.fetched = {}, set(), 0

    def read(self, path):
        self.used.add(path)
        if path not in self.text:
            self.missing.add(path)
            return ""
        return self.text[path]

    def load(self, paths):
        self.text.update({p: self.files[p] for p in paths if p in self.files})
        self.fetched += len(paths)

    used = set()


def test_resolve_group_loads_what_each_pass_asks_for():
    files = {"m/t/T.java": "package t;\nimport u.H;\npublic class T extends B {\n @Test public void t1() { h.go(); up(); }\n"
                           " private H h = new H();\n}\n",
             "m/t/B.java": "package t;\npublic class B {\n protected void up() { }\n}\n",
             "m/u/H.java": "package u;\npublic class H {\n public void go() { }\n}\n"}
    test = {"test_id": "x", "module": "m", "test_name": "t.T#t1", "class_name": "T", "path": "m/t/T.java",
            "method_name": "t1", "raw_code": " @Test public void t1() { h.go(); up(); }"}
    out, passes = context.resolve_group(FakeTree(files), [test])
    res = out["x"]
    assert res["status"] == "resolved" and res["method_match"] == "code" and passes == 3
    assert [(c["name"], c["kind"]) for c in res["calls"]] == [("go", "resolved"), ("up", "resolved")]
    assert len(res["callees"]) == 2 and len(res["field_inits"]) == 1


def test_pick_method_prefers_the_extracted_declaration_even_in_a_nested_class():
    src = ("package t;\npublic class T {\n  static class Inner {\n    @Test public void go() { inner(); }\n  }\n"
           "  @Test public void go() { outer(); }\n  void outer() { }\n}\n")
    owner = context.parse_class(src, "T", "T.java")
    nested = {"method_name": "go", "raw_code": "    @Test public void go() { inner(); }"}
    method, rule = context.pick_method(owner, nested)
    assert rule == "located in file" and [c.name for c in context.calls_in(owner.toks, method.body[0] + 1, method.body[1] - 1)] == ["inner"]
    assert context.pick_method(owner, {"method_name": "go", "raw_code": "  @Test public void go() { outer(); }"})[1] == "code"
    spaced = {"method_name": "go", "raw_code": "@Test   public void go() {outer();}"}
    assert context.pick_method(owner, spaced)[1] == "tokens"


def test_a_located_nested_method_is_resolved_with_its_own_class_and_flags_are_set():
    files = {"m/t/T.java": "package t;\npublic class T {\n  static class Inner extends B {\n    int f;\n"
                           "    @Test public void go() { up(); }\n  }\n  @Test public void go() { other(); }\n}\n",
             "m/t/B.java": "package t;\npublic class B {\n  protected void up() { }\n}\n"}
    test = {"test_id": "x", "module": "m", "test_name": "t.T#go", "class_name": "T", "path": "m/t/T.java",
            "method_name": "go", "raw_code": "    @Test public void go() { up(); }"}
    out, _ = context.resolve_group(FakeTree(files), [test])
    assert out["x"]["method_match"] == "located in file" and out["x"]["calls"][0]["kind"] == "resolved"
    tree = FakeTree({"m/t/T.java": files["m/t/T.java"]})          # B.java is in the tree but cannot be read
    tree.paths = tree.paths + ["m/t/B.java"]
    tree.unreadable = {"m/t/B.java"}
    tree.load = lambda paths: (tree.text.update({p: tree.files.get(p, "") for p in paths}))
    out, _ = context.resolve_group(tree, [test])
    assert out["x"]["status"] == "resolved, some files unreadable"


def test_without_a_declaring_path_an_inherited_test_is_read_from_the_nearest_supertype():
    files = {"m/t/T.java": "package t;\npublic class T extends B {\n  @Before public void up() { }\n}\n",
             "m/t/B.java": "package t;\npublic class B {\n  @Test public void go() { help(); }\n  void help() { }\n}\n"}
    test = {"test_id": "x", "module": "m", "test_name": "t.T#go", "class_name": "T", "path": None,       # IDoFT
            "method_name": "go", "raw_code": "  @Test public void go() { help(); }"}
    res = context.resolve_group(FakeTree(files), [test])[0]["x"]
    assert res["method_match"] == "code" and res["calls"][0]["kind"] == "resolved"
    assert res["callees"] == ["  void help() { }"] and len(res["setup"]) == 1          # the test class's setup


def test_idoft_rows_take_the_fix_commit_for_a_recovered_twin_and_the_detection_commit_otherwise():
    def row(tid, kept="True", status="ok", repo="o/r"):
        return {"test_id": tid, "kept_in_folds": kept, "repo_status": status, "repo_github": repo, "version": "d" + tid,
                "fq_name": "a.b.T.go", "module_path": "core"}
    rows = [row("f"), row("t"), row("u"), row("g", status="gone", repo="o/gone"), row("x", kept="False")]
    twins = [{"fixed_test_id": "t", "recovered": "True", "fix_repo": "O/R", "fix_commit": "fx"},
             {"fixed_test_id": "u", "recovered": "False", "fix_repo": "", "fix_commit": ""}]
    recs = {t: {"label_binary": int(t == "f"), "method_name": "go", "class_name": "T", "raw_code": "c"}
            for t in "ftugx"}
    out = {t["test_id"]: t for t in context.idoft_tests(rows, twins, recs, {"O/r": ["dt", "fx"]})}
    assert set(out) == {"f", "t", "u", "g"}
    assert (out["t"]["commit_kind"], out["t"]["commit"], out["t"]["repo"]) == ("fix", "fx", "O/r")    # plan's spelling
    assert (out["u"]["commit_kind"], out["u"]["commit"]) == ("detection", "du")      # twin, fix not recovered
    assert (out["g"]["commit_kind"], out["g"]["repo"]) == ("none", None)
    assert (out["f"]["category"], out["f"]["test_name"], out["f"]["path"]) == ("flaky", "a.b.T#go", None)


def test_pin_puts_a_ref_on_each_commit(tmp_path):
    _git(tmp_path, "init", "-q")
    (tmp_path / "A.java").write_text("class A {}\n", encoding="utf-8")
    _git(tmp_path, "add", ".")
    _git(tmp_path, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "c")
    commit = subprocess.run(["git", "-C", str(tmp_path), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    context.pin(tmp_path, [commit])
    context.pin(tmp_path, [commit])                                                        # again: no error
    refs = subprocess.run(["git", "-C", str(tmp_path), "for-each-ref", "refs/context/"], capture_output=True, text=True).stdout
    assert refs.split() == [commit, "commit", f"refs/context/{commit}"]


def test_both_label_pairs_follow_f1s_rule():
    ins = {"a": {"test_text": "X", "category": "flaky"}, "b": {"test_text": "X", "category": "non-flaky"},
           "c": {"test_text": "Y", "category": "flaky"}, "d": {"test_text": "Y", "category": "flaky"},
           "e": {"test_text": "", "category": "flaky"}, "f": {"test_text": "", "category": "non-flaky"}}
    assert context.both_label_pairs(ins) == [["a", "b"]]                                   # empty inputs never pair


def test_a_shown_method_unlike_the_commits_is_placed_in_its_class_and_its_own_calls_resolved():
    files = {"m/t/T.java": "package t;\npublic class T {\n  @Test public void go() { old(); }\n  void old() { }\n"
                           "  void neu() { }\n}\n"}
    test = {"test_id": "x", "module": "m", "test_name": "t.T#go", "class_name": "T", "path": None,
            "method_name": "go", "raw_code": "  @Test\n  public void go() { neu(); }"}            # the code at another commit
    res = context.resolve_group(FakeTree(files), [test])[0]["x"]
    assert res["method_match"] == "shown code placed" and res["callees"] == ["  void neu() { }"]
    assert context.context_pieces(res) == ["  void neu() { }"]


def test_context_pieces_keep_the_input_order_and_each_piece_once():
    res = {"setup": ["s1"], "setup_inherited": ["s0"], "field_inits": ["f"], "init_blocks": ["b"],
           "callees": ["c1", "s1", "c2"]}
    assert context.context_pieces(res) == ["s1", "s0", "f", "b", "c1", "c2"]
    assert context.context_pieces({}) == []


def test_summarize_counts_kinds_shares_matches_and_setup():
    def row(cat, calls, callees=1, setup=0, status="resolved", inherited=0):
        return {"category": cat, "status": status, "calls": calls, "callees": ["c"] * callees, "setup": ["s"] * setup,
                "field_inits": [], "init_blocks": [], "setup_in_superclasses": inherited}

    def call(kind, n=1, cap=False):
        return {"kind": kind, "rule": "r", "n_matches": n if kind == "resolved" else 0, "cap_hit": cap}

    rows = [row("ID", [call("resolved"), call("resolved", 3, True), call("library"), call("unresolved")], setup=1,
                inherited=1),
            row("OD", [call("library")], callees=0, inherited=2), row("OD", [], status="test class not parsed")]
    s = context.summarize(rows, ["ID", "OD"])
    assert (s["ID"]["resolved"], s["ID"]["library"], s["ID"]["unresolved"]) == (2, 1, 1)
    assert s["ID"]["resolved_share_of_non_library"] == 2 / 3 and s["ID"]["resolved_share_of_all"] == 0.5
    assert (s["ID"]["multi_match"], s["ID"]["cap_hits"], s["ID"]["tests_with_setup"]) == (1, 1, 1)
    assert (s["ID"]["tests_with_setup_inherited"], s["ID"]["tests_with_setup_in_superclasses_only"]) == (1, 0)
    assert (s["OD"]["tests_with_setup_inherited"], s["OD"]["tests_with_setup_in_superclasses_only"]) == (1, 1)
    assert s["OD"]["resolved_share_of_non_library"] is None and s["OD"]["status"] == {"resolved": 1, "test class not parsed": 1}
    assert s["all"]["tests"] == 3 and s["all"]["calls"] == 5
    info = {"trees": 1, "files_read": 2, "blobs_fetched": 0, "clones_mb_before": 1.0, "clones_mb_after": 1.0,
            "method_match": {"code": 2}}
    assert "| ID | 1 | 4 | 2 | 1 | 1 | 0 | 66.7% | 1 (50.0%) | 1 | 1 |" in "\n".join(context.md_lines("X", s, info))
