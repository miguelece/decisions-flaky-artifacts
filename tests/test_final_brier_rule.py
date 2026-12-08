"""Write-up W step 5a: binary Brier skill under A17's rule. The rule on hand-built data and against A17's own function,
the bound's stops, the saved rescoring against numbers.tex and numbers.json, values copied by hand, and that no cited
binary Brier skill is left on the pooled share."""
import importlib.util
import json
import re
import sys
from pathlib import Path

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


B = _load("final_brier_rule")
N = _load("final_numbers")
SAVED = json.loads((ROOT / "results/final/brier_rule.json").read_text(encoding="utf-8"))


def _numbers():
    tex = dict(re.findall(r"^\\newcommand\{\\([A-Za-z]+)\}\{([^{}]*)\}$",
                          N.TEX.read_text(encoding="utf-8"), flags=re.M))
    rec = json.loads((N.OUT / "numbers.json").read_text(encoding="utf-8"))
    return tex, rec


def test_rule_on_hand_built_folds():
    y = np.array([1, 0, 0, 0, 1, 1, 0, 0])
    fold = np.array([1, 1, 1, 1, 2, 2, 2, 2])
    p = np.full(8, 0.25)
    # fold 1 share 0.25 (p equals it: Brier = reference there); fold 2 share 0.5
    ref = (4 * 0.1875 + 4 * 0.25) / 8
    brier = (0.5625 + 3 * 0.0625 + 2 * 0.5625 + 2 * 0.0625) / 8
    assert B.skill_rule(p, y, fold) == pytest.approx(1 - brier / ref)
    assert B.skill_rule(p, y, np.ones(8)) == pytest.approx(B.brier_skill_score(p, y))      # one fold: the pooled share
    assert B.skill_rule(p, np.zeros(8), fold) is None


def test_rule_matches_a17s_function():
    A17 = _load("metric_definitions")
    rng = np.random.default_rng(7)
    for _ in range(20):
        n = 200
        y, fold, p = rng.integers(0, 2, n), rng.integers(1, 5, n), rng.random(n)
        assert B.skill_rule(p, y, fold) == pytest.approx(A17.binary_skill_rule(y, fold)(p, np.arange(n)), abs=1e-12)


def _m(pooled, rule, name="AXBrierSkill"):
    return {name: {"pooled": pooled, "rule": rule, "fmt": "3", "source": "x"}}


def test_bound_stops():
    assert B.check_bound(_m(0.05, 0.0515)) == 1
    assert B.check_bound(_m(0.0005, -0.0012)) == 1                     # within the bound of zero: may cross
    assert B.check_bound({**_m(0.5, 0.3, "AXBrierSkillLo"), **_m(0.6, 0.3, "LedgerX")}) == 0   # ends, shares not bounded
    for bad in (_m(0.05, 0.053), _m(-0.05, -0.0525), _m(0.0021, -0.0001)):
        with pytest.raises(SystemExit):
            B.check_bound(bad)


def test_override_keeps_the_pooled_value():
    macros = {"AXBrierSkill": {"value": "0.044", "source": "a.json", "key": "k", "ledger": None}}
    rule = {"macros": {"AXBrierSkill": {"pooled": 0.0443, "rule": 0.0426, "fmt": "3"}}}
    out = N.brier_rule(macros, rule)["AXBrierSkill"]
    assert out["value"] == "0.043" and out["pooled_share"] == {"value": "0.044", "source": "a.json", "key": "k"}
    assert out["source"] == N.BRIER_RULE_SRC and macros["AXBrierSkill"]["value"] == "0.044"
    with pytest.raises(SystemExit):
        N.brier_rule(macros, {"macros": {"AYBrierSkill": rule["macros"]["AXBrierSkill"]}})


def test_saved_rescoring_in_numbers_tex():
    tex, rec = _numbers()
    for name, r in SAVED["macros"].items():
        e = rec["macros"][name]
        assert tex[name] == N.fmt(r["rule"], r["fmt"]) == e["value"], name
        assert e["pooled_share"]["value"] == N.fmt(r["pooled"], r["fmt"]), name
        assert e["source"] == N.BRIER_RULE_SRC


def test_values_copied_by_hand():
    """Pooled values as logged (A13, A23, A25, A14 in the working notes; D78-6 in the ledger); rule values as printed by
    `python scripts/final_brier_rule.py` on 2026-11-11."""
    tex, rec = _numbers()
    pooled = {n: rec["macros"][n]["pooled_share"]["value"] for n in SAVED["macros"]}
    assert pooled["ATwentyThreeJevContextBrierSkillLo"] == "+0.015" and pooled["ATwentyThreeJevContextBrierSkillHi"] == "+0.115"
    assert pooled["ATwentyFiveBrierSkillWithout"] == "0.044" and pooled["ATwentyFiveBrierSkillRelabelled"] == "0.017"
    assert pooled["LedgerDSeventyEightSix"] == "61" and pooled["AThirteenJevContextBrierSkillLo"] == "-0.000"
    want = {"AThirteenJevContextBrierSkill": "+0.054", "AThirteenJevContextBrierSkillLo": "-0.000",
            "AThirteenJevContextBrierSkillHi": "+0.121", "ATwentyThreeJevContextBrierSkill": "+0.054",
            "ATwentyThreeJevContextBrierSkillLo": "+0.016", "ATwentyThreeJevContextBrierSkillHi": "+0.117",
            "ATwentyFiveBrierSkillAll": "0.034", "ATwentyFiveBrierSkillWithout": "0.043",
            "ATwentyFiveBrierSkillRelabelled": "0.016", "AFourteenJevRepeatBrierSkill": "0.003",
            "LedgerDSeventyEightSix": "61", "LedgerPATwentySix": "61"}
    assert {n: tex[n] for n in want} == want
    assert SAVED["pairs_share"]["pairs_tests_removed"] == 88


def test_intermediate_moves_recorded():
    moves = SAVED["intermediate_moves"]
    assert moves[0]["what"] == "F7 without|pooled|test_only" and moves[0]["move"] == pytest.approx(-0.0039, abs=1e-4)
    assert all(abs(m["move"]) < 0.005 for m in moves)
    assert SAVED["cited_within_bound"] == 6


def _j(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def _nudge(d, path, by=1e-6):
    o = d
    keys = path.split("/")
    for k in keys[:-1]:
        o = o[int(k)] if isinstance(o, list) else o[k]
    k = keys[-1]
    if isinstance(o, list):
        o[int(k)] += by
    else:
        o[k] += by
    return d


def test_reproduction_checks_stop():
    """Each part stops when its published value is off by 1e-6 (loads the saved predictions; about 10 s)."""
    a13, a23, brier = _j("results/two_level/two_level.json"), _j("results/equivalence/equivalence.json"), _j("results/metric_definitions/brier.json")
    i13 = next(i for i, r in enumerate(a13["changed"]) if r["key"] == B.CELL + ["brier_skill", "context"])
    with pytest.raises(SystemExit):
        B.a17_cell(brier, _nudge(a13, f"changed/{i13}/new/hi"), a23)
    if (ROOT / "scripts" / "label_noise.py").exists():         # values only without it (nothing to check)
        with pytest.raises(SystemExit):
            B.a25(_nudge(_j("results/label_noise/label_noise.json"), "brier_skill_platt/Kev-4B (binary head) | relabelled"))
    with pytest.raises(SystemExit):
        B.j_repeat(_nudge(_j("results/jev_repeat/repeat.json"), "datasets/idoft/methods/platt/points/sentence@2/brier_skill"),
                   _j("results/rerun_noise/rerun_noise.json"))
    with pytest.raises(SystemExit):
        B.j_repeat(_j("results/jev_repeat/repeat.json"), _nudge(_j("results/rerun_noise/rerun_noise.json"), "keys/brier_skill/jev/max_abs"))
    with pytest.raises(SystemExit):
        B.pairs_share(_nudge(_j("results/context/score_idoft.json"),
                             "sensitivity/without_both_label_pairs/kev/platt/summary/context/brier_skill/mean"))


ON_THE_RULE =("results/metric_definitions/", "results/jev_resolution/", N.BRIER_RULE_SRC)


def test_no_cited_binary_brier_skill_left_on_the_pooled_share():
    """Every Brier skill macro is under the rule (A17, A26, this rescoring, and the final context table, whose Brier
    skill rows W rescored), or is not a skill value (A14's signed-off threshold and its noise statistics for the
    Brier skill key), or is a preliminary RQ3a/RQ3b value carrying its rule_note (project decision, 2026-11-13: "Both, labelled")."""
    _, rec = _numbers()
    noise = ("AFourteenThresholdBrierSkill", "RepAFourteenProposedBrierSkill", "RepAFourteenByDatasetBrierSkill")
    on_rule = ON_THE_RULE + ("results/final/tables/tables.json",)
    left = [n for n, e in rec["macros"].items() if "BrierSkill" in n and not e["source"].startswith(on_rule)
            and not n.startswith(noise) and not e.get("rule_note")]
    assert left == []
    assert all("not under the decision rule" in e["rule_note"] for e in rec["macros"].values() if e.get("rule_note"))
    tab = [e for n, e in rec["macros"].items() if "BrierSkill" in n and e["source"].endswith("tables.json")]
    assert tab and all(e["key"].startswith("rows/context/") for e in tab)  # only the context table, which W rescored
