"""Follow-up L6 and L8, and the shared decision-rule module: the rule on a small synthetic panel (a clear lead is
"ahead" and stable, a null one "level"), the masked statistic and its cache, the checks (table points, A15's rows),
the verdict changes between arms, and the saved outputs."""
import importlib.util
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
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


FR = _load("decision_rule")
L = _load("decision_rule_checks")
A13 = FR.A13


def _wmean(P, idx, w):
    return float(np.sum(w * P) / w.sum())


def test_final_rule_on_a_synthetic_panel():
    rng = np.random.default_rng(0)
    groups = np.repeat(np.arange(12), 5)
    n = len(groups)
    lead = A13.Model([A13.Unit(1.0 + 0.05 * rng.standard_normal(n)) for _ in range(3)], "seeds", "x:lead")
    null = A13.Model([A13.Unit(0.2 * rng.standard_normal(n)) for _ in range(3)], "seeds", "x:null")
    zero = A13.Model([A13.Unit(np.zeros(n))], "fixed", "x:zero")
    cells = [A13.Cell(("T", "lead"), _wmean, lead, b=zero), A13.Cell(("T", "null"), _wmean, null, b=zero),
             A13.Cell(("T", "abs"), _wmean, lead, ref=lambda idx, w: 0.0, verdict=False)]
    rows = FR.final_rows(cells, groups, n, workers=1, n_resamples=1000)
    assert [r["key"] for r in rows] == [["T", "lead"], ["T", "null"]]          # verdict cells only
    got = {r["key"][1]: r["final"] for r in rows}
    assert got["lead"]["verdict"] == "ahead" and got["lead"]["stable"]
    assert got["null"]["verdict"] == "level"
    assert all(len(r["replicates"]) == 1 for r in rows)


def test_detection_stat_masks_and_caches():
    calls = []
    fake_a7 = SimpleNamespace(stats_fn=lambda P, y, fold, folds, F6, A22:
                              (lambda w: calls.append(1) or {"s": float(np.sum(w * P)), "t": float(w.sum())}))
    P = np.array([1.0, 2.0, 3.0, 4.0])
    models = {"m": SimpleNamespace(units=[SimpleNamespace(P=P)])}
    cache = {}
    y, fold = np.zeros(4), np.array([1, 1, 2, 2])
    s = FR.detection_stat(None, None, fake_a7, y, fold, models, "s", [1, 0, 1, 1], cache)
    t = FR.detection_stat(None, None, fake_a7, y, fold, models, "t", [1, 0, 1, 1], cache)
    w = np.ones(4)
    assert s(P, None, w) == 8.0 and t(P, None, w) == 3.0                       # test 2 weighs 0
    assert len(calls) == 1                                                     # one computation for both statistics
    full = FR.detection_stat(None, None, fake_a7, y, fold, models, "s")
    assert full(P, None, w) == 10.0


def test_check_l6_against_the_table():
    tables = {"rows": {"usefulness-detection": [["CodeBERT CE", "0.133 [0.097, 0.201] (SD 0.014)"],
                                                ["Kev-4B (binary head)", "0.144 [0.1, 0.2] (SD 0.01)"]]}}
    assert L.check_l6({"CodeBERT CE": 0.1334, "Kev-4B (binary head)": 0.1441}, tables) == []
    bad = L.check_l6({"CodeBERT CE": 0.1336, "Kev-4B (binary head)": 0.1441}, tables)
    assert bad == ["L6 CodeBERT CE: 0.134 vs the table's 0.133"]


def _row(key, point, lo, hi, verdict, stable=True):
    return {"key": key, "point": point, "new": {"lo": lo, "hi": hi}, "new_verdict": verdict,
            "final": {"verdict": verdict, "stable": stable}}


def test_check_against_a15_and_changes():
    a15 = {"rows": [_row(["budget_seeds", "Length-only", "M", "raw", "auprc_fold"], 0.1, 0.01, 0.2, "ahead")]}
    mine = [_row(["budget_seeds", "Length-only", "M", "raw", "auprc_fold"], 0.1, 0.01, 0.2, "ahead"),
            _row(["budget_seeds", "Length-only", "New", "raw", "auprc_fold"], 0.1, 0.01, 0.2, "ahead"),
            _row(["L8", "flakebench", "without", "Length-only", "M", "raw", "auprc_fold"], 0.05, -0.01, 0.1, "level",
                 False),
            _row(["L8", "flakebench", "without", "Length-only", "New", "raw", "auprc_fold"], 0.1, 0.01, 0.2, "ahead")]
    assert L.check_against_a15(mine, a15) == ([], 1)
    off = json.loads(json.dumps(mine))
    off[0]["new"]["lo"] += 1e-6
    assert len(L.check_against_a15(off, a15)[0]) == 1
    assert L.l8_changes(mine) == [{"dataset": "flakebench", "baseline": "Length-only", "model": "M",
                                   "stat": "auprc_fold", "all": "ahead", "without": "level", "all_stable": True,
                                   "without_stable": False}]


@pytest.mark.skipif(not (L.OUT / "conflicts_left_out.json").exists(), reason="L6/L8 not run yet")
def test_saved_outputs():
    l6 = json.loads((L.OUT / "balanced_training.json").read_text(encoding="utf-8"))
    l8 = json.loads((L.OUT / "conflicts_left_out.json").read_text(encoding="utf-8"))
    assert l6["resamples"] == l8["resamples"] == FR.RESAMPLES
    assert l8["left_out"] == {"flakebench": 177, "idoft": 88}
    assert len(l8["rows"]) == 2 * l8["cells_per_arm"]
    for name, d in l6["rows"].items():
        assert abs(d["balanced"] - d["natural"] - d["difference"]["point"]) < 1e-12
    md = (L.OUT / "decision_rule_checks.md").read_text(encoding="utf-8")
    assert md == L.render(l6, l8)
    assert not [w for w in L.BARRED if w in md + json.dumps(l6) + json.dumps(l8)]
