"""Final-report X2: the sample and the two edited versions of each test (results/extensions/PREREG.md, X2).

Sample: FlakeBench's flaky tests in the frozen folds whose labelled category has its mapped cue (C2's `PAIRS`, the
frozen list `cues-v1`) in the model input. Per test, on the model-input text:
  cue      every body line touched by a match of the mapped cue's pattern is deleted;
  control  as many body lines that touch no cue pattern at all are deleted, drawn with a fixed seed.
Body lines are the lines between the signature and the method's last brace; a line holding only punctuation is never
a control line. A test is left out, and counted by reason, when the cue can't be removed from its body (it also sits on
the signature), nothing would be left of its body, or it has too few control lines.

Each edited text is sent as the `raw_code` of a copy of the record, through `model_input` like every other input; the
original text must come back unchanged from that route (`check_route`), so the variants differ by the deletion alone.
"""
import importlib.util
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data.inputs import METHOD_PLACEHOLDER, model_input

SEED = 20261204
WORD = re.compile(r"\w")


def _load(name):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def touched(text, pattern):
    """0-based numbers of the lines any match of `pattern` touches."""
    out = set()
    for m in re.finditer(pattern, text):
        first = text.count("\n", 0, m.start())
        out |= set(range(first, first + m.group(0).count("\n") + 1))
    return out


def body(lines):
    """Line numbers of the method's body: after the line that opens the declared method, before the last brace line.
    None when there is no such body (an abstract or one-line method)."""
    sig = next((i for i, l in enumerate(lines) if f"{METHOD_PLACEHOLDER}(" in l), None)
    if sig is None:
        return None
    start = next((i for i in range(sig, len(lines)) if lines[i].rstrip().endswith("{")), None)
    end = max((i for i, l in enumerate(lines) if l.strip().startswith("}")), default=None)
    if start is None or end is None or end <= start:
        return None
    return list(range(start + 1, end))


def edit(text, pattern, patterns, rng):
    """{"cue": text, "control": text, "deleted": n} or {"drop": reason}. `pattern` is the mapped cue's; `patterns` every
    cue's."""
    lines = text.split("\n")
    inner = body(lines)
    if inner is None:
        return {"drop": "no method body"}
    hit = touched(text, pattern)
    cut = sorted(hit & set(inner))
    if hit - set(inner) or not cut:
        return {"drop": "cue outside the body"}
    if not any(WORD.search(lines[i]) for i in inner if i not in cut):
        return {"drop": "empty body"}
    any_cue = set().union(*(touched(text, p) for p in patterns))
    pool = [i for i in inner if i not in any_cue and WORD.search(lines[i])]
    if len(pool) < len(cut):
        return {"drop": "too few control lines"}
    ctrl = set(int(pool[i]) for i in rng.choice(len(pool), len(cut), replace=False))
    keep = lambda gone: "\n".join(l for i, l in enumerate(lines) if i not in gone)
    out = {"cue": keep(set(cut)), "control": keep(ctrl), "deleted": len(cut)}
    if re.search(pattern, out["cue"]):
        return {"drop": "cue left after deletion"}
    return out


def edited_record(record, text):
    """A copy of `record` whose model input is `text` laid out again."""
    return {**record, "raw_code": text}


def check_route(record):
    """Whether the original model input comes back unchanged when it is sent as a record's code."""
    t = str(model_input(record))
    return str(model_input(edited_record(record, t))) == t


def sample(F5, C2, by_id, ids):
    """[{test_id, label, cue, read}] over the flaky FlakeBench tests `ids` in test-id order."""
    pairs, read = dict(C2.PAIRS), C2.read_ids()
    out = []
    for t in sorted(ids):
        lab = by_id[t]["category"]
        if lab in pairs and any(name == pairs[lab] for name, _ in F5.cues(str(model_input(by_id[t])))):
            out.append({"test_id": t, "label": lab, "cue": pairs[lab], "read": t in read})
    return out


def build(F5, rows, by_id, seed=SEED):
    """The sample's edits, {test_id: edit(...)}, one generator per test so a test's control does not depend on others."""
    patterns = dict(F5.CUES)
    out = {}
    for i, r in enumerate(rows):
        text = str(model_input(by_id[r["test_id"]]))
        e = edit(text, patterns[r["cue"]], list(patterns.values()), np.random.default_rng([seed, i]))
        if "drop" not in e:
            for k in ("cue", "control"):
                sent = str(model_input(edited_record(by_id[r["test_id"]], e[k])))
                if k == "cue" and re.search(patterns[r["cue"]], sent):
                    e = {"drop": "cue left after deletion"}
                    break
                e[f"{k}_sent"] = sent
        out[r["test_id"]] = e
    return out
