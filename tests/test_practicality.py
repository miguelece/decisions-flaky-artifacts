"""Final report PR: budget statistics and false alarms on hand-built rankings, the bottom budget, Platt's order check,
coverage and its paired resamples, A24's cost columns, each reproduction check flagging a value off, the stop rule,
the category hints, and the saved report's consistency and wording."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


PR = _load("practicality")
F6 = _load("usefulness")
OUT = ROOT / "results" / "practicality"


def test_budget_stats_counts_ties_in_proportion():
    score, y = np.array([0.9, 0.8, 0.8, 0.1]), np.array([1, 0, 1, 0])
    s = PR.budget_stats(F6.Budget(score), y, np.ones(4), 0.5)        # 0.9 (flaky), then half of the 0.8 pair
    assert s == {"per_100": 75.0, "recall": 0.75}
    s = PR.budget_stats(F6.Budget(score), y, np.array([2.0, 1, 1, 0]), 0.5)   # weights: the top test fills it
    assert s["per_100"] == 100.0 and s["recall"] == pytest.approx(2 / 3)


def test_bottom_budget_is_the_top_of_the_negated_score():
    rng = np.random.default_rng(1)
    score, y = rng.random(50), (rng.random(50) < 0.8).astype(float)
    s = PR.budget_stats(F6.Budget(-score), 1 - y, np.ones(50), 0.2)
    low = np.argsort(score)[:10]
    assert s["per_100"] == pytest.approx(100 * np.mean(1 - y[low]))
    assert s["recall"] == pytest.approx(np.sum(1 - y[low]) / np.sum(1 - y))


def test_alarms_and_their_interval():
    assert PR.alarms(20.0) == 4.0 and PR.alarms(100.0) == 0.0
    assert PR.alarms(0.0) is None and PR.alarms(None) is None
    s = PR.alarm_summary({"point": 20.0, "lo": 10.0, "hi": 25.0, "per_seed": {"42": 50.0}})
    assert (s["point"], s["lo"], s["hi"], s["per_seed"]) == (4.0, 3.0, 9.0, {"42": 1.0})
    assert PR.alarm_summary({"point": 5.0, "lo": 0.0, "hi": 10.0, "per_seed": {}})["hi"] is None


def test_platt_order_kept_flags_a_reversed_fold():
    raw = np.array([0.1, 0.5, 0.9, 0.2, 0.6, 0.7])
    fold = np.array([1, 1, 1, 2, 2, 2])
    cal = np.where(fold == 1, raw ** 2, 1 - raw)
    assert PR.platt_order_kept(raw, cal, fold) == {"1": True, "2": False}
    tied = np.array([0.3, 0.3, 0.5, 0.2, 0.2, 0.9])
    assert PR.platt_order_kept(tied, tied, fold) == {"1": True, "2": True}


def test_coverages_match_the_metric():
    from src.eval.metrics import coverage_at_risk
    rng = np.random.default_rng(7)
    for _ in range(20):
        conf, correct = rng.random(60), (rng.random(60) < 0.9).astype(float)
        got = PR.coverages(conf, correct, (0.0, 0.05, 0.1))
        assert got == {e: coverage_at_risk(conf, correct, e) for e in (0.0, 0.05, 0.1)}


def test_coverage_summary_pairs_seeds_and_reports_sd():
    rng = np.random.default_rng(3)
    groups = np.repeat(np.arange(12), 5)
    col = (rng.random(60), (rng.random(60) < 0.9).astype(float), groups)

    def resampler(g, seed=11):
        r = np.random.default_rng(seed)
        members = [np.nonzero(g == k)[0] for k in np.unique(g)]
        for _ in range(200):
            yield np.concatenate([members[j] for j in r.integers(0, len(members), len(members))])

    one = PR.coverage_summary([col], (0.05,), resampler)["0.05"]
    two = PR.coverage_summary([col, col], (0.05,), resampler)["0.05"]
    assert one["sd"] is None and two["sd"] == 0.0
    assert (one["point"], one["lo"], one["hi"]) == (two["point"], two["lo"], two["hi"])   # same projects per draw
    other = (col[0][::-1].copy(), col[1], groups)
    mixed = PR.coverage_summary([col, other], (0.05,), resampler)["0.05"]
    assert mixed["point"] == pytest.approx(np.mean(mixed["per_seed"]))
    assert mixed["sd"] == pytest.approx(np.std(mixed["per_seed"], ddof=1))
    assert mixed["lo"] <= mixed["hi"] <= 1.0


def test_cost_rows():
    a24 = [{"model": "Kev-4B", "dataset": "FlakeBench", "task": "detection", "arm": "test only",
            "train_gpu_hours": 7.9, "train_gpu_hours_per_run": 0.66, "inference": "92 GPU-s per 1,000 tests"},
           {"model": "CodeBERT CE", "dataset": "IDoFT", "task": "detection", "arm": "test only",
            "train_gpu_hours": 0.3, "train_gpu_hours_per_run": 0.07, "inference": "inside training run"},
           {"model": "Clef-flash", "dataset": "IDoFT", "task": "detection", "arm": "test only", "train_gpu_hours": 0.0,
            "requests": 3693, "spend_usd": 0.12676347, "inference": "$0.034 per 1,000 tests"}]
    k, c, h = PR.cost_rows(a24)
    assert (k["scoring_gpu_s_per_1000"], k["scoring_inside_training"], k["usd_per_1000"]) == (92, False, None)
    assert (c["scoring_gpu_s_per_1000"], c["scoring_inside_training"]) == (None, True)
    assert h["usd_per_1000"] == pytest.approx(1000 * 0.12676347 / 3693) and h["train_gpu_hours_per_run"] == 0.0
    a24[2]["inference"] = "$0.035 per 1,000 tests"
    with pytest.raises(ValueError):
        PR.cost_rows(a24)


def _summary(v):
    return {"point": v, "sd": 0.1, "lo": v - 1, "hi": v + 1}


def test_check_f6_flakebench_flags_each_field():
    ours = {"M": {f"top{c}|{s}": _summary(10.0 + c) for c in (1, 5, 10) for s in ("per_100", "recall")}}
    pub = {"M": {f"top{c}|{s}": _summary(10.0 + c) for c in (1, 5, 10) for s in ("per_100_reviewed", "recall")}}
    assert PR.check_f6_flakebench(ours, pub) == []
    for key, f in (("top5|per_100_reviewed", "point"), ("top10|recall", "hi"), ("top1|recall", "sd")):
        bad = json.loads(json.dumps(pub))
        bad["M"][key][f] += 1e-6
        assert len(PR.check_f6_flakebench(ours, bad)) == 1


def test_check_a25_and_f6_idoft_flag_a_value_off():
    ours = {"M": {**{f"top{c}|per_100": _summary(c) for c in (1, 5, 10)}, "top5|recall": _summary(0.3)}}
    pub = {"M | relabelled": {**{f"top{c}_per_100": _summary(c) for c in (1, 5, 10)}, "top5_recall": _summary(0.3)}}
    assert PR.check_a25(ours, pub) == []
    pub["M | relabelled"]["top10_per_100"]["lo"] += 1e-6
    assert len(PR.check_a25(ours, pub)) == 1
    pub["M | relabelled"]["top10_per_100"]["lo"] -= 1e-6
    pub["M | relabelled"]["top5_recall"]["hi"] += 1e-6
    assert len(PR.check_a25(ours, pub)) == 1
    ours = {"M": {f"bottom{c}|{s}": _summary(c) for c in (1, 5, 10) for s in ("per_100", "recall")}}
    pub = {"M": {f"bottom{c}|nonflaky_{s}": _summary(c) for c in (1, 5, 10) for s in ("per_100_reviewed", "recall")}}
    assert PR.check_f6_idoft(ours, pub) == []
    pub["M"]["bottom5|nonflaky_recall"]["point"] += 1e-6
    assert len(PR.check_f6_idoft(ours, pub)) == 1


def test_check_a18_points_and_sds():
    cov = {"M": {"raw": {"0.01": {"point": 0.5, "sd": 0.1}}}, "Length-only": {"raw": {"0.01": {"point": 0.3, "sd": None}}}}
    ref = {"summary": {"M": {"raw": {"coverage_at_0.01": {"mean": 0.5, "sd": 0.1}}}},
           "length_only": {"coverage_at_0.01": 0.3}}
    assert PR.check_a18(cov, ref) == []
    ref["summary"]["M"]["raw"]["coverage_at_0.01"]["sd"] = 0.2
    assert len(PR.check_a18(cov, ref)) == 1
    ref["summary"]["M"]["raw"]["coverage_at_0.01"]["sd"] = 0.1
    ref["length_only"]["coverage_at_0.01"] = 0.31
    assert len(PR.check_a18(cov, ref)) == 1


@pytest.mark.parametrize("alarms,recall,ok", [(4.15, 0.2886, True), (3.5, 0.29, True), (3.49, 0.29, False),
                                               (4.5, 0.29, False), (4.15, 0.31, False), (4.15, 0.284, False)])
def test_stop_rule(alarms, recall, ok):
    fb = {PR.STOP_MODEL: {"all": {"top5|alarms_per_found": {"point": alarms}, "top5|recall": {"point": recall}}}}
    assert PR.stop_rule(fb)[0] is ok


def test_category_hints_against_the_brief():
    f6 = json.loads(PR.F6_JSON.read_text(encoding="utf-8"))
    h = PR.category_hints(f6)
    assert PR.check_hints(h) == []
    h["bcts_top1"] = {"point": 0.585}
    assert PR.check_hints(h) == [("bcts_top1", 0.585, 59)]


def test_barred_words():
    assert PR.barred_words("an A22 of the issue") == ["issue", "A22"]
    assert PR.barred_words("Length + surface features") == []


def _panel(dataset):
    from src.eval.bootstrap import project_resamples
    E13 = _load("hosted_zeroshot_score")
    ids, y, groups, fold = F6.detection_panel(dataset)
    cols, kept, bad = PR.score_columns(F6, E13, dataset, ids, fold)
    return ids, y, cols, kept, bad, list(project_resamples(groups, n_resamples=2))


def test_flakebench_points_recompute():
    """Every row's points (two resamples): the saved report, F6 for raw rows, and the relabelled count."""
    saved = json.loads((OUT / "practicality.json").read_text(encoding="utf-8"))["false_alarms"]
    f6 = json.loads(PR.F6_JSON.read_text(encoding="utf-8"))["detection"]["flakebench"]["models"]
    ids, y, cols, kept, bad, res = _panel("flakebench")
    assert bad == [] and kept == saved["platt_order_kept"]["flakebench"]
    if not (ROOT / "scripts" / "label_noise.py").exists():
        pytest.skip("the label-noise arms ship as saved values only")
    relabel = _load("label_noise").noise_sets()["idoft_flaky"]
    y_rel = np.where(np.array([t in relabel for t in ids]), 1.0, y)
    assert int((y_rel != y).sum()) == saved["relabelled_n"] == 126
    fb, _ = PR.flakebench_budgets(F6, cols, y, y_rel, len(ids), res)
    for name, m in fb.items():
        assert m["method"] == saved["flakebench"][name]["method"] == ("platt" if name in PR_HOSTED else "raw")
        for arm in ("all", "relabelled"):
            for k, v in m[arm].items():
                assert v["point"] == saved["flakebench"][name][arm][k]["point"], (name, arm, k)
        if m["method"] == "raw":
            assert m["all"]["top5|per_100"]["point"] == f6[name]["top5|per_100_reviewed"]["point"]


PR_HOSTED = ("Clef (six-way P(flaky))", "Clef-flash (six-way P(flaky))", "Jev (six-way P(flaky))", "Clef",
             "Clef-flash", "Jev")


def test_idoft_points_recompute():
    saved = json.loads((OUT / "practicality.json").read_text(encoding="utf-8"))["false_alarms"]
    f6 = json.loads(PR.F6_JSON.read_text(encoding="utf-8"))["detection"]["idoft"]["models"]
    ids, y, cols, kept, bad, res = _panel("idoft")
    assert bad == [] and kept == saved["platt_order_kept"]["idoft"]
    share = saved["idoft_budget"]["share"]
    out = PR.idoft_bottom(F6, cols, y, len(ids), res, {"budget": share, "bottom5": 0.05})
    for name, m in out.items():
        for k in ("budget|per_100", "budget|recall", "budget|alarms_per_found"):
            assert m["primary"][k]["point"] == saved["idoft_bottom"][name]["primary"][k]["point"], (name, k)
        assert m["raw_score"]["bottom5|per_100"]["point"] == f6[name]["bottom5|nonflaky_per_100_reviewed"]["point"]


def test_saved_report_is_consistent():
    r = json.loads((OUT / "practicality.json").read_text(encoding="utf-8"))
    md = (OUT / "practicality.md").read_text(encoding="utf-8")
    assert md == PR.render(r)
    assert r["macros"] == PR.macros(r)
    assert (OUT / "practicality_macros.tex").read_text(encoding="utf-8") == PR.macros_tex(r["macros"])
    assert set(r["checks"].values()) == {"passed"} and r["stop_rule"]["passed"]
    assert r["macros"]["PRKevTopFiveAlarms"] == "4.2" and r["macros"]["PRKevTopFiveRecall"] == "0.29"
    f6 = json.loads(PR.F6_JSON.read_text(encoding="utf-8"))["detection"]["flakebench"]["models"]
    kev = r["false_alarms"]["flakebench"][PR.STOP_MODEL]["all"]
    assert kev["top5|per_100"]["point"] == f6[PR.STOP_MODEL]["top5|per_100_reviewed"]["point"]
    for name in r["false_alarms"]["flakebench"]:
        assert md.count(f"| {name} | ") >= 3
    for name in r["false_alarms"]["idoft_bottom"]:
        assert f"| {name} | " in md
    assert r["false_alarms"]["idoft_budget"] == {"share": 565 / 3693, "n": 565, "of": 3693}
    assert not PR.barred_words(md + json.dumps(r))
