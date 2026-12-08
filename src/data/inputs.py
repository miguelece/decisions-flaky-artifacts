"""The one path from a dataset record to model text.

Every model input is canonical, comment-free code with the test's own name removed, so that surface
formatting and test names cannot carry the label (IDoFT's names carry `[non_flaky]`).
Models accept only `ModelInput` strings, which only `model_input` makes, and check it with
`require_model_inputs`.

Name stripping (ADR 0004, 2026-10-13): the method the code declares at top level and the test class are
renamed to `testMethod` and `TestClass` wherever they appear unqualified (declaration, recursion,
`Foo.class`) and as whole words inside string literals. Member accesses (`obj.close()`, `X::close`)
are calls into other code and are kept. The record's metadata method name is renamed too when it is
the declared one; FlakeBench's metadata sometimes names an inner method (`run`, `call`), which stays.
"""
import re

from .java import is_comment, layout, tokenize

METHOD_PLACEHOLDER = "testMethod"
CLASS_PLACEHOLDER = "TestClass"
LABEL_MARKERS = ("[non_flaky]", "[flaky]")
CONTEXT_SEPARATOR = "// ---"           # the context experiment: the one line between the test and each piece of its context

_ID = re.compile(r"[A-Za-z_$][\w$]*$")
_QUALIFIERS = {".", "::", "@"}
# A name followed by "(" after one of these is a call or an expression, not a declaration.
_NOT_DECL_BEFORE = {".", "::", "@", "new", "=", "return", "throw", "(", ",", "!", "&&", "||", "?", ":", "+", "-"}
_STATEMENT_KEYWORDS = {"if", "for", "while", "switch", "catch", "synchronized", "return", "super", "this",
                       "try", "assert"}


class ModelInput(str):
    """Text made by `model_input`. Models refuse plain strings."""


def declared_index(toks):
    """Token index of the name of the first method declared at brace depth 0, or None."""
    depth = 0
    for i, t in enumerate(toks):
        if t == "{":
            depth += 1
        elif t == "}":
            depth -= 1
        elif (depth == 0 and i > 0 and i + 1 < len(toks) and toks[i + 1] == "(" and _ID.match(t)
              and t not in _STATEMENT_KEYWORDS and toks[i - 1] not in _NOT_DECL_BEFORE):
            return i
    return None


def declared_method(toks):
    """The first method declared at brace depth 0 (the test itself), or None."""
    i = declared_index(toks)
    return None if i is None else toks[i]


def _is_string(tok):
    return tok[0] == '"'


def _rename(toks, names):
    """Replace unqualified tokens in `names` and whole-word mentions inside string literals and comments."""
    words = [(re.compile(rf"(?<![\w$]){re.escape(n)}(?![\w$])"), p) for n, p in names.items()]
    out = []
    for i, t in enumerate(toks):
        if t in names and (i == 0 or toks[i - 1] not in _QUALIFIERS):
            t = names[t]
        elif _is_string(t) or is_comment(t):
            for pat, p in words:
                t = pat.sub(p, t)
        out.append(t)
    return out


def stripped_names(record, toks=None):
    """{name: placeholder} that `model_input` removes from this record's code."""
    toks = tokenize(record["raw_code"]) if toks is None else toks
    declared = declared_method(toks)
    names = {}
    if record.get("class_name"):
        names[record["class_name"]] = CLASS_PLACEHOLDER
    if declared:
        names[declared] = METHOD_PLACEHOLDER
    return names


def model_input(record, keep_comments=False, context=None):
    """Canonical, comment-free, name-free text of `record["raw_code"]`.

    `keep_comments=True` is the Javadoc comparison's comments-kept arm only (project decision, 2026-10-14): the same text plus each
    comment on its own line (`java.tokenize`), license headers still dropped, and the test's names
    replaced inside comments as inside string literals. Every other experiment uses the default.

    `context` is the context experiment's: source pieces (the test's setup, then its callees in call order) that
    follow the test method, each canonicalized the same way, with the test's own names replaced in it too,
    and each after one `CONTEXT_SEPARATOR` line. The test method comes first and is unchanged, so cutting the
    text from the end to a token budget never touches it.
    """
    toks = tokenize(record["raw_code"], keep_comments)
    names = stripped_names(record, [t for t in toks if not is_comment(t)])
    parts = [layout(_rename(toks, names))]
    parts += [layout(_rename(tokenize(piece, keep_comments), names)) for piece in context or ()]
    text = f"\n{CONTEXT_SEPARATOR}\n".join(p for p in parts if p)
    for marker in LABEL_MARKERS:
        if marker in text:
            raise ValueError(f"{record['test_id']}: label marker {marker} in model input")
    return ModelInput(text)


def require_model_inputs(texts):
    """Raise unless every text came from `model_input`. Returns the texts as a list."""
    texts = list(texts)
    for t in texts:
        if not isinstance(t, ModelInput):
            raise TypeError(f"model input must come from src.data.inputs.model_input, got {type(t).__name__}")
    return texts
