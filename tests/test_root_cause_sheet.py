"""The root-cause labelling sheet: the PPS draw, and the saved sheet is blind, fresh and drawn from the pool."""
import csv
import importlib.util
import json
from collections import Counter
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("root_cause_sheet", ROOT / "scripts" / "root_cause_sheet.py")
sheet = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sheet)
OUT = ROOT / "results/root_cause"


def test_pps_draw_is_proportional_and_reproducible():
    project_of = {f"t{i:04d}": ("big" if i < 600 else f"p{i % 40:02d}") for i in range(1000)}
    ids, hits = sheet.pps_draw(project_of, 60, np.random.default_rng(0))
    assert len(ids) == len(set(ids)) == 60 and sum(hits.values()) == 60
    assert hits["big"] == 36                                  # 600 / 1000 of 60, exactly, under a systematic draw
    assert all(project_of[t] in hits for t in ids)
    assert Counter(project_of[t] for t in ids) == Counter(hits)
    assert sheet.pps_draw(project_of, 60, np.random.default_rng(0)) == (ids, hits)


def test_already_read_holds_the_74():
    read = sheet.already_read(OUT / "already_read.txt")
    assert len(read) == 74 and sum(t.startswith("idoft-") for t in read) == 17


def _sheet():
    if not (OUT / "sheet.csv").exists():
        pytest.skip("labelling sheet not drawn (not shipped)")
    with open(OUT / "sheet.csv", encoding="utf-8", newline="") as f:
        return list(csv.reader(f))


def test_sheet_is_blind_and_fresh():
    rows = _sheet()
    assert tuple(rows[0]) == sheet.COLUMNS
    body = rows[1:]
    assert len(body) == 60 and len({r[0] for r in body}) == 60
    assert all(r[2] == "" for r in body)                      # no label filled in
    assert all("testMethod" in r[1] for r in body)            # the test's own name was removed
    assert not {r[0] for r in body} & sheet.already_read(OUT / "already_read.txt")
    assert all(len(r) == 3 for r in body)
    md, code = [], False                                      # the reading copy's prose, outside the code blocks
    for line in (OUT / "sheet.md").read_text(encoding="utf-8").splitlines():
        code = code != line.startswith("```")
        md.append("" if code or line.startswith("```") else line)
    for name in [c for c, _ in sheet._module("examples").CUES]:
        assert name not in "\n".join(md), name                # no cue pattern output
    sample = json.loads((OUT / "sample.json").read_text(encoding="utf-8"))
    assert sorted(r[0] for r in body) == [t["test_id"] for t in sample["tests"]]
    assert [r[0] for r in body] != [t["test_id"] for t in sample["tests"]]   # shuffled, not in id order


def test_sample_is_from_the_pool():
    _sheet()
    sample = json.loads((OUT / "sample.json").read_text(encoding="utf-8"))
    recs, counts = sheet.pool(sheet._module("examples"), sheet.already_read(OUT / "already_read.txt"))
    assert sample["pool"] == counts
    assert all(t["test_id"] in recs and recs[t["test_id"]]["project"] == t["project"] for t in sample["tests"])
    assert sum(sample["projects_hit"].values()) == 60
