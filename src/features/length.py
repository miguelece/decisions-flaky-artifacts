"""Length-only features (the length baselines): computed from model input, so they see only tokens."""
import math
import re

from src.data.java import tokenize

LENGTH_FEATURES = ("log_tokens", "lines", "max_nesting", "assertions")
_ASSERT = re.compile(r"assert\w*$")


def length_features(text):
    """[log(1 + Java tokens), line count, maximum brace depth, assertion calls and `assert` statements]."""
    toks = tokenize(text)
    depth = deepest = 0
    for t in toks:
        if t == "{":
            depth += 1
            deepest = max(deepest, depth)
        elif t == "}":
            depth -= 1
    assertions = sum(1 for i, t in enumerate(toks)
                     if _ASSERT.match(t) and (t == "assert" or (i + 1 < len(toks) and toks[i + 1] == "(")))
    return [math.log1p(len(toks)), text.count("\n") + 1 if text else 0, deepest, assertions]
