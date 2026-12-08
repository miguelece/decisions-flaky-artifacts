"""ReproFlake's manifest parsing and the one extractor (no network)."""
import importlib.util
from pathlib import Path

from src.data.java import method_spans, tokenize

ROOT = Path(__file__).resolve().parents[1]


def _load():
    spec = importlib.util.spec_from_file_location("reproflake_tests", ROOT / "scripts" / "reproflake_tests.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


rf_tests = _load()

SRC = '''package a.b;

import x.y.BaseTest;

/** class doc */
public class FooTest extends BaseTest {
    private int helper(int x) { return x; }

    public void testIt(int unused) { }

    // before the test
    @Test(timeout = 10)
    @SuppressWarnings("x")
    public void testIt() throws Exception {
        int y = helper(1); /* inner */ assertEquals(1, y);
    }
}
'''


def test_split_test_strips_parameters():
    assert rf_tests.split_test("p.q.C#m[ARRAY]") == ("p.q.C", "m", "[ARRAY]")
    assert rf_tests.split_test("p.q.C#m") == ("p.q.C", "m", "")
    assert rf_tests.split_test("p.q.C#test_for_issue") == ("p.q.C", "test_for_issue", "")


def test_category_maps_brittle_to_od_and_drops_unclassified():
    assert [rf_tests.category(t) for t in ("id", "od", "britle", "nio", "td")] == ["ID", "OD", "OD", "NIO", "TD"]
    assert rf_tests.category("Unclassified") is None and rf_tests.category("unclassified") is None


def test_repo_of():
    assert rf_tests.repo_of("https://github.com/apache/accumulo") == "apache/accumulo"
    assert rf_tests.repo_of("https://github.com/Owner/Name.git/") == "Owner/Name"


def test_class_files_prefers_the_module():
    tree = ["a/src/test/java/p/C.java", "b/src/test/java/p/C.java", "b/src/test/java/q/C.java", "p/C.java"]
    assert rf_tests.class_files(tree, "b", "p.C") == ["b/src/test/java/p/C.java"]
    assert rf_tests.class_files(tree, ".", "p.C") == ["a/src/test/java/p/C.java", "b/src/test/java/p/C.java", "p/C.java"]
    assert rf_tests.class_files(tree, "zz", "p.C") == ["a/src/test/java/p/C.java", "b/src/test/java/p/C.java", "p/C.java"]
    assert rf_tests.class_files(tree, "b", "p.D") == []


def test_declarations_cut_annotations_through_closing_brace_only():
    decls, _ = rf_tests.declarations(SRC, "testIt")
    assert len(decls) == 2
    best, rule = rf_tests.choose(decls)
    assert rule == "annotated"
    assert best["code"].startswith("    // before the test") is False
    assert best["code"].splitlines()[0] == "    @Test(timeout = 10)"
    assert best["code"].endswith("assertEquals(1, y);\n    }")
    assert "/* inner */" in best["code"]                    # model_input drops comments, the extractor does not
    assert "class FooTest" not in best["code"] and "helper(int x)" not in best["code"]


def _row(**kw):
    return {"module": ".", "class_fq": "a.b.FooTest", "method": "testIt", **kw}


def test_extract_one_reads_through_the_given_reader_and_flags_groovy():
    files = {"src/test/java/a/b/FooTest.java": SRC, "x/src/test/groovy/a/b/GTest.groovy": "class GTest {}"}
    res, code = rf_tests.extract_one(files.__getitem__, list(files), _row())
    assert res["status"] == "extracted" and code.splitlines()[0] == "    @Test(timeout = 10)"
    res, code = rf_tests.extract_one(files.__getitem__, list(files), _row(class_fq="a.b.GTest"))
    assert (res["status"], code) == ("Groovy test file", None)
    res, _ = rf_tests.extract_one(files.__getitem__, list(files), _row(class_fq="a.b.Missing"))
    assert res["status"] == "class file not found"


def test_extract_one_follows_extends():
    base = "package x.y;\npublic abstract class BaseTest {\n    @Test\n    public void inherited() { go(); }\n}\n"
    files = {"src/a/b/FooTest.java": SRC, "src/x/y/BaseTest.java": base}
    res, code = rf_tests.extract_one(files.__getitem__, list(files), _row(method="inherited"))
    assert (res["status"], res["via_superclass"], res["path"]) == ("extracted", 1, "src/x/y/BaseTest.java")
    assert code == "    @Test\n    public void inherited() { go(); }"
    assert res["class_name"] == "BaseTest"


def test_declarations_accept_text_blocks_with_blank_lines():
    src = 'class C {\n    @Test\n    void t() {\n        String s = """\n            a\n\n            b\n            """;\n    }\n}\n'
    decls, _ = rf_tests.declarations(src, "t")
    assert len(decls) == 1 and '            a\n\n            b' in decls[0]["code"]    # code as written


def test_choose_falls_back_to_file_order():
    decls = [{"code": "a", "header": ["public", "void"]}, {"code": "b", "header": ["void"]}]
    assert rf_tests.choose(decls) == (decls[0], "first")


def test_superclass_resolves_imports_package_and_generics():
    assert rf_tests.superclass(tokenize(SRC), "FooTest") == "x.y.BaseTest"
    same_pkg = "package a.b; class C<T extends X> extends Base<T> { }"
    assert rf_tests.superclass(tokenize(same_pkg), "C") == "a.b.Base"
    qualified = "class C extends p.q.Base { }"
    assert rf_tests.superclass(tokenize(qualified), "C") == "p.q.Base"
    assert rf_tests.superclass(tokenize("class C implements I { }"), "C") is None


def test_method_spans_moved_unchanged():
    toks = tokenize(SRC)
    assert len(method_spans(toks, "testIt")) == 2
    assert method_spans(toks, "assertEquals") == []           # calls are not declarations
