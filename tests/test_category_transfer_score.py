"""`scripts/category_transfer_score.py`'s macro-F1, floors and calibration on synthetic data (no saved runs)."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest
from scipy.special import softmax
from sklearn.metrics import f1_score

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("category_transfer_score", ROOT / "scripts" / "category_transfer_score.py")
TS = importlib.util.module_from_spec(spec)
spec.loader.exec_module(TS)


class _DS:
    """A stand-in Dataset: categories, folds and validation sets only."""

    def __init__(self, name, category, fold, val):
        self.name, self.category, self.fold, self.val = name, category, fold, val
        self.project = {t: f"p{i % 7}" for i, t in enumerate(sorted(category))}

    def label(self, t, variant):
        return TS.mapped_label(self.category[t], self.name, variant)


def _toy(n=160, seed=0):
    rng = np.random.default_rng(seed)
    cats = TS.REPROFLAKE_CATEGORIES
    ids = [f"r{i:04d}" for i in range(n)]
    category = {t: cats[rng.integers(4)] for t in ids}
    fold = {t: 1 + i % 4 for i, t in enumerate(ids)}
    val = {k: {t for i, t in enumerate(ids) if fold[t] != k and i % 5 == 0} for k in range(1, 5)}
    return _DS("reproflake", category, fold, val)


@pytest.mark.parametrize("seed", range(5))
def test_macro_f1_matches_sklearn_including_absent_classes(seed):
    rng = np.random.default_rng(seed)
    y, pred = rng.integers(0, 3, 40), rng.integers(0, 3, 40)
    y[y == 2] = 0                                          # a class with no test
    assert TS.macro_f1(y, pred) == pytest.approx(f1_score(y, pred, labels=[0, 1, 2], average="macro", zero_division=0))
    pred[pred == 1] = 0                                    # and one never predicted
    assert TS.macro_f1(y, pred) == pytest.approx(f1_score(y, pred, labels=[0, 1, 2], average="macro", zero_division=0))


def test_target_drops_left_out_tests_and_uses_training_shares_of_mapped_classes():
    ds = _toy()
    tgt = TS.Target(ds, "main")
    assert all(ds.category[t] != "NIO" for t in tgt.ids) and len(tgt.ids) == sum(c != "NIO" for c in ds.category.values())
    k = 2
    tr = [TS.MAPPED.index(ds.category[t]) for t in ds.fold
          if ds.fold[t] != k and t not in ds.val[k] and ds.category[t] != "NIO"]
    assert np.allclose(tgt.train_share[k], np.bincount(tr, minlength=3) / len(tr))


def test_the_better_floor_is_chosen_on_the_full_set_and_cached_per_resample():
    tgt = TS.Target(_toy(), "main")
    name, vals, stat = TS.floor_stat(tgt)
    assert name == max(vals, key=vals.get)
    i = np.arange(len(tgt.ids))
    assert stat(i) == pytest.approx(vals[name]) and stat(i) == stat(i.copy())


def test_bcts_fits_on_the_fit_dataset_s_labels_never_the_target_s():
    """Transfer calibration uses the source's validation labels only: relabelling the target's tests changes
    nothing, relabelling the source's validation tests does."""
    rng = np.random.default_rng(1)
    src, tgt_ds = _toy(seed=1), _toy(seed=2)
    ids = sorted(tgt_ds.category)
    test = {f: {t: rng.normal(size=4) for t in ids if tgt_ds.fold[t] == f} for f in range(1, 5)}
    val = {f: {t: rng.normal(size=4) for t in src.val[f]} for f in range(1, 5)}
    tgt = TS.Target(tgt_ds, "main")
    raw, cal, _ = TS.mapped_probs(test, val, src, TS.REPROFLAKE_CATEGORIES, "reproflake", tgt, "main")
    z = np.stack([test[tgt_ds.fold[t]][t] for t in tgt.ids])[:, [0, 1, 3]]
    assert np.allclose(raw, softmax(z, axis=1))
    shuffled = _DS("reproflake", {t: ("ID" if c != "NIO" else c) for t, c in tgt_ds.category.items()},
                   tgt_ds.fold, tgt_ds.val)
    tgt2 = TS.Target(shuffled, "main")
    assert tgt2.ids == tgt.ids
    _, cal2, _ = TS.mapped_probs(test, val, src, TS.REPROFLAKE_CATEGORIES, "reproflake", tgt2, "main")
    assert np.allclose(cal, cal2)
    src2 = _DS("reproflake", {t: ("OD" if c != "NIO" else c) for t, c in src.category.items()}, src.fold, src.val)
    _, cal3, _ = TS.mapped_probs(test, val, src2, TS.REPROFLAKE_CATEGORIES, "reproflake", tgt, "main")
    assert not np.allclose(cal, cal3)


def test_every_run_the_scorer_names_has_a_config_or_is_kev_s():
    """The in-dataset runs are the published ones; non-Kev transfer runs are `extra_test` configs of them."""
    from src.pipeline import load_config
    for model, runs in TS.MODELS.items():
        for source, (fit_run, tr_dir, tr_file) in runs["transfer"].items():
            if model == "Kev-4B":
                assert tr_dir == f"{runs['in_dataset'][source]}_on_{TS.OTHER[source]}" and fit_run == runs["in_dataset"][source]
                continue
            cfg = load_config(ROOT / "configs" / f"{fit_run}.yaml")
            pub = load_config(ROOT / "configs" / f"{runs['in_dataset'][source]}.yaml")
            assert (cfg["dataset"], cfg["extra_test"], tr_dir) == (source, TS.OTHER[source], fit_run)
            assert tr_file == f"predictions_extra_{TS.OTHER[source]}.jsonl"
            same = lambda c: {k: v for k, v in c.items() if k not in ("name", "extra_test")}
            assert same(cfg) == same(pub)                      # training unchanged


def test_fit_notes_flag_degenerate_bcts_fits_and_only_those():
    ok = {"temperature": 1.7, "bias": [0.0, -2.0, 0.8], "n_fit": 37, "fit_counts": [7, 2, 28]}
    bad = {"temperature": 0.12, "bias": [0.0, 0.0, 29.7], "n_fit": 24, "fit_counts": [4, 0, 20]}
    arms = lambda p: {"transfer": p, "in_dataset": {"1": ok}}
    d = {"models": {"Kev-4B": {"per_seed": {"42": {"bcts_params": arms({"1": ok, "2": bad})},
                                            "43": {"bcts_params": arms({"1": ok, "2": ok})}}}}}
    tr, ind = TS.fit_notes(d, "FlakeBench", "ReproFlake")
    assert "fold 2: 24 (4/0/20)" in tr and "fold 2 seed 42 (T 0.12, max |bias| 29.7)" in tr and "seed 43" not in tr
    assert "Degenerate" not in ind


def test_fit_notes_skip_the_in_dataset_arm_of_a_transfer_only_model():
    ok = {"temperature": 1.7, "bias": [0.0, -2.0, 0.8], "n_fit": 37, "fit_counts": [7, 2, 28]}
    d = {"models": {"FlakyLens focal": {"per_seed": {"42": {"bcts_params": {"transfer": {"1": ok}}}}}}}
    notes = TS.fit_notes(d, "ReproFlake", "FlakeBench")
    assert len(notes) == 1 and "ReproFlake validation (transfer)" in notes[0]


def test_a_target_test_without_a_prediction_stops_the_scoring():
    rng = np.random.default_rng(3)
    ds = _toy(seed=3)
    tgt = TS.Target(ds, "main")
    test = {f: {t: rng.normal(size=4) for t in tgt.ids if ds.fold[t] == f} for f in range(1, 5)}
    val = {f: {t: rng.normal(size=4) for t in ds.val[f]} for f in range(1, 5)}
    test[3].pop(next(iter(test[3])))
    with pytest.raises(ValueError, match="fold 3"):
        TS.mapped_probs(test, val, ds, TS.REPROFLAKE_CATEGORIES, "reproflake", tgt, "main")
