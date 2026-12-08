"""ReproFlake: the scoring script's subset metrics and calibration plumbing (synthetic data, no files)."""
import importlib.util
from pathlib import Path
from types import SimpleNamespace

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def _load():
    spec = importlib.util.spec_from_file_location("reproflake_scores", ROOT / "scripts" / "reproflake_scores.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


rf_scores = _load()
CATS = rf_scores.CATS


def _onehot(labels, wrong=()):
    P = np.full((len(labels), 4), 0.1)
    for i, c in enumerate(labels):
        P[i, CATS.index(c)] = 0.7
    for i, c in wrong:
        P[i] = 0.1
        P[i, CATS.index(c)] = 0.7
    return P


def test_three_way_columns_drop_nio_or_td():
    y_lab = np.array(["ID", "OD", "NIO", "TD", "ID", "NIO"], dtype=object)
    P = _onehot(y_lab, wrong=[(2, "ID"), (3, "ID")])           # the NIO and TD test at 2, 3 are wrong
    idx = np.arange(6)
    assert rf_scores.f1_three(P, y_lab, idx) < 1.0                    # TD wrong counts in ID/OD/TD
    assert rf_scores.f1_idoft_three(P, y_lab, idx) < 1.0              # NIO wrong counts in ID/OD/NIO
    P2 = _onehot(y_lab, wrong=[(2, "ID")])
    assert rf_scores.f1_three(P2, y_lab, idx) == 1.0                  # only NIO wrong: ID/OD/TD is perfect
    P3 = _onehot(y_lab, wrong=[(3, "ID")])
    assert rf_scores.f1_idoft_three(P3, y_lab, idx) == 1.0            # only TD wrong: ID/OD/NIO is perfect


def test_hosted_logits_clip_jev_at_its_rounding_and_map_folds(tmp_path, monkeypatch):
    """ADR 0002 hosted-model amendment: Jev's 0.00 means below 0.005; Clef keeps 1e-6."""
    import json
    monkeypatch.setattr(rf_scores, "HOSTED_DIR", tmp_path)
    ids = ["a", "b", "c", "d"]
    probs = {"ID": 1.0, "OD": 0.0, "NIO": 0.0, "TD": 0.0}
    for m in ("jev", "clef"):
        (tmp_path / f"{m}.jsonl").write_text("".join(json.dumps({"test_id": t, "probs": probs}) + "\n" for t in ids),
                                             encoding="utf-8")
    data = SimpleNamespace(ids=ids, fold=np.array([1, 2, 3, 4]), val={1: {"b"}, 2: {"c"}, 3: {"d"}, 4: {"a"}})
    jev, clef = rf_scores.hosted_logits("jev", data), rf_scores.hosted_logits("clef", data)
    assert jev["test"][1]["a"][1] == np.log(0.005) and clef["test"][1]["a"][1] == np.log(1e-6)
    assert set(jev["val"][1]) == {"b"} and set(jev["test"][3]) == {"c"}
    assert rf_scores.hosted_logits("clef-flash", data) is None        # no answer file yet


def test_probabilities_refit_bcts_per_fold_with_absent_class_bias_zero():
    rng = np.random.default_rng(0)
    ids = [f"t{i:03d}" for i in range(80)]
    fold = np.repeat([1, 2, 3, 4], 20)
    y = rng.integers(0, 4, 80)
    y[(fold != 1)] = np.where(y[fold != 1] == 2, 0, y[fold != 1])   # no class 2 outside fold 1: absent from val 1
    data = SimpleNamespace(ids=ids, pos={t: i for i, t in enumerate(ids)}, y=y)
    z = {t: rng.normal(size=4) + 2 * np.eye(4)[y[i]] for i, t in enumerate(ids)}
    val = {k: [t for i, t in enumerate(ids) if fold[i] == (k % 4) + 1] for k in range(1, 5)}
    logits = {"test": {k: {t: z[t] for i, t in enumerate(ids) if fold[i] == k} for k in range(1, 5)},
              "val": {k: {t: z[t] for t in val[k]} for k in range(1, 5)}}
    raw, cal, params = rf_scores.probabilities(logits, data)
    assert np.allclose(raw.sum(1), 1) and np.allclose(cal.sum(1), 1)
    absent = [k for k in range(1, 5) if 2 not in {y[data.pos[t]] for t in val[k]}]
    assert absent and all(params[k]["bias"][2] == 0.0 and params[k]["bias_fixed_at_0_for_absent_classes"] == [2]
                          for k in absent)
