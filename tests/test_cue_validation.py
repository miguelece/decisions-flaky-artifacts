"""Final-report C2: the freeze check, precision and recall on a hand-built table, weights, the published cue table in
docs/cues.md against CUES, its examples, and the saved report's consistency and wording."""
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


C2 = _load("cue_validation")
OUT = ROOT / "results" / "cue_validation"
DOC = ROOT / "docs" / "cues.md"
WORDS = ("issue", "T4", "A22")


@pytest.fixture(scope="module")
def F5():
    return _load("examples")


def _has_tag():
    return subprocess.run(["git", "rev-parse", "--verify", "-q", "cues-v1^{commit}"], cwd=ROOT,
                          capture_output=True).returncode == 0


@pytest.mark.skipif(not _has_tag(), reason="no cues-v1 tag (not a git clone, or tags not fetched)")
def test_freeze_check_passes_on_the_tag_and_stops_on_a_change():
    rec = C2.check_frozen()
    assert rec["tag"] == "cues-v1" and len(rec["commit"]) == 40
    src = (ROOT / C2.F5_PATH).read_text(encoding="utf-8")
    changed = src.replace(r"\bThread\.sleep\b|", r"\bThread\.sleep\b|\bpark\s*\(|", 1)
    assert changed != src
    with pytest.raises(SystemExit):
        C2.check_frozen(head_source=changed, tagged_source=src)
    tagger = src.replace("out.append((name, m.group(0).strip()", "out.append((name, m.group(0)", 1)
    assert tagger != src
    with pytest.raises(SystemExit):                                    # the tagger is frozen too, not only the list
        C2.check_frozen(head_source=tagger, tagged_source=src)


NAMES = ["sleep or wait", "clock or date", "hash-based or unordered iteration", "shared static state", "threads",
         "network or file I/O", "nothing visible in the test"]


def _table():
    """Nine flaky tests: async wait x4 (3 tagged sleep), time x2 (1 tagged clock), unordered x1, concurrency x1, and a
    test order dependency tagged sleep, so sleep's tag share (5/9) differs from async wait's label share (4/9)."""
    labels = np.array(["async wait"] * 4 + ["time"] * 2 + ["unordered collections", "concurrency",
                                                             "test order dependency"])
    tags = [{"sleep or wait"}, {"sleep or wait", "threads"}, {"sleep or wait"}, set(), {"clock or date"},
            {"sleep or wait"}, {"hash-based or unordered iteration"}, {"threads"}, {"sleep or wait"}]
    T = np.array([[n in t for n in NAMES[:-1]] + [not t] for t in tags])
    return T, labels


def test_precision_recall_share_on_a_hand_built_table():
    T, labels = _table()
    s = C2.stats(T, NAMES, labels, np.ones(len(labels)))
    assert s["sleep or wait|precision"] == 3 / 5                      # 5 tagged, 3 async wait
    assert s["sleep or wait|recall"] == 3 / 4                         # 4 async wait, 3 tagged
    assert s["sleep or wait|label_share"] == 4 / 9
    assert s["sleep or wait|precision_minus_share"] == pytest.approx(3 / 5 - 4 / 9)
    assert s["sleep or wait|tag_share"] == 5 / 9
    assert s["clock or date|precision"] == 1 and s["clock or date|recall"] == 1 / 2
    assert s["threads|precision"] == 1 / 2 and s["threads|recall"] == 1
    assert s["nothing|async wait"] == 1 / 4 and s["nothing|time"] == 0


def test_weights_count_tests_as_often_as_drawn():
    T, labels = _table()
    w = np.array([2, 0, 1, 1, 1, 0, 1, 1, 3], float)
    s = C2.stats(T, NAMES, labels, w)
    dup = np.repeat(np.arange(len(labels)), w.astype(int))
    d = C2.stats(T[dup], NAMES, labels[dup], np.ones(len(dup)))
    assert s == pytest.approx(d)
    assert C2.ratio(np.ones(3, bool), np.zeros(3, bool), np.ones(3)) is None


def test_counts_and_tag_matrix(F5):
    texts = ["Thread.sleep(10); new HashSet<>();", "int x = 1;"]
    T = C2.tag_matrix(texts, F5.cues, NAMES)
    assert T[0].tolist() == [True, False, True, False, False, False, False]
    assert T[1].tolist() == [False] * 6 + [True]
    c = C2.counts(T, NAMES, np.array(["async wait", "time"]))
    assert c["async wait"]["tests"] == 1 and c["time"]["nothing visible in the test"] == 1


def test_published_table_matches_cues(F5):
    doc = DOC.read_text(encoding="utf-8")
    block = doc[doc.index("```text") + len("```text"):doc.index("```", doc.index("```text") + 7)]
    lines = [x for x in block.strip().splitlines()]
    pairs = [(lines[i], lines[i + 1]) for i in range(0, len(lines), 3)]
    assert pairs == [(n, p) for n, p in F5.CUES]                       # names, order and patterns, exactly
    assert "cues-v1" in doc and "5735451" in doc


def test_published_examples_tag_their_own_category_only(F5):
    doc = DOC.read_text(encoding="utf-8")
    rows = [r for r in doc.splitlines() if r.startswith("| ") and not r.startswith("| Category") and "---" not in r]
    assert len(rows) == 6
    for r in rows:
        cells = [c.strip() for c in r.strip("|").split("|")]
        name, example = cells[0], re.findall(r"`([^`]*)`", cells[-1])[0]
        assert [c for c, _ in F5.cues(example)] == [name], (name, example)


@pytest.mark.skipif(not (OUT / "cue_validation.json").exists(), reason="C2 not run yet")
def test_saved_report_is_consistent():
    res = json.loads((OUT / "cue_validation.json").read_text(encoding="utf-8"))
    md = (OUT / "cue_validation.md").read_text(encoding="utf-8")
    assert res["freeze"]["tag"] == "cues-v1" and res["freeze"]["commit"].startswith("5735451")
    a, u = res["arms"]["all"], res["arms"]["unread"]
    assert a["n"] == 276 and u["n"] == 276 - res["n_read_flaky"]
    assert sum(a["labels"].values()) == a["n"] and sum(c["tests"] for c in a["counts"].values()) == a["n"]
    for arm in (a, u):
        for lab, cue in C2.PAIRS:
            both = arm["counts"][lab][cue]
            tagged = sum(c[cue] for c in arm["counts"].values())
            assert arm["stats"][cue + "|precision"]["point"] == pytest.approx(both / tagged)
            assert arm["stats"][cue + "|recall"]["point"] == pytest.approx(both / arm["counts"][lab]["tests"])
    assert res["a28_kappa"]["point"] == pytest.approx(-0.009162212813215956)
    assert res["paragraph"] in md and res["paragraph"] == C2.paragraph(res)
    for path in (OUT / "cue_validation.md", OUT / "cue_validation.json", DOC):
        text = path.read_text(encoding="utf-8")
        for word in WORDS:
            assert word not in text, (path.name, word)
    doc = DOC.read_text(encoding="utf-8")
    for word in ("review", "P6", "lesson"):                            # docs/cues.md never cites them (C2 plan)
        assert word not in doc, word
