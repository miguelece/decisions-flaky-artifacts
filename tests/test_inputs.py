"""Every model input is canonical, comment-free and name-free, and models accept nothing else."""
import math
import re
from pathlib import Path

import pytest

from src.data.datasets import FLAKEBENCH_CSV, IDOFT_CSV, load_flakebench, load_idoft, split_flakebench_name
from src.data.folds import idoft_twins, project_key, split_groups
from src.data.inputs import (CLASS_PLACEHOLDER, LABEL_MARKERS, METHOD_PLACEHOLDER, ModelInput, model_input,
                             require_model_inputs, stripped_names)
from src.data.java import canonicalize, strip_comments, tokenize


def rec(code, class_name="FooTest", test_id="t-0"):
    return {"test_id": test_id, "class_name": class_name, "raw_code": code}


RAW = """/* Licensed to the ASF */
@Test(timeout = 100)
public void testFoo() throws Exception { // why
    LOG.info("start testFoo in FooTest");   /** javadoc */
    x.testFoo(); Bar::testFoo; testFoo();
    Object o = FooTest.class; String s = "testFooBar";
}
"""


def test_context_follows_the_test_one_separator_per_piece_with_the_tests_names_replaced():
    """The context experiment: the test text is unchanged and first; each piece canonicalized after one separator."""
    from src.data.inputs import CONTEXT_SEPARATOR
    plain = model_input(rec(RAW))
    setup = "@Before public void setUp() { // init\n  FooTest.prepare(); }"
    callee = "void helper()   {\n\n x.testFoo(); }"
    out = model_input(rec(RAW), context=[setup, callee])
    assert isinstance(out, ModelInput) and out.startswith(plain + "\n" + CONTEXT_SEPARATOR + "\n")
    pieces = out.split("\n" + CONTEXT_SEPARATOR + "\n")
    assert pieces[0] == plain and len(pieces) == 3
    assert pieces[1] == f"@Before\npublic void setUp() {{\n    {CLASS_PLACEHOLDER}.prepare();\n}}"   # no comment
    assert pieces[2] == "void helper() {\n    x.testFoo();\n}"          # a member access keeps its name
    assert model_input(rec(RAW), context=[]) == plain and model_input(rec(RAW), context=None) == plain


def test_names_comments_and_license_header_removed():
    out = model_input(rec(RAW))
    assert out == canonicalize(out)
    assert "testFoo()" not in out.replace("x.testFoo()", "")
    assert f"public void {METHOD_PLACEHOLDER}()" in out
    assert f'"start {METHOD_PLACEHOLDER} in {CLASS_PLACEHOLDER}"' in out
    assert f"{CLASS_PLACEHOLDER}.class" in out
    assert f"\n    {METHOD_PLACEHOLDER}();" in out           # unqualified (recursive) call renamed
    assert "x.testFoo()" in out and "Bar::testFoo" in out  # member accesses are other code
    assert '"testFooBar"' in out                           # not a whole-word mention
    assert "@Test(timeout = 100)" in out
    assert "ASF" not in out and "why" not in out and "javadoc" not in out


def test_annotation_named_like_the_class_is_kept():
    out = model_input(rec("@Test\npublic void f() { Test t = null; }", class_name="Test"))
    assert out.startswith("@Test\n") and f"{CLASS_PLACEHOLDER} t = null;" in out


def test_label_marker_in_code_is_refused():
    with pytest.raises(ValueError):
        model_input(rec('void f() { String s = "a[non_flaky]"; }'))


def test_keep_comments_keeps_comments_and_still_drops_license_and_names():
    out = model_input(rec(RAW), keep_comments=True)
    assert "ASF" not in out                                   # leading license header
    assert "{\n    // why\n" in out and "\n    /** javadoc */\n" in out
    assert canonicalize(strip_comments(out)) == model_input(rec(RAW))  # differs only by the comments
    assert model_input(rec(str(out)), keep_comments=True) == out       # idempotent


def test_keep_comments_puts_each_comment_on_its_own_line():
    code = "/**\n * Checks   testFoo of FooTest.\n */\nvoid testFoo() { f(); // done\n g(/* x */ 1); }"
    out = model_input(rec(code), keep_comments=True)
    assert out.startswith(f"/** * Checks {METHOD_PLACEHOLDER} of {CLASS_PLACEHOLDER}. */\nvoid {METHOD_PLACEHOLDER}()")
    assert "\n    // done\n" in out and "g(" in out and "1);" in out   # g(1) is not swallowed by // done
    assert tokenize(out) == tokenize(model_input(rec(code)))


def test_keep_comments_drops_only_leading_license_comments():
    code = "// Copyright 2020 X\n/** Checks the parser. */\nvoid f() { /* License: none */ }"
    out = model_input(rec(code, class_name=None), keep_comments=True)
    assert "Copyright" not in out and "/** Checks the parser. */" in out and "/* License: none */" in out


def test_model_input_is_idempotent():
    out = model_input(rec(RAW))
    assert model_input(rec(str(out))) == out


@pytest.mark.parametrize("name,expected", [
    ("ConsumerConfigTest.testClient", ("ConsumerConfigTest", "testClient")),
    ("b19048b72669fc0e96665b1b125dc1fda21f5993.testLookupBinding.2.", (None, "testLookupBinding")),
    ("schema.IndexPopulationIT.shutdown", ("IndexPopulationIT", "shutdown")),
    ("getNanoTime", (None, "getNanoTime")),
])
def test_split_flakebench_name(name, expected):
    assert split_flakebench_name(name) == expected


def test_models_refuse_plain_strings():
    with pytest.raises(TypeError):
        require_model_inputs(["public void f() {}"])
    assert require_model_inputs([model_input(rec(RAW))])
    codebert = pytest.importorskip("src.models.codebert")
    with pytest.raises(TypeError):
        codebert.encode(None, ["public void f() {}"])
    systemone = pytest.importorskip("src.models.systemone_client")
    with pytest.raises(TypeError):
        systemone.SystemOneClient.decide(object(), "public void f() {}", {})


def test_laya_refuses_plain_strings():
    laya = pytest.importorskip("src.models.laya_rlcd")
    with pytest.raises(TypeError):
        laya.build_item(None, {}, "public void f() {}", 1)


# ---- every record of both datasets (skipped when data/raw is absent) ----

def _load(name):
    path, loader = {"flakebench": (FLAKEBENCH_CSV, load_flakebench), "idoft": (IDOFT_CSV, load_idoft)}[name]
    if not Path(path).exists():
        pytest.skip(f"{path} not present")
    records = loader()
    return records, [model_input(r) for r in records]


@pytest.fixture(scope="module", params=["flakebench", "idoft"])
def dataset(request):
    return _load(request.param)


def _unqualified(toks, names):
    return [t for i, t in enumerate(toks) if t in names and (i == 0 or toks[i - 1] not in (".", "::", "@"))]


def test_no_input_contains_its_test_names(dataset):
    records, inputs = dataset
    bad = []
    for r, text in zip(records, inputs):
        names = set(stripped_names(r)) - {METHOD_PLACEHOLDER, CLASS_PLACEHOLDER}
        toks = tokenize(text)
        in_strings = [n for n in names for t in toks
                      if t[0] == '"' and re.search(rf"(?<![\w$]){re.escape(n)}(?![\w$])", t)]
        if _unqualified(toks, names) or in_strings:
            bad.append(r["test_id"])
    assert not bad, bad[:10]


# Scored tests whose own name reached every model in the frozen era, because `model_input` finds no
# top-level method declaration in them (results/names_in_input/names.md). Kept as they are; nothing else may join them.
FROZEN_ERA_NAME_KEPT = {"fb-00106", "fb-00238", "fb-03474", "reproflake-1080"}


@pytest.mark.parametrize("name", ["flakebench", "idoft", "reproflake"])
def test_no_scored_input_keeps_its_own_method_name(name):
    from src.data.datasets import REPROFLAKE_JSONL, load_reproflake
    from src.data.folds import load_folds
    path, loader = {"flakebench": (FLAKEBENCH_CSV, load_flakebench), "idoft": (IDOFT_CSV, load_idoft),
                    "reproflake": (REPROFLAKE_JSONL, load_reproflake)}[name]
    if not Path(path).exists():
        pytest.skip(f"{path} not present")
    scored = load_folds(name)["fold_of"]
    kept = set()
    for r in loader():
        if r["test_id"] not in scored:
            continue
        toks = tokenize(model_input(r))
        if METHOD_PLACEHOLDER not in toks and r.get("method_name") and _unqualified(toks, {r["method_name"]}):
            kept.add(r["test_id"])
    allowed = {t for t in FROZEN_ERA_NAME_KEPT if t in scored}
    assert kept == allowed, (sorted(kept - allowed), sorted(allowed - kept))


def test_a_test_without_a_top_level_declaration_keeps_its_name():
    toks = tokenize(model_input(rec("@Test\npublic class Test {\n public void testFoo() { x(); }\n}", class_name=None)))
    assert METHOD_PLACEHOLDER not in toks and _unqualified(toks, {"testFoo"})


def test_no_input_contains_a_label_marker(dataset):
    _, inputs = dataset
    assert not [t for t in inputs if any(m in t for m in LABEL_MARKERS)]


def test_no_input_contains_a_comment(dataset):
    _, inputs = dataset
    assert all(strip_comments(t) == t for t in inputs)


def test_keep_comments_differs_from_the_default_only_by_comments(dataset):
    records, inputs = dataset
    kept = [model_input(r, keep_comments=True) for r in records]
    assert all(canonicalize(strip_comments(k)) == t for k, t in zip(kept, inputs))
    assert all(canonicalize(k, keep_comments=True) == k for k in kept)
    assert not [k for k in kept if any(m in k for m in LABEL_MARKERS)]


def test_inputs_are_canonical_fixed_points(dataset):
    records, inputs = dataset
    assert all(canonicalize(t) == t for t in inputs)
    assert all(model_input({**r, "raw_code": str(t)}) == t for r, t in zip(records, inputs))


def test_idoft_fixed_twins_share_a_project():
    if not Path(IDOFT_CSV).exists():
        pytest.skip(f"{IDOFT_CSV} not present")
    records = load_idoft()
    twins = idoft_twins(records)
    assert len(twins) == 571                        # 569 by exact project name, plus 2 `struts` -> `Struts`
    project_of = {r["test_id"]: project_key(r["project"]) for r in records}
    assert split_groups(twins, project_of) == []   # so every project-disjoint split keeps them together
    exact = {r["test_id"]: r["project"] for r in records}
    assert len(split_groups(twins, exact)) == 2     # exact names would split the two Struts twins


def test_length_features():
    from src.features.length import length_features
    text = "@Test\npublic void f() {\n    if (x) {\n        assertEquals(1, y);\n    }\n    assert z;\n    Assert.assertTrue(w);\n}"
    n_tokens = len(tokenize(text))
    assert length_features(text) == pytest.approx([math.log1p(n_tokens), 8, 2, 3])


@pytest.mark.parametrize("text,expected", [
    # test_annotation starts_with_at top_level_methods type_declaration ends_with_brace access_modifier_first
    ("@Test\npublic void testMethod() {\n    f();\n}", [1, 1, 1, 0, 1, 1]),
    ("@org.junit.Test(timeout = 5)\nvoid testMethod() throws IOException, X {\n}", [1, 1, 1, 0, 1, 0]),
    ("public void a() {\n}\nprivate int b(List<List<String>> x) {\n    return 1;\n}", [0, 0, 2, 0, 1, 1]),
    ("@Test\npublic class TestClass {\n    void m() {\n    }\n}", [1, 1, 0, 1, 1, 1]),
    ("x.class.getName();", [0, 0, 0, 0, 0, 0]),
    ("@interface A {\n}", [0, 1, 0, 1, 1, 0]),
])
def test_boundary_features(text, expected):
    from src.features.boundary import boundary_features
    assert boundary_features(text) == expected
