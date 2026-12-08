"""Six hand-built surface features of the test code (how the snippet begins and ends), used with the length features
in a logistic-regression baseline. Computed with this repo's tokenizer (`src/data/java.py::tokenize`) on model input,
which has no comments.
"""
import re

from src.data.java import tokenize

BOUNDARY_FEATURES = ("test_annotation", "starts_with_at", "top_level_methods", "type_declaration", "ends_with_brace",
                     "access_modifier_first")
KEYWORDS = frozenset("""abstract assert boolean break byte case catch char class const continue default do
double else enum extends final finally float for goto if implements import instanceof int interface long
native new package private protected public return short static strictfp super switch synchronized this
throw throws transient try void volatile while _""".split())
PRIMITIVES = frozenset("boolean byte char short int long float double".split())
_ID = re.compile(r"[^\W\d][\w$]*$|\$[\w$]*$")


class _Tokens:
    def __init__(self, toks):
        self.text = toks
        self.n = len(toks)
        self.is_id = [bool(_ID.match(t)) for t in toks]

    def group_end(self, i):
        """Index of the token closing the balanced group opened at i (last index if unmatched)."""
        opener = self.text[i]
        closer = {"(": ")", "{": "}", "<": ">"}[opener]
        level = 0
        for j in range(i, self.n):
            x = self.text[j]
            if x == opener:
                level += 1
            elif opener == "<" and x in (">", ">>", ">>>"):
                level -= len(x)
                if level <= 0:
                    return j
            elif x == closer:
                level -= 1
                if level == 0:
                    return j
        return self.n - 1

    def qualified_name_end(self, i):
        if i >= self.n or not self.is_id[i]:
            return None
        j = i + 1
        while j + 1 < self.n and self.text[j] == "." and self.is_id[j + 1]:
            j += 2
        return j

    def annotation_span(self, i):
        """(end, identifiers of the name) of the annotation span starting at i, or None."""
        if self.text[i] != "@":
            return None
        end = self.qualified_name_end(i + 1)
        if end is None or (end == i + 2 and self.text[i + 1] == "interface"):
            return None
        names = self.text[i + 1:end:2]
        if end < self.n and self.text[end] == "(":
            end = self.group_end(end) + 1
        return end, names

    def depths(self):
        d, before = 0, []
        for x in self.text:
            before.append(d)
            if x == "{":
                d += 1
            elif x == "}":
                d = max(0, d - 1)
        return before

    def is_method_header(self, k):
        if (k == 0 or k + 1 >= self.n or not self.is_id[k] or self.text[k] in KEYWORDS
                or self.text[k + 1] != "("):
            return False
        prev = self.text[k - 1]
        if not ((self.is_id[k - 1] and prev not in KEYWORDS) or prev == "void" or prev in PRIMITIVES
                or prev in (">", ">>", ">>>", "]")):
            return False
        j = self.group_end(k + 1) + 1
        if j < self.n and self.text[j] == "throws":
            j += 1
            while True:
                end = self.qualified_name_end(j)
                if end is None:
                    return False
                j = end
                if j < self.n and self.text[j] == "<":
                    j = self.group_end(j) + 1
                if j < self.n and self.text[j] == ",":
                    j += 1
                    continue
                break
        return j < self.n and self.text[j] == "{"


def boundary_features(text):
    """The six `BOUNDARY_FEATURES` of `text`, in that order."""
    tk = _Tokens(tokenize(text))
    v = tk.text
    spans = [tk.annotation_span(i) for i in range(tk.n)]
    depth = tk.depths()
    after = 0
    while after < tk.n and spans[after] is not None:
        after = spans[after][0]
    return [
        int(any(s is not None and s[1][-1] == "Test" for s in spans)),
        int(tk.n > 0 and v[0] == "@"),
        sum(1 for j in range(tk.n) if depth[j] == 0 and tk.is_method_header(j)),
        int(any(tk.is_id[j] and v[j] in ("class", "interface", "enum") and (j == 0 or v[j - 1] != ".")
                for j in range(tk.n))),
        int(tk.n > 0 and v[-1] == "}"),
        int(after < tk.n and v[after] in ("public", "protected", "private")),
    ]
