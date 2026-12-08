"""The FL release's RQ2 pair check (project decisions of 2026-11-24): the enlarged Holm family, the one-line FL
verdicts, the checks against A3's and A23's saved rows, and the saved report."""
import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


R = _load("rq2_fl_pairs")


def test_family_is_a3s_group_pairs_plus_seven():
    A3 = _load("top_pairs")
    fam = R.family(A3)
    assert fam[:10] == list(A3.GROUP_PAIRS) and len(fam) == 17 and len(set(fam)) == 17
    assert fam[10:] == [(m, R.FL) for m in R.FL_AGAINST] + [(R.FL, "CodeBERT CE")]


def _pair(a, b, point, lo, hi, holm, above):
    return {"a": a, "b": b, "diff": {"point": point, "lo": lo, "hi": hi}, "excludes_zero": lo > 0 or hi < 0,
            "holm": holm, "above_threshold": above}


def test_fl_verdict_lines():
    assert R.fl_verdict(_pair("Kev-4B", R.FL, 0.13, 0.07, 0.2, True, True)) == \
        "Kev-4B ahead after Holm (Kev-4B − FlakyLens focal +0.130 [+0.070, +0.200])"
    assert R.fl_verdict(_pair("RLCD Laya-512", R.FL, -0.1, -0.15, -0.02, True, False)).startswith(
        "FlakyLens focal ahead after Holm, below A14's size")
    assert R.fl_verdict(_pair("Jev", R.FL, 0.09, 0.01, 0.17, False, False)).startswith("Jev ahead before Holm only")
    assert R.fl_verdict(_pair("Clef", R.FL, 0.04, -0.03, 0.12, False, False)).startswith(
        "Clef and FlakyLens focal: no difference shown")


@pytest.mark.skipif(not (R.OUT / "rq2.json").exists(), reason="not run yet")
def test_checks_and_saved_report():
    r = json.loads((R.OUT / "rq2.json").read_text(encoding="utf-8"))
    a3 = json.loads(R.A3_JSON.read_text(encoding="utf-8"))
    a23 = json.loads(R.A23_JSON.read_text(encoding="utf-8"))
    top1 = {m: [x for x in a3["tables"]["fb_top1"][m]] for m in ("raw", "bcts")}
    assert R.check(r, a3, a23, top1) == []
    bad = json.loads(json.dumps(r))
    bad["tables"]["fb_macro_f1"]["raw"][0]["diff"]["lo"] += 1e-6
    bad["equivalence_check"][0]["ci90"][0] += 1e-6
    got = R.check(bad, a3, a23, top1)
    assert any(g.startswith("A3 group") for g in got) and any(g.startswith("A23") for g in got)
    for t in R.TABLES:
        for meth in ("raw", "bcts"):
            rows = r["tables"][t][meth]
            assert [(x["a"], x["b"]) for x in rows] == [tuple(p) for p in r["pairs"]]
            assert len(r["fl_lines"][t][meth]) == 7
    assert len(r["equivalence"]) == 6
    md = (R.OUT / "rq2.md").read_text(encoding="utf-8")
    assert md == R.render(r)
    assert not [w for w in R.BARRED if w in md + json.dumps(r)]
