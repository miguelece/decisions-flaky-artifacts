"""Write-up A16: the baselines train on each fold's flaky training tests only, a class absent from training gets a zero
column, the A23 reading and the "clear" rule, and the saved report's consistency and wording."""
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("category_baselines", ROOT / "scripts" / "category_baselines.py")
A16 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A16)


def _panel(n=240, seed=0):
    rng = np.random.default_rng(seed)
    fold = np.repeat([1, 2, 3, 4], n // 4)
    y = rng.choice([0, 1, 2, 3], n, p=[.4, .2, .2, .2])          # 0 = non-flaky
    ids = [f"t{i:03d}" for i in range(n)]
    val = {str(k): [t for t, f in zip(ids, fold) if f != k and int(t[1:]) % 5 == 0] for k in range(1, 5)}
    panel = SimpleNamespace(ids=ids, fold=fold, y=y, flaky=y > 0, labels=["non-flaky", "a", "b", "c"], cats=[1, 2, 3],
                            folds=[1, 2, 3, 4])
    return panel, {"validation": val}, rng


def test_training_rows_are_flaky_training_tests_of_other_folds():
    panel, folds, _ = _panel()
    for k in panel.folds:
        rows = A16.training_rows(panel, folds, k)
        val = set(folds["validation"][str(k)])
        assert rows.any()
        for t, f, fl, r in zip(panel.ids, panel.fold, panel.flaky, rows):
            assert r == (f != k and t not in val and fl)


def test_test_fold_labels_never_reach_its_predictions():
    panel, folds, rng = _panel()
    X = rng.normal(size=(len(panel.ids), 4))
    P = A16.baseline_probs(panel, folds, X)
    y2 = panel.y.copy()
    y2[panel.fold == 2] = rng.permutation(y2[panel.fold == 2])
    P2 = A16.baseline_probs(SimpleNamespace(**{**vars(panel), "y": y2, "flaky": y2 > 0}), folds, X)
    assert np.allclose(P[panel.fold == 2], P2[panel.fold == 2])
    assert not np.allclose(P[panel.fold != 2], P2[panel.fold != 2])
    assert np.allclose(P[:, 0], 0) and np.allclose(P.sum(1), 1)


def test_class_absent_from_training_gets_a_zero_column():
    rng = np.random.default_rng(1)
    X = rng.normal(size=(40, 3))
    y = np.array([1, 2] * 20)
    train = np.arange(40) < 30
    P = A16.fit_predict(X, y, train, ~train, 4)
    assert P.shape == (10, 4) and np.allclose(P[:, [0, 3]], 0) and np.allclose(P.sum(1), 1)


def test_a23_reading_matches_a23():
    spec = importlib.util.spec_from_file_location("equivalence", ROOT / "scripts" / "equivalence.py")
    A23 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(A23)
    rng = np.random.default_rng(2)
    for _ in range(200):
        lo90, w = rng.normal(0, .2), abs(rng.normal(0, .1))
        ci90, ci95 = [lo90, lo90 + w], [lo90 - abs(rng.normal(0, .05)), lo90 + w + abs(rng.normal(0, .05))]
        assert A16.a23_verdict(ci90, ci95, 0.1) == A23.verdict(ci90, ci95, 0.1)
    assert A16.SESOI == {"macro_f1": A23.SESOI["fb_macro_f1"], "top1": A23.SESOI["fb_topk"]}


def test_clear_needs_every_seed_the_interval_and_the_sesoi():
    row = {"ci95": [0.10, 0.5], "ci90": [0.15, 0.45], "k_ahead": 3, "seeds": 3}
    assert A16.is_clear(row, 0.12)
    assert not A16.is_clear({**row, "k_ahead": 2}, 0.12)
    assert not A16.is_clear({**row, "ci95": [-0.01, 0.5]}, 0.12)
    assert not A16.is_clear({**row, "ci90": [0.11, 0.45]}, 0.12)
    assert A16.is_clear({**row, "k_ahead": 1, "seeds": 1}, 0.12)


def test_saved_report_is_consistent():
    if not (A16.OUT / "category_baselines.json").exists():
        pytest.skip("A16 not run")
    r = json.loads((A16.OUT / "category_baselines.json").read_text(encoding="utf-8"))
    assert r["check"] <= A16.CHECK_TOL and r["n_flaky"] == 276
    f4 = json.loads(A16.F4_JSON.read_text(encoding="utf-8"))["datasets"]["FlakeBench"]["models"]
    for b in A16.BASELINES:
        kev = r["differences"][f"Kev-4B|raw|{b}|macro_f1"]["point"]
        assert abs(kev - (f4["Kev-4B"]["raw"]["macro_f1"]["point"] - r["tables"][b]["f4"]["macro_f1"]["point"])) < 1e-9
        assert r["close"][b] == [f"{m}|{s}" for m in A16.METHODS for s in A16.STATS
                                 if not r["differences"][f"Kev-4B|{m}|{b}|{s}"]["clear"]]
    text = (A16.OUT / "category_baselines.md").read_text(encoding="utf-8") + (A16.OUT / "category_baselines.json").read_text(encoding="utf-8")
    for word in ("issue", "T4", "A22"):
        assert word not in text, word
