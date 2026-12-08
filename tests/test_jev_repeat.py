"""Jev's repeat run: paths, the spend cap, the differences, the verdict rule, and the scorer's wiring on the context
experiment's own run."""
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("jev_repeat", ROOT / "scripts" / "jev_repeat.py")
jev_repeat = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(jev_repeat)


def test_run2_paths_and_spend_cap():
    assert jev_repeat.run2_path("idoft", "no_sentence") == ROOT / "results/jev_repeat/idoft_no_sentence_r2/jev.jsonl"
    assert jev_repeat.CAP_USD == 2.0 and jev_repeat.VERSION == "typesafe/jev-1.13-20260917"


def test_differences_cover_repeat_sentence_and_context_in_both_runs():
    d = {n: (a, b) for n, a, b in jev_repeat.differences()}
    assert d["repeat sentence"] == ("sentence@2", "sentence@1")
    assert d["sentence run 2"] == ("sentence@2", "no_sentence@2")
    assert d["context run 1"] == ("no_sentence@1", "test_only@1")
    assert len(d) == 7


def _d(point, lo, hi):
    return {"auprc": {"point": point, "lo": lo, "hi": hi, "excludes_zero": lo > 0 or hi < 0}}


def test_verdict_counts_only_when_every_condition_holds():
    base = {"repeat sentence": _d(0.002, -0.01, 0.01), "repeat no_sentence": _d(-0.003, -0.01, 0.01),
            "sentence run 1": _d(0.007, 0.001, 0.012), "sentence run 2": _d(0.006, 0.002, 0.011)}
    v = jev_repeat.verdict(base, "auprc")
    assert v["counts"] and v["repeat_size"] == pytest.approx(0.003)
    flip = {**base, "sentence run 2": _d(-0.006, -0.011, -0.002)}
    assert not jev_repeat.verdict(flip, "auprc")["counts"]
    wide = {**base, "sentence run 2": _d(0.006, -0.001, 0.011)}
    assert not jev_repeat.verdict(wide, "auprc")["counts"]
    noisy = {**base, "repeat sentence": _d(0.0065, -0.01, 0.02)}
    v = jev_repeat.verdict(noisy, "auprc")
    assert not v["counts"] and not v["above_repeat"]


@pytest.mark.parametrize("dataset", jev_repeat.DATASETS)
def test_score_wiring_on_run1_against_itself(dataset, monkeypatch):
    if not all(Path(p).exists() for p in jev_repeat.RUN1[dataset].values()):
        pytest.skip("context experiment answers not present")
    import json
    from src.data.datasets import IDOFT_CSV
    if dataset == "idoft" and not Path(IDOFT_CSV).exists():
        pytest.skip(f"{IDOFT_CSV} not present")
    monkeypatch.setattr(jev_repeat, "run2_path", lambda ds, arm: jev_repeat.RUN1[ds][arm])
    out = jev_repeat.score_dataset(dataset)
    for m, block in out["methods"].items():
        for a in jev_repeat.ARMS:
            assert block["differences"][f"repeat {a}"] and all(
                v["point"] == 0 for v in block["differences"][f"repeat {a}"].values() if v["point"] is not None)
    # The sentence and context differences in run 1 are the context experiment's own.
    context = json.loads((ROOT / f"results/context/score_{dataset}.json").read_text(encoding="utf-8"))
    for m in out["methods"]:
        mine = out["methods"][m]["differences"]
        theirs = context["jev"]["methods"][m]["differences"]
        for name, key in (("sentence run 1", "sentence"), ("context run 1", "context")):
            for stat, v in mine[name].items():
                if stat in theirs[key] and v["point"] is not None:
                    assert v["point"] == pytest.approx(theirs[key][stat]["point"], abs=1e-12)
                    assert v["lo"] == pytest.approx(theirs[key][stat]["lo"], abs=1e-12)
