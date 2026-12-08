from pathlib import Path

import pytest

from src.data.java import _BLANK_RUNS, canonicalize, find_comments, strip_comments, tokenize


def test_strip_keeps_comment_markers_inside_literals():
    src = 'class A { String u = "http://x/*y*/"; char c = \'/\'; } // tail'
    assert strip_comments(src) == 'class A { String u = "http://x/*y*/"; char c = \'/\'; }'


def test_strip_removes_license_header_and_javadoc():
    src = "/* Licensed to ASF */\n/** doc */\n@Test\npublic void f() {\n\n\n  x(); }"
    assert strip_comments(src) == "@Test\npublic void f() {\n  x(); }"


def test_strip_keeps_text_block_contents():
    src = 'String t = """\n  // kept\n  """;'
    assert strip_comments(src) == src


def test_fully_commented_out_test_becomes_empty():
    assert canonicalize("//  @Test\n//  public void f() {\n//    g();\n//  }\n") == ""


RAW_STYLE = """    @Test(expected = IllegalArgumentException.class)
  public void testConstructor4() throws IOException {
\tnew OffsetRange(-3, 100); // x
    for(int i=0;i<3;i++){ if(x){ y(); } else { z("a // b"); } }
  }
"""
REFORMATTED_STYLE = """@Test(expected=IllegalArgumentException.class)
public void testConstructor4() throws IOException
{
    new OffsetRange( -3, 100 );
    for (int i = 0; i < 3; i++) {
        if (x) {
            y();
        } else {
            z("a // b");
        }
    }
}"""


def test_canonicalize_is_formatting_invariant():
    # Same tokens, different layout must give identical text.
    assert canonicalize(RAW_STYLE) == canonicalize(REFORMATTED_STYLE)


def test_canonicalize_layout_carries_no_raw_whitespace_signal():
    out = canonicalize(RAW_STYLE)
    assert "\t" not in out and not out.endswith("\n") and not out.startswith(" ")
    lines = out.split("\n")
    assert lines[0] == "@Test(expected = IllegalArgumentException.class)"
    assert lines[1] == "public void testConstructor4() throws IOException {"
    assert all((len(l) - len(l.lstrip(" "))) % 4 == 0 for l in lines)


def test_canonicalize_is_idempotent():
    once = canonicalize(RAW_STYLE)
    assert canonicalize(once) == once


def test_canonicalize_preserves_token_sequence():
    assert tokenize(canonicalize(RAW_STYLE)) == tokenize(RAW_STYLE)


def test_layout_never_glues_tokens_into_new_ones():
    src = 'String s = "test" + ++counter + i-- - --j;'
    out = canonicalize(src)
    assert tokenize(out) == tokenize(src)
    assert canonicalize(out) == out


def test_find_comments_kinds_and_literals():
    src = ('/** doc */\n@Test /**/ void f() { /* b */ x("http://a/*b*/"); // tail\n'
           " char c = '/'; String t = \"\"\"\n // kept\n \"\"\"; }")
    found = [(k, src[a:b]) for k, a, b in find_comments(src)]
    assert found == [("javadoc", "/** doc */"), ("block", "/**/"), ("block", "/* b */"), ("line", "// tail")]
    assert find_comments("int x = 1;") == []


def _whitespace(text):
    """strip_comments's whitespace step alone."""
    return _BLANK_RUNS.sub("\n", "\n".join(line.rstrip() for line in text.split("\n"))).strip()


def _remove(src, spans):
    out, last = [], 0
    for _, a, b in spans:
        out.append(src[last:a]); out.append(" "); last = b
    return "".join(out) + src[last:]


@pytest.mark.parametrize("dataset", ["flakebench", "idoft"])
def test_find_comments_agrees_with_strip_comments_on_every_record(dataset):
    from src.data.datasets import FLAKEBENCH_CSV, IDOFT_CSV, load_flakebench, load_idoft
    path, load = {"flakebench": (FLAKEBENCH_CSV, load_flakebench), "idoft": (IDOFT_CSV, load_idoft)}[dataset]
    if not Path(path).exists():
        pytest.skip("data/raw absent")
    for r in load():
        src = r["raw_code"]
        assert _whitespace(_remove(src, find_comments(src))) == strip_comments(src), r["test_id"]
