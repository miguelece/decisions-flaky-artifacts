"""Follow-up L7 (the project decisions of 2026-11-24): per-class F1 and the fold tallies on hand-built
predictions, Spearman's rho with ties, the cell filter, the training-count source, one toy dataset end to end, the
checks against F4's and L3's saved numbers, the barred-word scan, and the saved report."""
import importlib.util
import json
import math
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


L = _load("category_f1")
SAVED = json.loads((L.OUT / "category_f1.json").read_text(encoding="utf-8"))
F4 = json.loads(L.F4_JSON.read_text(encoding="utf-8"))
L3 = json.loads(L.L3_JSON.read_text(encoding="utf-8"))["l3"]

# Hand-built: classes 1-3, two folds. Fold 1: class 3 has a positive and is never predicted (F1 0). Fold 2: class 3
# has no positive and no prediction (undefined).
Y = [1, 1, 2, 2, 3, 1, 2, 2]
FOLD = [1, 1, 1, 1, 1, 2, 2, 2]
PRED = [1, 2, 2, 1, 1, 1, 1, 2]
TALLY = {"1": {"tp": [1, 1, 0], "npred": [3, 2, 0], "npos": [2, 2, 1]},
         "2": {"tp": [1, 1, 0], "npred": [2, 1, 0], "npos": [1, 2, 0]}}


def test_f1_definition():
    assert L.f1(0, 0, 0) is None and L.f1(0, 3, 0) is None          # no positive: undefined
    assert L.f1(0, 0, 3) == 0.0                                     # positives, never predicted: 0
    assert math.isclose(L.f1(2, 4, 2), 4 / 6) and L.f1(3, 3, 3) == 1.0


def test_tally_and_pooled_on_hand_built_predictions():
    assert L.tally(PRED, Y, FOLD, [1, 2, 3], [1, 2]) == TALLY
    per, macro = L.pooled(TALLY)                                    # class 1: 2/5/3; class 2: 2/3/4; class 3: 0/0/1
    assert np.allclose(per, [0.5, 4 / 7, 0.0]) and math.isclose(macro, (0.5 + 4 / 7) / 3)
    per2, macro2 = L.pooled({"2": TALLY["2"]})                      # undefined class counts 0 in the macro mean
    assert per2[2] is None and np.allclose(per2[:2], [2 / 3, 2 / 3]) and math.isclose(macro2, 4 / 9)


def test_summarise_seed_mean_sd_and_undefined_cells():
    other = json.loads(json.dumps(TALLY))
    other["1"]["tp"][0] = 2                                         # seed b: class a fold 1 F1 = 4/5
    got = L.summarise({"a": TALLY, "b": other}, ["x", "y", "z"])
    c = got["f1"]["1"]["x"]
    assert np.allclose([c["per_seed"]["a"], c["per_seed"]["b"]], [0.4, 0.8])
    assert math.isclose(c["mean"], 0.6) and math.isclose(c["sd"], np.std([0.4, 0.8], ddof=1))
    assert got["f1"]["1"]["z"]["mean"] == 0.0 and got["f1"]["2"]["z"] == {"mean": None, "sd": None,
                                                                          "per_seed": {"a": None, "b": None}}
    assert L.summarise({"a": TALLY}, ["x", "y", "z"])["f1"]["1"]["x"]["sd"] is None    # one seed: no SD
    assert math.isclose(got["macro_f1_pooled"]["mean"], np.mean(list(got["macro_f1_pooled"]["per_seed"].values())))


def test_spearman_with_ties():
    assert math.isclose(L.spearman([1, 2, 2, 3], [1, 3, 2, 4]), 3 / math.sqrt(10))     # average ranks; ordinal: 0.8
    assert math.isclose(L.spearman([5, 1, 3], [0.2, 0.9, 0.5]), -1.0)
    x, y = [3, 1, 4, 1, 5, 9, 2, 6], [0.2, 0.7, 0.1, 0.8, 0.3, 0.3, 0.0, 0.5]
    assert math.isclose(L.spearman(x, y), spearmanr(x, y).statistic)
    assert L.spearman([1, 2], [1, 2]) is None                       # fewer than three cells
    assert L.spearman([4, 4, 4], [0.1, 0.2, 0.3]) is None            # constant
    assert L.MIN_CELLS == 3


def test_cells_keep_only_folds_with_test_positives():
    f1_table = {"1": {"a": 0.5, "b": 0.0}, "2": {"a": 0.9, "b": None}, "3": {"a": 0.1, "b": 0.4}}
    train = {"1": {"a": 10, "b": 3}, "2": {"a": 12, "b": 4}, "3": {"a": 8, "b": 5}}
    npos = {"1": {"a": 4, "b": 1}, "2": {"a": 2, "b": 0}, "3": {"a": 1, "b": 6}}
    assert L.cells(f1_table, train, npos) == ([10, 3, 12, 8, 5], [0.5, 0.0, 0.9, 0.1, 0.4])
    got = L.correlate(f1_table, train, npos)
    assert got["n"] == 5 and math.isclose(got["rho"], spearmanr([10, 3, 12, 8, 5], [0.5, 0.0, 0.9, 0.1, 0.4]).statistic)


def _toy_panel():
    labels = ["non-flaky", "a", "b"]
    y = np.array([1, 2, 0, 1, 2, 2])
    fold = np.array([1, 1, 1, 2, 2, 2])
    return SimpleNamespace(labels=labels, cats=[1, 2], y=y, fold=fold, flaky=np.isin(y, [1, 2]), folds=[1, 2],
                           train_counts={1: np.array([7.0, 2.0]), 2: np.array([5.0, 9.0])},
                           val_counts={1: np.array([1.0, 1.0]), 2: np.array([0.0, 3.0])})


def test_training_counts_come_from_the_training_portion():
    assert L.train_table(_toy_panel()) == {"1": {"a": 7, "b": 2}, "2": {"a": 5, "b": 9}}


def test_score_dataset_on_a_toy_panel():
    # test 0 has its non-flaky column highest: the prediction is still the best flaky category (a)
    P = np.array([[0.8, 0.15, 0.05], [0.1, 0.2, 0.7], [0.9, 0.05, 0.05], [0.2, 0.3, 0.5], [0.1, 0.1, 0.8],
                  [0.1, 0.6, 0.3]])
    models = {"M": {"kind": "fine-tuned", "per_seed": {42: {"raw": P, "bcts": P[:, [0, 2, 1]]}}},
              "H": {"kind": "zero-shot", "per_seed": {"zero-shot": {"raw": P, "bcts": P}}},
              "B": {"kind": "baseline", "per_seed": {"fit": {"raw": P}}}}
    got = L.score_dataset(_toy_panel(), models)
    assert set(got["models"]) == {"M"} and set(got["excluded"]) == {"H", "B"}
    assert got["test_positives"] == {"1": {"a": 1, "b": 1}, "2": {"a": 1, "b": 2}}
    raw = got["models"]["M"]["raw"]
    assert raw["counts"]["42"] == {"1": {"tp": [1, 1], "npred": [1, 1], "npos": [1, 1]},
                                   "2": {"tp": [0, 1], "npred": [1, 2], "npos": [1, 2]}}
    assert raw["f1"]["2"]["a"]["mean"] == 0.0 and math.isclose(raw["f1"]["2"]["b"]["mean"], 0.5)
    assert raw["spearman"]["n"] == 4 and got["pooled_spearman"]["raw"]["n"] == 4


def test_checks_pass_on_the_saved_result_and_fire_on_perturbed_inputs():
    assert L.checks(SAVED, F4, L3) == []

    def perturbed(edit, f4=F4, l3=L3):
        r = json.loads(json.dumps(SAVED))
        f, l = json.loads(json.dumps(f4)), json.loads(json.dumps(l3))
        edit(r, f, l)
        return L.checks(r, f, l)

    fb = lambda r: r["datasets"]["FlakeBench"]

    def f4_macro(r, f, l):
        f["datasets"]["FlakeBench"]["models"]["Kev-4B"]["raw"]["macro_f1"]["per_seed"]["43"] += 1e-8
    assert perturbed(f4_macro) == ["FlakeBench Kev-4B raw seed 43: macro-F1 "
                                   f"{SAVED['datasets']['FlakeBench']['models']['Kev-4B']['raw']['macro_f1_pooled']['per_seed']['43']}"
                                   f" != F4's {F4['datasets']['FlakeBench']['models']['Kev-4B']['raw']['macro_f1']['per_seed']['43'] + 1e-8}"]

    def f4_cat(r, f, l):
        f["datasets"]["ReproFlake"]["models"]["CodeBERT CE"]["bcts"]["TD|f1"]["per_seed"]["44"] += 1e-6
    assert perturbed(f4_cat) == ["ReproFlake CodeBERT CE bcts seed 44 TD: F1 "
                                 f"{SAVED['datasets']['ReproFlake']['models']['CodeBERT CE']['bcts']['pooled_f1']['44']['TD']}"
                                 " != F4's"]

    def train(r, f, l):
        l["ReproFlake"]["train"]["1"]["NIO"] += 1
    assert perturbed(train) == ["ReproFlake: training counts differ from L3's"]

    def tp(r, f, l):
        fb(r)["models"]["CodeBERT CE"]["bcts"]["counts"]["42"]["3"]["tp"][0] += 1
    got = perturbed(tp)
    assert "FlakeBench CodeBERT CE bcts: F1 not as recomputed from the counts" in got
    assert any(g.startswith("FlakeBench CodeBERT CE bcts seed 42: macro-F1") for g in got)

    def rho(r, f, l):
        fb(r)["models"]["RLCD Laya-512"]["raw"]["spearman"]["rho"] += 0.01
    assert perturbed(rho) == ["FlakeBench RLCD Laya-512 raw: correlation not as recomputed"]

    def pooled_rho(r, f, l):
        fb(r)["pooled_spearman"]["bcts"]["n"] -= 1
    assert perturbed(pooled_rho) == ["FlakeBench bcts: pooled correlation not as recomputed"]

    def missing(r, f, l):
        del fb(r)["models"]["FlakyLens focal"]
    assert perturbed(missing)[0].startswith("FlakeBench: trained models")

    def positives(r, f, l):
        f["datasets"]["FlakeBench"]["facts"]["time"]["per_fold"]["2"] += 1
    assert perturbed(positives) == ["FlakeBench time: test counts differ from F4's"]


def test_barred_scan():
    l14 = _load("conflict_counts")
    assert L.BARRED == l14.BARRED
    assert L.barred("an issue and a lesson") == ["issue", "lesson"] and L.barred("plain text") == []


def test_saved_report():
    for ds in L.DATASETS:
        d = SAVED["datasets"][ds]
        assert d["train"] == L3[ds]["train"]
        trained = {n for n, m in F4["datasets"][ds]["models"].items() if m["kind"] == "fine-tuned"}
        assert set(d["models"]) == trained and len(trained) == 5
        n_cells = sum(v > 0 for k in d["test_positives"] for v in d["test_positives"][k].values())
        for name in d["models"]:
            for meth in L.METHODS:
                assert d["models"][name][meth]["spearman"]["n"] == n_cells
        assert all(d["pooled_spearman"][m]["n"] == 5 * n_cells for m in L.METHODS)
    assert SAVED["datasets"]["ReproFlake"]["test_positives"]["2"]["NIO"] == 0
    md = (L.OUT / "category_f1.md").read_text(encoding="utf-8")
    assert md == L.render(SAVED)
    assert "Descriptive only" in md
    assert not L.barred(md + json.dumps(SAVED, indent=1, ensure_ascii=False))
