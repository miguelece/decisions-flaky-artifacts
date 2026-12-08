"""Write-up A26: the clip parser and git record on hand-built sources, tie facts and equal-mass bin splits on hand-built
scores, the three top-k tie rules (the expected rule is F6's), Brier skill against A17's rule, the published-value
checks against the saved sources, the moved-verdict list, and the saved report's consistency and wording."""
import copy
import importlib.util
import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


A26 = _load("jev_resolution")
OUT = ROOT / "results" / "jev_resolution"


# ---------------------------------------------------------------- (a)

def test_clip_parser_reads_the_jev_entry_then_a_shared_eps():
    src = 'x = 1\nCLIP = {"clef": 1e-6, "clef-flash": 1e-6, "jev": 0.005}\nEPS = 1e-6\n'
    assert A26.jev_clip_in(src) == 0.005
    assert A26.jev_clip_in('CLIP = {"jev": 0.01, "clef": 1e-6}\n') == 0.01
    assert A26.jev_clip_in("EPS = 1e-6\nz = np.log(np.clip(p, EPS, None))\n") == 1e-6
    assert A26.jev_clip_in("    EPS = 0.5\n") is None                 # only module-level lines count
    assert A26.jev_clip_in(None) is None


def _fake_git(files, logs):
    """`git` stand-in: `log` answers from `logs` {path: [(hash, date), ...] newest first}, `show` from `files`."""
    def git(*args):
        if args[0] == "log":
            path = args[-1]
            entries = logs.get(path, [])
            if "-1" in args:
                return f"{entries[0][0]} {entries[0][1]}\n" if entries else ""
            return "\n".join(f"{h} {d}" for h, d in reversed(entries)) + "\n"
        if args[0] == "show":
            commit, path = args[1].split(":", 1)
            if (commit, path) not in files:
                raise subprocess.CalledProcessError(128, "git show")
            return files[commit, path]
        raise AssertionError(args)
    return git


def test_clip_record_and_history_on_a_fake_repository():
    e13, t7 = A26.E13_SRC, A26.T7_SRC
    files = {("c1", e13): 'CLIP = {"jev": 0.005}\n', ("c2", e13): 'CLIP = {"jev": 0.005}\n',
             ("c2", t7): "EPS = 1e-6\n", ("c3", e13): 'CLIP = {"jev": 0.005}\n', ("c3", t7): 'CLIP = {"jev": 0.005}\n'}
    logs = {"out/a.json": [("c3", "2026-10-26T17:32:00-05:00"), ("c2", "2026-10-26T17:00:00-05:00")],
            "out/old.json": [("c1", "2026-10-15T10:00:00-05:00")],
            e13: [("c3", "d3"), ("c1", "d1")], t7: [("c3", "d3"), ("c2", "d2")]}
    git = _fake_git(files, logs)
    arts = [("A", "out/a.json", "w.py", (e13, t7)), ("Old", "out/old.json", "w.py", (e13, t7)),
            ("Never", "out/none.json", "w.py", (e13,))]
    rec = A26.clip_record(arts, git)
    assert rec[0]["commit"] == "c3" and rec[0]["clips"] == {e13: 0.005, t7: 0.005}
    assert rec[1]["clips"] == {e13: 0.005, t7: None}                  # T7's scorer did not exist yet
    assert rec[2]["commit"] is None and rec[2]["clips"] == {}
    hist = A26.clip_history(git)
    assert [(h["scorer"], h["commit"], h["before"], h["after"]) for h in hist] == [
        (e13, "c1", None, 0.005), (t7, "c2", None, 1e-6), (t7, "c3", 1e-6, 0.005)]


# ---------------------------------------------------------------- (c)

def test_tie_facts_on_hand_built_scores():
    s = [0.0, 0.0, 0.0, 0.01, 0.5, 1.0, 1.0, 0.5]
    t = A26.tie_facts(s)
    assert t == {"n": 8, "distinct": 4, "largest_block": 3, "largest_block_value": 0.0, "largest_block_share": 3 / 8,
                 "at_0": 3, "at_1": 2}


def test_split_blocks_finds_edges_inside_ties():
    s = np.array([0.1] * 4 + [0.2] * 4 + [0.3] * 4)
    assert A26.split_blocks(s, 3) == {"edges": 2, "edges_inside_a_block": 0, "tests_in_split_blocks": 0}
    s = np.array([0.1] * 6 + [0.2] * 6)
    assert A26.split_blocks(s, 4) == {"edges": 3, "edges_inside_a_block": 2, "tests_in_split_blocks": 12}


def test_equal_mass_ece_as_computed_against_whole_blocks():
    s = np.array([0.1] * 6 + [0.2] * 6)
    t = np.array([1, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0], float)
    from src.eval.metrics import ece
    assert ece(s, t, 4, "mass") == pytest.approx(0.25)              # input order splits each block in two bins
    assert A26.ece_block_whole(s, t, 4) == pytest.approx(0.5 * abs(0.1 - 1 / 6) + 0.5 * abs(0.2 - 2 / 6))
    r = A26.ece_tie_orders(s, t, n_orders=200, seed=1, n_bins=4)
    assert r["as_computed"] == pytest.approx(0.25)
    assert r["random_min"] <= r["random_mean"] <= r["random_max"] and r["random_min"] < r["random_max"]


def test_without_ties_every_order_gives_the_same_ece():
    rng = np.random.default_rng(3)
    s, t = rng.random(300), (rng.random(300) < 0.3).astype(float)
    r = A26.ece_tie_orders(s, t, n_orders=50, seed=2)
    assert r["random_min"] == pytest.approx(r["as_computed"]) and r["random_max"] == pytest.approx(r["as_computed"])
    assert r["blocks_whole"] == pytest.approx(r["as_computed"])


# ---------------------------------------------------------------- (d)

def test_topk_rules_on_hand_built_ties_and_f6s_rule():
    P = np.array([[0, .5, .3, .2], [0, .4, .4, .2], [0, .4, .3, .3], [.9, .05, .05, 0]])
    y, cats, flaky = np.array([1, 2, 3, 0]), [1, 2, 3], np.array([1, 1, 1, 0], bool)
    r = A26.topk_rules(P, y, cats, flaky)
    assert r["top1"] == pytest.approx({"expected": 0.5, "ties_hit": 2 / 3, "ties_miss": 1 / 3, "column_order": 1 / 3,
                                       "straddling": 1 / 3})
    assert r["top2"] == pytest.approx({"expected": 2.5 / 3, "ties_hit": 1.0, "ties_miss": 2 / 3, "column_order": 2 / 3,
                                       "straddling": 1 / 3})
    order = np.argsort(-P[:, cats], axis=1, kind="stable")             # column order is what a plain argsort gives
    pos = np.array([list(order[i]).index(cats.index(y[i])) for i in range(3)])
    assert np.mean(pos < 2) == pytest.approx(r["top2"]["column_order"])
    F6 = _load("usefulness")
    f6 = F6.topk_stats(P, y, cats, flaky.astype(float), np.ones(4))
    assert f6["top1"] == pytest.approx(r["top1"]["expected"]) and f6["top2"] == pytest.approx(r["top2"]["expected"])


def test_brier_skill_matches_a17s_rule():
    A17 = _load("metric_definitions")
    rng = np.random.default_rng(4)
    y = (rng.random(400) < 0.1).astype(float)
    fold = rng.integers(1, 5, 400)
    p = rng.random(400) * 0.3
    assert A26.brier_skill_own_share(p, y, fold) == pytest.approx(A17.binary_skill_rule(y, fold)(p, np.arange(400)))
    assert A26.brier_skill_own_share(p, np.zeros(400), fold) is None


def test_set_clip_reaches_both_scorers():
    inp = SimpleNamespace(E13=SimpleNamespace(CLIP={"jev": 0.005, "clef": 1e-6}),
                          T7=SimpleNamespace(CLIP={"jev": 0.005, "clef": 1e-6}))
    A26.Inputs.set_clip(inp, 0.01)
    assert inp.E13.CLIP == {"jev": 0.01, "clef": 1e-6} and inp.T7.CLIP == {"jev": 0.01, "clef": 1e-6}


# ---------------------------------------------------------------- the published-value checks

def _published():
    return {k: json.loads((ROOT / p).read_text(encoding="utf-8")) for k, p in (
        ("a2", "results/reproflake_idodtd/reproflake_idodtd.json"), ("a18", "results/risk_coverage/risk_coverage.json"),
        ("a9", "results/fold_detection/fold_detection.json"), ("f6", "results/usefulness/usefulness.json"),
        ("a3", "results/top_pairs/top_pairs.json"), ("a23", "results/equivalence/equivalence.json"),
        ("s", "results/statistics/statistics.json"), ("t7", "results/reproflake/scores/scores.json"))}


def _rows_from(pub, A18):
    """Jev's rows built from the saved sources themselves, so the checks must pass on them."""
    det = {}
    for d in A26.DETECTION:
        a18 = pub["a18"][d]["rows"][A26._a18_name(A18, d)]["zero-shot"]
        a9 = pub["a9"][d]["models"][next(n for n in pub["a9"][d]["models"] if n.startswith("Jev"))]["values"]
        det[d] = {m: {k: v for k, v in a18[m].items() if not k.startswith("curve")} for m in ("raw", "platt")}
        det[d]["raw"].update(auprc_pooled=a9["auprc_pooled"]["point"], auprc_fold=a9["auprc_fold"]["point"])
    fb, rf = {}, {}
    f6 = pub["f6"]["categorization"]
    for m in ("raw", "bcts", "bcts_default"):
        fb[m] = {f"top{k}": f6["FlakeBench"]["models"]["Jev"][m][f"top{k}"]["point"] for k in A26.TOPK}
        if m != "bcts_default":
            fb[m]["flaky_only_macro_f1"] = pub["s"]["margins"][m]["rows"]["Jev"]["flakebench"]["value"]["point"]
    for m in ("raw", "bcts"):
        t7 = pub["t7"]["models"]["Jev"]["per_seed"]["zero-shot"][m]
        rf[m] = {k: v for k, v in t7["all"].items() if k != "n"}
        rf[m]["idoft_three_way_macro_f1"] = t7["idoft_three_way_macro_f1"]
        for metric in ("four_way", "idodtd"):
            rf[m][f"a2_{metric}"] = pub["a2"]["margins"][m]["Jev"][metric]["value"]["point"]
        rf[m].update({f"top{k}": f6["ReproFlake"]["models"]["Jev"][m][f"top{k}"]["point"] for k in A26.TOPK})
    return {"detection": det, "flakebench": fb, "reproflake": rf}


def test_checks_pass_on_the_saved_sources_and_catch_a_small_change():
    A18 = _load("risk_coverage")
    pub = _published()
    inp = SimpleNamespace(published=pub, A18=A18)
    rows = _rows_from(pub, A18)
    bad, n = A26.check_published(inp, rows)
    assert bad == [] and n == 100
    for path in (("detection", "flakebench", "platt", "coverage_at_0.01"), ("reproflake", "bcts", "a2_idodtd"),
                 ("reproflake", "raw", "per_category_auprc", "NIO"), ("flakebench", "bcts", "top2"),
                 ("detection", "idoft", "raw", "auprc_fold"), ("flakebench", "raw", "flaky_only_macro_f1")):
        r = copy.deepcopy(rows)
        node = r
        for k in path[:-1]:
            node = node[k]
        node[path[-1]] += 2e-9
        bad, _ = A26.check_published(inp, r)
        assert len(bad) == 1, path


def test_pair_check_catches_points_intervals_and_seed_counts():
    pub = _published()
    inp = SimpleNamespace(published=pub)
    v = {"kev_pairs": {m: {metric: {"diff": dict(pub["a2"]["pairs"][m]["Jev"][metric]["diff"]),
                                    "k_ahead": pub["a2"]["pairs"][m]["Jev"][metric]["k_ahead"],
                                    "k_behind": pub["a2"]["pairs"][m]["Jev"][metric]["k_behind"]}
                           for metric in ("four_way", "idodtd")} for m in ("raw", "bcts")}}
    assert A26.check_pairs(inp, v) == ([], 20)
    for change in (("diff", "lo", 2e-9), ("k_ahead", None, 1), ("k_behind", None, 1)):
        w = copy.deepcopy(v)
        x = w["kev_pairs"]["bcts"]["idodtd"]
        if change[1]:
            x[change[0]][change[1]] += change[2]
        else:
            x[change[0]] += change[2]
        assert len(A26.check_pairs(inp, w)[0]) == 1, change


def test_pair_table_check_passes_on_saved_rows_and_catches_changes():
    pub = _published()
    inp = SimpleNamespace(published=pub)
    a3 = {t: copy.deepcopy(pub["a3"]["tables"][t]["bcts"]) for t in pub["a3"]["tables"]}
    want = {(cid, claim, f"{a} − {b}, BCTS") for cid, claim, _, pairs in A26.A23_CLAIMS.values() for a, b in pairs}
    a23 = [copy.deepcopy(q) for q in pub["a23"]["rows"] if (q["id"], q["claim"], q["what"]) in want]
    assert len(a23) == len(want) == 8
    bad, n = A26.check_pair_tables(inp, {"a3": a3, "a23": a23})
    assert bad == [] and n > 200
    for change in ("diff", "p_holm", "holm", "ci90", "verdict"):
        x3, x23 = copy.deepcopy(a3), copy.deepcopy(a23)
        if change == "diff":
            x3["rf_idodtd"][0]["diff"]["hi"] += 2e-9
        elif change == "p_holm":
            x3["fb_macro_f1"][3]["p_holm"] += 2e-9
        elif change == "holm":
            x3["fb_top1"][1]["holm"] = not x3["fb_top1"][1]["holm"]
        elif change == "ci90":
            x23[0]["ci90"][1] += 2e-9
        else:
            x23[2]["verdict"] = "different"
        assert len(A26.check_pair_tables(inp, {"a3": x3, "a23": x23})[0]) == 1, change


def test_c1_check_passes_on_saved_rows_and_catches_changes():
    saved = json.loads((ROOT / "results/combined_baseline/combined_baseline.json").read_text(encoding="utf-8"))["arms"]
    rows = {arm: [{"model": q["model"], **{k: copy.deepcopy(q[k]) for k in A26.C1_KEYS},
                   "per_seed": [{k: s[k] for k in ("seed", "point", "lo", "hi")} for s in q["per_seed"]]}
                  for q in saved[arm]["rows"]] for arm in saved}
    bad, n = A26.check_c1(rows, saved)
    assert bad == [] and n > 150
    for change in ("ci90", "seed", "verdict", "p_holm"):
        r = copy.deepcopy(rows)
        jev = next(x for x in r["primary"] if x["model"] == "Jev")
        kev = r["relabelled"][0]
        if change == "ci90":
            jev["ci90"]["hi"] += 2e-9
        elif change == "seed":
            kev["per_seed"][1]["lo"] += 2e-9
        elif change == "verdict":
            jev["verdict"] = "level, inconclusive"
        else:
            jev["p_holm"] += 2e-9
        assert len(A26.check_c1(r, saved)[0]) == 1, change


def test_moved_lists_rank_pair_order_and_coverage_changes():
    def v(rank, lo, jev, cov_rank, skill=True, a3="no difference shown", a23="equivalent", c1="gain"):
        return {"a2_ranks": {"bcts/idodtd": {"jev": rank}}, "s1_ranks": {"bcts": {"jev": 1}},
                "kev_pairs": {"bcts": {"idodtd": {"diff": {"point": 0.0, "lo": lo, "hi": 0.1}}}},
                "f6_vs_clef": {"FlakeBench/bcts/top2": {"jev": jev, "clef": 0.877}},
                "a18_coverage_rank": {"flakebench": {"rank": cov_rank}},
                "platt_brier_skill_positive": {"flakebench": skill},
                "a3": {"fb_macro_f1": [{"pair": "Jev − Clef-flash", "verdict": a3}]},
                "a23": [{"id": "top_models", "what": "Kev-4B − Jev, BCTS", "verdict": a23}],
                "c1": {"primary": [{"model": "Jev", "verdict": c1}]}}
    r = {"published_clip": "0.005", "b_sweep": {"0.005": {"verdicts": v(1, -0.1, 0.868, 3)},
                                                 "1e-06": {"verdicts": v(2, 0.01, 0.880, 2)},
                                                 "0.001": {"verdicts": v(1, -0.1, 0.868, 3, False, "Jev ahead", "inconclusive")},
                                                 "0.01": {"verdicts": v(1, -0.2, 0.860, 3, c1="level, inconclusive")}}}
    m = A26.moved(r)
    assert {(x["clip"], x["verdict"]) for x in m} == {
        ("1e-06", "a2_ranks bcts/idodtd"), ("1e-06", "Kev-4B minus Jev bcts idodtd"),
        ("1e-06", "F6 FlakeBench/bcts/top2 Jev vs Clef"), ("1e-06", "A18 flakebench coverage rank"),
        ("0.001", "Platt Brier skill above 0, flakebench"), ("0.001", "A3 fb_macro_f1 Jev − Clef-flash"),
        ("0.001", "A23 top_models Kev-4B − Jev, BCTS"), ("0.01", "C1 primary Jev")}
    assert A26._pair_verdict({"diff": {"lo": 0.01, "hi": 0.2}}) == "Kev-4B ahead"
    assert A26._pair_verdict({"diff": {"lo": -0.2, "hi": -0.01}}) == "Jev ahead"


# ---------------------------------------------------------------- the saved report

def test_saved_report_is_consistent():
    res = json.loads((OUT / "jev_resolution.json").read_text(encoding="utf-8"))
    md = (OUT / "jev_resolution.md").read_text(encoding="utf-8")
    assert res["clips"] == ["1e-06", "0.001", "0.005", "0.01"] and res["published_clip"] == "0.005"
    assert list(res["b_sweep"]) == res["clips"] and res["n_checked"] > 100
    pub = _published()
    at = res["b_sweep"]["0.005"]["rows"]
    assert at["reproflake"]["bcts"]["macro_f1"] == pytest.approx(
        pub["t7"]["models"]["Jev"]["per_seed"]["zero-shot"]["bcts"]["all"]["macro_f1"], abs=1e-9)
    assert at["flakebench"]["bcts"]["flaky_only_macro_f1"] == pytest.approx(
        pub["s"]["margins"]["bcts"]["rows"]["Jev"]["flakebench"]["value"]["point"], abs=1e-9)
    for c in res["clips"]:                                    # raw FlakeBench and IDoFT scores are clip-free
        for d in A26.DETECTION:
            assert res["b_sweep"][c]["rows"]["detection"][d]["raw"]["auprc_pooled"] == at["detection"][d]["raw"]["auprc_pooled"]
    assert all(a["commit"] for a in res["a_clip_record"]["artifacts"])
    assert all(v == 0.005 for a in res["a_clip_record"]["artifacts"] for v in a["clips"].values() if v is not None)
    assert "## (a)" in md and "## (b)" in md and "## (c)" in md and "## (d)" in md
    for path in (OUT / "jev_resolution.md", OUT / "jev_resolution.json"):
        text = path.read_text(encoding="utf-8")
        for word in ("issue", "T4", "A22"):
            assert word not in text, (path.name, word)
