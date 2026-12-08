"""Paired context-minus-test-only scoring on hand-built data."""
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from src.eval.bootstrap import paired_bootstrap
from src.eval.metrics import binary_metrics

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("context_score", ROOT / "scripts" / "context_score.py")
context_score = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(context_score)
CATS = context_score.CATS


def _toy_reproflake(n=120, seed=0):
    """A Data-like object for `reproflake_scores`' metrics: four folds, each category in every fold, eight projects."""
    rng = np.random.default_rng(seed)
    y = np.tile(np.arange(len(CATS)), n // len(CATS))
    rng.shuffle(y)
    fold = np.tile(np.arange(1, 5), n // 4)
    data = SimpleNamespace(ids=[f"t{i:03d}" for i in range(n)], y=y, y_lab=np.array([CATS[j] for j in y], dtype=object),
                           fold=fold, train_share={k: np.array([0.55, 0.2, 0.15, 0.1]) for k in range(1, 5)})
    groups = np.array([f"p{i % 8}" for i in range(n)])
    return data, groups


def _probs(y, k, signal, seed):
    rng = np.random.default_rng(seed)
    z = rng.normal(size=(len(y), k))
    z[np.arange(len(y)), y] += signal
    e = np.exp(z)
    return e / e.sum(1, keepdims=True)


def test_reproflake_points_equal_reproflake_scores_metrics():
    data, _ = _toy_reproflake()
    P = _probs(data.y, len(CATS), 1.0, 1)
    pts = context_score.points(context_score.reproflake_stats(data), P)
    ref = context_score.reproflake_scores.metrics(P, data)
    for name, v in pts.items():
        if name.startswith("auprc_fold_mean_"):               # not one of `reproflake_scores`' metrics; tested below
            continue
        assert v == pytest.approx(context_score._published_rf(ref, name), abs=1e-12), name


def test_idoft_points_equal_the_binary_tables():
    rng = np.random.default_rng(2)
    y = (rng.random(300) < 0.8).astype(int)
    p = np.clip(0.6 * y + 0.4 * rng.random(300), 0, 1)
    pts = context_score.points(context_score.idoft_stats(y), p)
    ref = binary_metrics(p, y)
    assert pts["auprc"] == pytest.approx(ref["auprc"])
    assert pts["brier_skill"] == pytest.approx(ref["brier_skill"])
    assert pts["resolution"] == pytest.approx(ref["brier_resolution"])


def test_paired_is_context_minus_test_only_on_shared_resamples():
    data, groups = _toy_reproflake()
    stats = context_score.reproflake_stats(data)
    weak, strong = _probs(data.y, 4, 0.3, 3), _probs(data.y, 4, 2.5, 3)
    d = context_score.paired(stats, [strong], [weak], groups)
    direct = paired_bootstrap(lambda i: stats["macro_f1"](strong, i), lambda i: stats["macro_f1"](weak, i), groups)
    assert d["macro_f1"]["point"] == pytest.approx(direct["point"])
    assert (d["macro_f1"]["lo"], d["macro_f1"]["hi"]) == pytest.approx((direct["lo"], direct["hi"]))
    assert d["macro_f1"]["point"] > 0 and d["brier_skill"]["point"] > 0
    same = context_score.paired(stats, [weak], [weak], groups)
    assert all(v["point"] == 0 and v["lo"] == 0 and v["hi"] == 0 and not v["excludes_zero"] for v in same.values())


def test_seed_mean_difference_is_the_mean_of_seed_differences():
    data, groups = _toy_reproflake()
    stats = {"brier_skill": context_score.reproflake_stats(data)["brier_skill"]}
    test = {s: _probs(data.y, 4, 0.5, s) for s in context_score.SEEDS}
    ctx = {s: _probs(data.y, 4, 1.5, 10 + s) for s in context_score.SEEDS}
    b = context_score.kev_block(stats, test, ctx, groups)
    per = [b["per_seed"][str(s)]["brier_skill"]["point"] for s in context_score.SEEDS]
    assert b["seed_mean"]["brier_skill"]["point"] == pytest.approx(np.mean(per))
    s = b["summary"]
    assert s["context"]["brier_skill"]["mean"] - s["test_only"]["brier_skill"]["mean"] == pytest.approx(np.mean(per))
    assert b["k"]["brier_skill"] == {"above": 3, "below": 0, "of": 3}


def test_k_counts_seeds_above_and_below_zero_separately():
    ci = lambda lo, hi: {"x": {"point": (lo + hi) / 2, "lo": lo, "hi": hi}}
    per_seed = {"42": ci(0.01, 0.2), "43": ci(-0.3, -0.02), "44": ci(-0.1, 0.1)}
    assert context_score.k_of(per_seed) == {"x": {"above": 1, "below": 1, "of": 3}}


def test_jev_differences_take_the_named_arms():
    data, groups = _toy_reproflake()
    stats = {"macro_f1": context_score.reproflake_stats(data)["macro_f1"]}
    arms = {"test_only": _probs(data.y, 4, 0.2, 5), "no_sentence": _probs(data.y, 4, 1.0, 6),
            "sentence": _probs(data.y, 4, 2.0, 7)}
    b = context_score.jev_block(stats, arms, groups)
    p, d = b["points"], b["differences"]
    assert d["context"]["macro_f1"]["point"] == pytest.approx(p["no_sentence"]["macro_f1"] - p["test_only"]["macro_f1"])
    assert d["sentence"]["macro_f1"]["point"] == pytest.approx(p["sentence"]["macro_f1"] - p["no_sentence"]["macro_f1"])
    assert d["combined"]["macro_f1"]["point"] == pytest.approx(p["sentence"]["macro_f1"] - p["test_only"]["macro_f1"])


def _write_jsonl(path, rows):
    path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")


def test_jev_rows_refuse_a_missing_or_doubled_answer(tmp_path):
    row = lambda t: {"test_id": t, "question": "fourway", "probs": dict(zip(CATS, (0.7, 0.1, 0.1, 0.1)))}
    path = tmp_path / "jev.jsonl"
    _write_jsonl(path, [row("a"), row("b"), {**row("c"), "question": "flaky"}])
    assert set(context_score.jev_rows(path, {"a", "b"}, "fourway")) == {"a", "b"}
    with pytest.raises(SystemExit, match="1 tests unanswered"):
        context_score.jev_rows(path, {"a", "b", "c"}, "fourway")
    _write_jsonl(path, [row("a"), row("b"), row("a")])
    with pytest.raises(SystemExit, match="1 answered twice"):
        context_score.jev_rows(path, {"a", "b"}, "fourway")


def test_jev_logits_match_the_reproflake_scores_hosted_reader(tmp_path, monkeypatch):
    data, _ = _toy_reproflake(n=40)
    data.pos = {t: i for i, t in enumerate(data.ids)}
    data.val = {k: {t for t, f in zip(data.ids, data.fold) if f == (k % 4) + 1} for k in range(1, 5)}
    rng = np.random.default_rng(4)
    rows = [{"test_id": t, "question": "fourway", "probs": dict(zip(CATS, np.round(rng.dirichlet([1] * 4), 2)))}
            for t in data.ids]
    rows[0]["probs"]["NIO"] = 0.0
    _write_jsonl(tmp_path / "jev.jsonl", rows)
    monkeypatch.setattr(context_score.reproflake_scores, "HOSTED_DIR", tmp_path)
    ours = context_score.jev_reproflake_logits(context_score.jev_rows(tmp_path / "jev.jsonl", set(data.ids), "fourway"), data)
    theirs = context_score.reproflake_scores.hosted_logits("jev", data)
    for split in ("val", "test"):
        for k in range(1, 5):
            assert ours[split][k].keys() == theirs[split][k].keys()
            for t in ours[split][k]:
                np.testing.assert_array_equal(ours[split][k][t], theirs[split][k][t])


def test_sentence_check_separates_tests_without_a_piece():
    order = ["a", "b", "c", "d"]
    one = lambda j: np.eye(4)[j]
    probs = {"test_only": np.stack([one(0), one(0), one(1), one(2)]),
             "no_sentence": np.stack([one(0), one(0), one(1), one(3)]),
             "sentence": np.stack([one(1), one(0), one(1), one(3)])}
    y = np.array([0, 0, 1, 3])
    out = context_score.sentence_check(probs, y, {"a": 0, "b": 0, "c": 2, "d": 5}, order, context_score.argmax_decision)
    np_ = out["no_piece"]
    assert np_["tests"] == 2 and np_["no_sentence_vs_test_only"]["agree"] == 2
    assert np_["sentence_vs_no_sentence"] == {"agree": 1, "mean_largest_change": 0.5}
    assert np_["accuracy"] == {"test_only": 1.0, "no_sentence": 1.0, "sentence": 0.5}
    assert out["with_pieces"]["accuracy"]["test_only"] == 0.5


def test_length_refuses_a_test_only_recompute_that_differs(monkeypatch):
    ids = ["a", "b"]
    monkeypatch.setattr(context_score, "length_predictions", lambda ds, field: (ids, np.array([1, 2]), np.array([0.8, 0.9])))
    monkeypatch.setattr(context_score, "published_length", lambda ds: {"a": 0.8, "b": 0.7})
    with pytest.raises(SystemExit, match="differs"):
        context_score.lengths("idoft", ids)


def test_length_aligns_both_arms_to_the_scoring_order(monkeypatch):
    ids = ["a", "b", "c"]
    fits = {"test_text": np.array([0.1, 0.2, 0.3]), "context_text": np.array([0.4, 0.5, 0.6])}
    monkeypatch.setattr(context_score, "length_predictions", lambda ds, field: (ids, np.array([1, 2, 3]), fits[field]))
    monkeypatch.setattr(context_score, "published_length", lambda ds: dict(zip(ids, fits["test_text"])))
    test_only, ctx, diff, full = context_score.lengths("idoft", ["c", "a", "b"])
    np.testing.assert_array_equal(test_only, [0.3, 0.1, 0.2])
    np.testing.assert_array_equal(ctx, [0.6, 0.4, 0.5])
    assert diff == 0 and full[0] == ids


def test_unfinished_kev_runs_are_listed(tmp_path, monkeypatch):
    monkeypatch.setattr(context_score, "RUNS", tmp_path)
    for s in context_score.SEEDS:
        for k in range(1, 5):
            d = tmp_path / "run" / f"fold{k}_seed{s}"
            d.mkdir(parents=True)
            if (k, s) != (2, 43):
                (d / "train_info.json").write_text("{}", encoding="utf-8")
    assert context_score.kev_complete("run") == ["run fold 2 seed 43"]


def test_interval_mark_only_when_zero_is_excluded():
    assert context_score._ci({"point": 0.05, "lo": 0.01, "hi": 0.09, "excludes_zero": True}).endswith(" *")
    assert not context_score._ci({"point": 0.05, "lo": -0.01, "hi": 0.09, "excludes_zero": False}).endswith("*")


def test_a_bound_just_below_zero_is_not_printed_as_zero_and_drops_are_shown():
    s = context_score._ci({"point": -0.27, "lo": -0.374, "hi": -0.000139, "excludes_zero": True, "dropped": 45})
    assert "-0.000]" not in s and "-1.4e-04" in s and s.endswith("* †45")
    assert context_score._f(0.0, 3, True) == "+0.000"


def test_fold_mean_auprc_averages_the_folds_where_the_category_is_defined():
    from sklearn.metrics import average_precision_score
    data, _ = _toy_reproflake()
    P = _probs(data.y, 4, 1.0, 8)
    od = CATS.index("OD")
    want = np.mean([average_precision_score(data.y[data.fold == k] == od, P[data.fold == k, od]) for k in range(1, 5)])
    assert context_score.points(context_score.reproflake_stats(data), P)["auprc_fold_mean_OD"] == pytest.approx(want)
    data.y[(data.fold == 1) & (data.y == od)] = 0               # OD absent from fold 1: averaged over folds 2-4
    want = np.mean([average_precision_score(data.y[data.fold == k] == od, P[data.fold == k, od]) for k in (2, 3, 4)])
    assert context_score.points(context_score.reproflake_stats(data), P)["auprc_fold_mean_OD"] == pytest.approx(want)


def test_a_subset_comparison_uses_only_its_tests_and_projects():
    data, groups = _toy_reproflake()
    stats = {"macro_f1": context_score.reproflake_stats(data)["macro_f1"]}
    a, b = _probs(data.y, 4, 2.0, 11), _probs(data.y, 4, 0.5, 12)
    sub = np.nonzero(groups != "p0")[0]
    d = context_score.paired(stats, [a], [b], groups, sub)["macro_f1"]
    direct = paired_bootstrap(lambda i: context_score.reproflake_scores.f1_four(a[sub], data.y[sub], i),
                              lambda i: context_score.reproflake_scores.f1_four(b[sub], data.y[sub], i), groups[sub])
    assert (d["point"], d["lo"], d["hi"]) == pytest.approx((direct["point"], direct["lo"], direct["hi"]))


def test_a_tie_is_flaky_on_idoft_as_the_binary_tables_decide():
    P = np.array([[0.5, 0.5], [0.51, 0.49], [0.2, 0.8]])
    np.testing.assert_array_equal(context_score.flaky_decision(P), [1, 0, 1])


def test_published_checks_stop_the_run_when_they_differ():
    assert context_score.enforce({"a": 0.0, "b": 1e-12})
    with pytest.raises(SystemExit, match="differ"):
        context_score.enforce({"a": 0.0, "b": 1e-6})
    with pytest.raises(SystemExit):
        context_score.enforce({"a": None})


def test_kev_ids_must_be_the_frozen_folds(tmp_path, monkeypatch):
    monkeypatch.setattr(context_score, "RUNS", tmp_path)
    frozen = {"fold_of": {f"t{i}": i % 4 + 1 for i in range(8)},
              "validation": {str(k): [f"t{(k + 1) % 4}"] for k in range(1, 5)}}
    for s in context_score.SEEDS:
        for k in range(1, 5):
            d = tmp_path / "run" / f"fold{k}_seed{s}"
            d.mkdir(parents=True)
            _write_jsonl(d / "predictions_test.jsonl", [{"test_id": t} for t, f in frozen["fold_of"].items() if f == k])
            _write_jsonl(d / "predictions_val.jsonl", [{"test_id": t} for t in frozen["validation"][str(k)]])
    context_score.check_kev_ids("run", frozen)
    _write_jsonl(tmp_path / "run" / "fold3_seed44" / "predictions_test.jsonl", [{"test_id": "t2"}])
    with pytest.raises(SystemExit, match="fold3_seed44 predictions_test"):
        context_score.check_kev_ids("run", frozen)


def test_concentration_counts_resamples_without_the_largest_project():
    labels = np.array(["NIO"] * 5 + ["ID"] * 5)
    groups = np.array(["q", "q", "q", "q", "r", "a", "b", "c", "d", "e"])
    fold = np.array([1, 1, 1, 1, 3, 1, 2, 3, 4, 1])
    c = context_score.concentration(labels, groups, fold, ("NIO",))["NIO"]
    draws = [set(groups[i]) for i in context_score.project_resamples(groups)]
    assert (c["top_project"], c["top_tests"], c["projects"], c["top_folds"]) == ("q", 4, 2, [1])
    assert c["resamples_without_top"] == sum("q" not in d for d in draws)
    assert c["resamples_without_category"] == sum(not ({"q", "r"} & d) for d in draws)


def test_resolution_table_counts_kev_without_the_test_it_keeps_test_only(tmp_path, monkeypatch):
    monkeypatch.setattr(context_score, "OUT", tmp_path)
    s = {"tests": 10, "resolved_share_of_non_library": 0.5, "callees_per_test_mean": 2.0, "callees_per_test_median": 2,
         "tests_with_setup": 3, "tests_with_setup_in_superclasses_only": 2, "tests_with_field_inits": 1}
    q = {"median": 100, "p90": 200}
    (tmp_path / "resolution_x.json").write_text(json.dumps({"stats": {"all": s}}), encoding="utf-8")
    (tmp_path / "lengths_x.json").write_text(json.dumps({
        "stats": {"all": {"with_context": 9, "dropped": 1, "cut": 0, "test_tokens": q, "context_tokens_uncut": q}},
        "dropped": ["x-1"], "cut": []}), encoding="utf-8")
    row = context_score.resolution_md("x")[2]
    assert "| 3 / 5 |" in row and "| 9 | 8 |" in row
    with pytest.raises(KeyError):                                 # a category missing from lengths fails loudly
        (tmp_path / "lengths_x.json").write_text(json.dumps({"stats": {}, "dropped": [], "cut": []}), encoding="utf-8")
        context_score.resolution_md("x")


def _toy_binary(n=160, seed=3):
    """IDoFT-like: binary labels, four folds, a validation set per fold drawn from the other folds, 16 projects."""
    rng = np.random.default_rng(seed)
    y = (rng.random(n) < 0.8).astype(int)
    fold = np.tile(np.arange(1, 5), n // 4)
    groups = np.array([f"p{i % 16}" for i in range(n)])
    d = rng.normal(size=n) + 1.5 * y
    z = np.log(np.stack([1 / (1 + np.exp(d)), 1 / (1 + np.exp(-d))], 1))
    val_rows = {k: np.flatnonzero(fold == (k % 4) + 1)[:20] for k in range(1, 5)}
    return y, fold, groups, z, val_rows


def test_platt_refit_on_the_full_set_is_platt_scalings_fit():
    from src.calibration.posthoc import PlattScaling
    y, fold, groups, z, val_rows = _toy_binary()
    p = context_score.platt_probs(z, y, fold, val_rows, np.ones(len(y), int))
    for k, v in val_rows.items():
        cal = PlattScaling()
        cal.fit(z[v], y[v], [f"v{i}" for i in v])
        t = fold == k
        a, b = cal.a, cal.b
        assert np.allclose(p[t], 1 / (1 + np.exp(-(a * (z[t, 1] - z[t, 0]) + b))), atol=1e-6)


def test_platt_refit_weights_count_a_row_as_often_as_it_is_drawn():
    y, fold, groups, z, val_rows = _toy_binary()
    w = np.ones(len(y), int)
    v = val_rows[1]
    w[v[:5]] = 3
    p_weighted = context_score.platt_probs(z, y, fold, val_rows, w)
    rep = {1: np.concatenate([v, v[:5], v[:5]]), **{k: val_rows[k] for k in (2, 3, 4)}}
    p_repeated = context_score.platt_probs(z, y, fold, rep, np.ones(len(y), int))
    assert np.allclose(p_weighted, p_repeated)
    assert not np.allclose(p_weighted, context_score.platt_probs(z, y, fold, val_rows, np.ones(len(y), int)))
    w0 = np.ones(len(y), int)
    w0[v[y[v] == 0]] = 0
    assert context_score.platt_probs(z, y, fold, val_rows, w0) is None


def test_refit_check_points_are_the_fixed_fit_differences_and_widen():
    y, fold, groups, z, val_rows = _toy_binary()
    stats = context_score.idoft_stats(y)
    zb = z.copy()
    zb[:, 1] += 0.4 * np.random.default_rng(9).normal(size=len(y))
    arms = {"test_only": z, "no_sentence": zb, "sentence": z}
    out, full = context_score.refit_check(stats, arms, y, fold, val_rows, groups)
    fixed = context_score.paired(stats, [full["no_sentence"]], [full["test_only"]], groups)
    for s in stats:
        assert out["context"][s]["point"] == pytest.approx(fixed[s]["point"])
        assert out["combined"][s]["point"] == pytest.approx(0.0)
    assert out["context"]["brier_skill"]["hi"] - out["context"]["brier_skill"]["lo"] != pytest.approx(
        fixed["brier_skill"]["hi"] - fixed["brier_skill"]["lo"])


def test_per_fold_kev_is_context_minus_test_only_within_each_fold():
    y, fold, groups, z, val_rows = _toy_binary()
    stats = context_score.idoft_stats(y)
    rng = np.random.default_rng(1)
    P = {arm: {s: np.clip(0.5 * y + 0.3 + 0.2 * rng.random(len(y)), 0, 1) for s in context_score.SEEDS} for arm in ("a", "b")}
    kev_m = {m: (P["a"], P["b"]) for m in ("raw", "platt")}
    out = context_score.per_fold_kev(stats, kev_m, fold)
    i = np.flatnonzero(fold == 2)
    want = stats["brier_skill"](P["b"][43], i) - stats["brier_skill"](P["a"][43], i)
    assert abs(want) > 1e-3 and out["brier_skill"]["43"]["2"] == pytest.approx(want)
    assert set(out["brier_skill"]["42"]) == {"1", "2", "3", "4"}


def test_sensitivity_heading_names_the_idoft_subset_and_where_it_sits():
    s = {"removed": {"projects": {"adyen": {"removed": 78, "tests": 89}}, "folds": {"1": 2, "2": 0, "3": 86, "4": 0}}}
    text = " ".join(context_score.removed_md(s))
    assert "adyen 78 (of its 89)" in text and "fold 3: 86" in text and "fold 2" not in text
    assert context_score.SENSITIVITY_TITLES["idoft"] == "without the both-label pairs"
    assert context_score.removed_md({}) == []
