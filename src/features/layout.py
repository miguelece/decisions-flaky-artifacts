"""Whitespace-only (layout) features: indentation statistics, tabs, blank lines, trailing newline and spacing
habits, never identifiers. Computed on raw text, they ask whether formatting alone predicts the label."""
import re

import numpy as np

LAYOUT_FEATURES = ("indent_first", "indent_second", "indent_min_rest", "indent_mean", "indent_max", "step2_share",
                   "step4_share", "step8_share", "has_tab", "has_cr", "ends_newline", "starts_indented",
                   "has_blank_line", "trailing_ws_share", "keyword_paren_glued", "brace_glued", "spaced_assign")


def layout_features(code):
    lines = code.split("\n")
    ind = [len(l) - len(l.lstrip(" \t")) for l in lines if l.strip()]
    ind = ind or [0]
    second = ind[1] if len(ind) > 1 else 0
    steps = np.diff(ind) if len(ind) > 1 else np.array([0])
    return [
        ind[0], second, min(ind[1:] or [0]), float(np.mean(ind)), float(np.max(ind)),
        float(np.mean(np.abs(steps) == 2)), float(np.mean(np.abs(steps) == 4)), float(np.mean(np.abs(steps) == 8)),
        "\t" in code, "\r" in code, code.endswith("\n"), code.startswith((" ", "\t")),
        bool(re.search(r"\n[ \t]*\n", code)), float(np.mean([l != l.rstrip() for l in lines])),
        len(re.findall(r"\b(if|for|while|catch)\(", code)) / max(1, len(re.findall(r"\b(if|for|while|catch)\b", code))),
        len(re.findall(r"\)\{", code)) / max(1, code.count("{")),
        len(re.findall(r" = ", code)) / max(1, code.count("=")),
    ]
