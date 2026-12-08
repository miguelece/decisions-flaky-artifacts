"""Java source trimming and canonical formatting.

Every input is canonicalized (tokenized and laid out deterministically; ADR 0001). `canonicalize`
rebuilds every test's layout from its token sequence so surface formatting cannot carry the label.
"""
import re

_BLANK_RUNS = re.compile(r"\n\s*\n+")

_TOKEN = re.compile(r'''
    (?P<text>"""[\s\S]*?(?<!\\)""")
  | (?P<str>"(?:\\.|[^"\\\n])*")
  | (?P<chr>'(?:\\.|[^'\\\n])+')
  | (?P<num>(?:0[xX][0-9a-fA-F_]+|0[bB][01_]+|(?:\d[\d_]*)?\.?\d[\d_]*(?:[eE][+-]?\d+)?)[lLfFdD]?)
  | (?P<id>[A-Za-z_$][\w$]*)
  | (?P<op>>>>=|<<=|>>=|>>>|\.\.\.|->|::|\+\+|--|&&|\|\||[=!<>+\-*/%&|^]=|<<|[{}()\[\];,.@=<>!~?:+\-*/&|^%])
  | (?P<ws>\s+)
''', re.VERBOSE)

_KEYWORD_PAREN = {"if", "for", "while", "switch", "catch", "synchronized", "return", "try", "throw", "assert", "new"}
_NO_SPACE_BEFORE = {")", "]", ";", ",", ".", "::", "++", "--", "..."}
_NO_SPACE_AFTER = {"(", "[", ".", "::", "@"}


def strip_comments(src: str) -> str:
    """Remove // line comments and /* */ block comments (Javadoc and license headers included).

    A small scanner, not a regex, so comment markers inside "strings", 'c'har literals and
    \"\"\"text blocks\"\"\" survive (e.g. "http://example.com"). Blank-line runs left behind are collapsed
    and trailing whitespace is dropped.
    """
    out, i, n = [], 0, len(src)
    while i < n:
        c = src[i]
        if src.startswith('"""', i):                      # text block
            j = src.find('"""', i + 3)
            while j != -1 and src[j - 1] == "\\":
                j = src.find('"""', j + 1)
            j = n if j == -1 else j + 3
            out.append(src[i:j]); i = j
        elif c == '"' or c == "'":                        # string / char literal
            j = i + 1
            while j < n and src[j] != c and src[j] != "\n":
                j += 2 if src[j] == "\\" else 1
            j = min(j + 1, n)
            out.append(src[i:j]); i = j
        elif src.startswith("//", i):
            j = src.find("\n", i)
            i = n if j == -1 else j                       # keep the newline
        elif src.startswith("/*", i):
            j = src.find("*/", i + 2)
            i = n if j == -1 else j + 2
            out.append(" ")                               # avoid gluing tokens: a/**/b -> a b
        else:
            out.append(c); i += 1
    text = "".join(out)
    text = "\n".join(line.rstrip() for line in text.split("\n"))
    return _BLANK_RUNS.sub("\n", text).strip()


def find_comments(src: str):
    """[(kind, start, end)] for every comment, kind in {"line", "block", "javadoc"}.

    The same scan as `strip_comments` (literals and text blocks skipped), so removing these spans is what
    `strip_comments` removes. Javadoc is a block comment opening with `/**` (but not the empty `/**/`).
    """
    out, i, n = [], 0, len(src)
    while i < n:
        c = src[i]
        if src.startswith('"""', i):
            j = src.find('"""', i + 3)
            while j != -1 and src[j - 1] == "\\":
                j = src.find('"""', j + 1)
            i = n if j == -1 else j + 3
        elif c == '"' or c == "'":
            j = i + 1
            while j < n and src[j] != c and src[j] != "\n":
                j += 2 if src[j] == "\\" else 1
            i = min(j + 1, n)
        elif src.startswith("//", i):
            j = src.find("\n", i)
            j = n if j == -1 else j
            out.append(("line", i, j)); i = j
        elif src.startswith("/*", i):
            j = src.find("*/", i + 2)
            j = n if j == -1 else j + 2
            doc = src.startswith("/**", i) and not src.startswith("/**/", i)
            out.append(("javadoc" if doc else "block", i, j)); i = j
        else:
            i += 1
    return out


_LICENSE = re.compile(r"copyright|licen[cs]e|SPDX-License-Identifier", re.IGNORECASE)


def is_comment(tok: str) -> bool:
    return tok.startswith("//") or tok.startswith("/*")


def tokenize(src: str, keep_comments: bool = False):
    """Java tokens (comments and whitespace dropped). Unknown characters become single tokens.

    With `keep_comments` (the Javadoc comparison), each comment is one token with its whitespace runs collapsed to single
    spaces, so the comment's own layout carries nothing. A license header, any comment before the first
    code token that mentions a copyright or licence, is still dropped (so is a leading Javadoc that does).
    """
    if not keep_comments:
        return _code_tokens(strip_comments(src))
    out, pos, leading = [], 0, True
    for _, start, end in find_comments(src):
        code = _code_tokens(src[pos:start])
        out += code
        leading = leading and not code
        text = " ".join(src[start:end].split())
        if not (leading and _LICENSE.search(text)):
            out.append(text)
        pos = end
    return out + _code_tokens(src[pos:])


def _code_tokens(src: str):
    """Tokens of comment-free source."""
    out, i = [], 0
    while i < len(src):
        m = _TOKEN.match(src, i)
        if not m:
            out.append(src[i]); i += 1
            continue
        if m.lastgroup != "ws":
            out.append(m.group())
        i = m.end()
    return out


def token_offsets(src):
    """[(token, start, end)] in `src` for the code tokens `tokenize(src)` yields (comments skipped)."""
    out, pos = [], 0
    for _, cs, ce in find_comments(src) + [(None, len(src), len(src))]:
        i = pos
        while i < cs:
            m = _TOKEN.match(src, i, cs)
            if not m:
                out.append((src[i], i, i + 1)); i += 1
                continue
            if m.lastgroup != "ws":
                out.append((m.group(), m.start(), m.end()))
            i = m.end()
        pos = ce
    return out


def method_spans(toks, name):
    """(start, end) token spans of every declaration of method `name`: from the first annotation or
    modifier after the previous member to its closing brace."""
    spans = []
    for i in range(1, len(toks) - 1):
        if toks[i] != name or toks[i + 1] != "(" or toks[i - 1] in (".", "new", "=", "(", ",", "return", "::"):
            continue
        depth, j = 0, i + 1
        while j < len(toks):
            depth += toks[j] == "("
            depth -= toks[j] == ")"
            j += 1
            if depth == 0:
                break
        while j < len(toks) and toks[j] not in ("{", ";"):
            j += 1                                           # throws clause
        if j >= len(toks) or toks[j] != "{":
            continue
        depth, k = 0, j
        while k < len(toks):
            depth += toks[k] == "{"
            depth -= toks[k] == "}"
            k += 1
            if depth == 0:
                break
        s = i - 1
        while s > 0 and toks[s - 1] not in ("{", "}", ";"):
            s -= 1
        spans.append((s, k))
    return spans


def canonicalize(src: str, keep_comments: bool = False) -> str:
    """Comment-free code re-laid out from its tokens: one space between tokens except around
    brackets, dots and separators; a line break after `;` (outside parentheses), `{`, `}` and
    top-level annotations; 4-space indentation by brace depth. Same tokens -> same text.
    With `keep_comments`, every kept comment sits on its own line (see `tokenize`)."""
    return layout(tokenize(src, keep_comments))


def layout(toks) -> str:
    """The canonical text of a token sequence (see `canonicalize`)."""
    lines, cur, depth, paren = [], [], 0, 0

    def flush():
        if cur:
            lines.append("    " * depth + "".join(cur))
            cur.clear()

    def emit(tok):
        if is_comment(tok):                 # own line, so a // comment never swallows code
            flush()
            cur.append(tok)
            flush()
            return
        if cur:
            prev = cur[-1]
            glue = (tok in _NO_SPACE_BEFORE or prev in _NO_SPACE_AFTER
                    or (tok in ("(", "[") and prev not in _KEYWORD_PAREN and re.match(r"[\w$>\]]", prev[-1])))
            merged = _TOKEN.match(prev + tok) if glue else None      # `+` `++` must not become `+++`
            if not glue or (merged and merged.end() != len(prev)):
                cur.append(" ")
        cur.append(tok)

    i = 0
    while i < len(toks):
        t = toks[i]
        if t == "{":
            emit(t); flush(); depth += 1
        elif t == "}":
            flush(); depth = max(0, depth - 1); emit(t)
            nxt = toks[i + 1] if i + 1 < len(toks) else None
            if nxt not in (")", ";", ",", "else", "catch", "finally", "while"):
                flush()
        elif t == ";":
            emit(t)
            if paren == 0:
                flush()
        elif t == "@" and paren == 0 and i + 1 < len(toks) and toks[i + 1] != "interface":
            # annotation: @Name[.Name]*[(args)] -> own line when at statement level
            j = i + 2
            while j + 1 < len(toks) and toks[j] == ".":
                j += 2
            if j < len(toks) and toks[j] == "(":
                k, d = j, 0
                while k < len(toks):
                    d += toks[k] == "("
                    d -= toks[k] == ")"
                    k += 1
                    if d == 0:
                        break
                j = k
            flush()
            for tok in toks[i:j]:
                emit(tok)
            flush()
            i = j
            continue
        else:
            if t == "(":
                paren += 1
            elif t == ")":
                paren = max(0, paren - 1)
            emit(t)
        i += 1
    flush()
    return "\n".join(lines)
