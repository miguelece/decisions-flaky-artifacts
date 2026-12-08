"""ReproFlake: the baseline fitter's class columns and the four-way / three-way scores (synthetic data)."""
import importlib.util
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def _load():
    spec = importlib.util.spec_from_file_location("reproflake_baselines",
                                                  ROOT / "scripts" / "reproflake_baselines.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


rf_baselines = _load()


def test_fit_predict_puts_probabilities_in_category_columns_and_zero_for_absent():
    rng = np.random.default_rng(0)
    y = np.array([0] * 20 + [1] * 20 + [3] * 20)                # no NIO (index 2) in training
    X = rng.normal(size=(60, 2)) + y[:, None] * 3
    train = np.arange(60) < 50
    test = ~train
    P = rf_baselines.fit_predict(X, y, train, test)
    assert P.shape == (10, 4) and np.allclose(P.sum(1), 1)
    assert np.all(P[:, 2] == 0)
    assert (P.argmax(1) == 3).all()                            # the held-out rows are all class 3 (TD)


def test_scores_three_way_ignores_nio_tests_and_column():
    y_lab = np.array(["ID", "ID", "OD", "OD", "TD", "TD", "NIO", "NIO"], dtype=object)
    P = np.zeros((8, 4))
    for i, c in enumerate(y_lab):
        P[i, rf_baselines.CATEGORIES.index(c)] = 0.6                     # right everywhere...
    P[6:, 2] = 0.0
    P[6:, 0] = 0.9                                             # ...except NIO, predicted as ID
    fold = np.array([1, 2, 1, 2, 1, 2, 1, 2])
    groups = np.array(list("abcdefgh"))
    s = rf_baselines.scores(P, y_lab, fold, groups)
    assert s["macro_f1_three_way"] == 1.0                      # NIO tests and the NIO column are dropped
    assert s["macro_f1"] < 1.0 and s["accuracy"] == 0.75
    assert set(s["per_category_auprc"]) == set(rf_baselines.CATEGORIES)
