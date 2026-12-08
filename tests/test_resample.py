"""The prevalence resampler draws class-separated bootstrap sets with per-draw seeds."""
import numpy as np
import pytest

from src.data.resample import SHARES, content_digest, draw_one, ids_of, load, resample_fold, save


def _fold(n=400, n_flaky=14):
    ids = [f"fb-{i:05d}" for i in range(n)]
    labels = {t: int(i < n_flaky) for i, t in enumerate(ids)}
    return ids, labels


def test_shares_sizes_and_class_separation():
    ids, labels = _fold()
    sorted_ids, draws = resample_fold(reversed(ids), labels, fold=1, n_draws=5)
    assert sorted_ids == sorted(ids) and draws.shape == (len(SHARES), 5, 400)
    y = np.array([labels[t] for t in sorted_ids])
    for i, share in enumerate(SHARES):
        n_flaky = int(round(share * 400))
        for d in draws[i]:
            assert y[d].sum() == n_flaky                               # exact up to rounding
            assert (y[d[:n_flaky]] == 1).all() and (y[d[n_flaky:]] == 0).all()


def test_draws_are_deterministic_per_fold_share_and_draw():
    ids, labels = _fold()
    _, a = resample_fold(ids, labels, fold=2, n_draws=4)
    _, b = resample_fold(ids, labels, fold=2, n_draws=4)
    assert (a == b).all()
    _, c = resample_fold(ids, labels, fold=3, n_draws=4)
    assert not (a == c).all()                                          # the fold enters the seed
    assert not (a[0, 0] == a[0, 1]).all()                              # draws differ
    y = np.array([labels[t] for t in sorted(ids)])
    alone = draw_one(np.where(y == 1)[0], np.where(y == 0)[0], 400, SHARES[2], 2, 3)
    assert (alone == a[2, 3]).all()                                    # one draw regenerates alone


def test_sampling_is_with_replacement_from_the_whole_class():
    ids, labels = _fold(n=2000, n_flaky=70)
    sorted_ids, draws = resample_fold(ids, labels, fold=1, shares=(0.5,), n_draws=50)
    flaky_drawn = np.unique(draws[0, :, :1000])
    assert len(flaky_drawn) == 70                                      # every flaky test reachable
    assert len(np.unique(draws[0, 0, :1000])) < 1000                   # repeats when n_flaky > pool


def test_one_class_fold_raises():
    with pytest.raises(ValueError):
        resample_fold(["a", "b"], {"a": 0, "b": 0}, fold=1)


def test_save_load_roundtrip(tmp_path):
    ids, labels = _fold()
    folds = {k: resample_fold(ids, labels, fold=k, n_draws=3) for k in (1, 2)}
    digest = save(tmp_path / "r.npz", folds)
    shares, back = load(tmp_path / "r.npz")
    assert shares == SHARES and digest == content_digest(back) == save(tmp_path / "s.npz", folds)
    for k in (1, 2):
        assert back[k][0] == folds[k][0] and (back[k][1] == folds[k][1]).all()
    assert ids_of(back[1][0], back[1][1][0, 0][:2]) == [folds[1][0][i] for i in folds[1][1][0, 0][:2]]


def test_balanced_subsample_keeps_every_flaky_record_and_as_many_non_flaky():
    from src.data.resample import balanced_subsample
    recs = [{"test_id": f"fb-{i:05d}", "label_binary": int(i % 10 == 0)} for i in range(200)]
    a = balanced_subsample(recs, fold=1, seed=42)
    assert sum(r["label_binary"] for r in a) == 20 and len(a) == 40
    assert {r["test_id"] for r in recs if r["label_binary"]} <= {r["test_id"] for r in a}
    assert a == sorted(a, key=lambda r: r["test_id"])                     # input order kept
    assert a == balanced_subsample(recs, fold=1, seed=42)                  # deterministic per (fold, seed)
    assert a != balanced_subsample(recs, fold=1, seed=43) and a != balanced_subsample(recs, fold=2, seed=42)
    with pytest.raises(ValueError):
        balanced_subsample([recs[0], recs[10], recs[1]], fold=1, seed=42)  # 2 flaky, 1 non-flaky
    # as many non-flaky as flaky: drawn without replacement, every record appears exactly once
    even = [{"test_id": f"fb-{i:05d}", "label_binary": i % 2} for i in range(60)]
    for seed in (42, 43, 44):
        assert balanced_subsample(even, fold=1, seed=seed) == even
