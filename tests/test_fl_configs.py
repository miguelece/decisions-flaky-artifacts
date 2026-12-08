"""FL: FlakyLens's recipe on FlakeBench (project decision, 2026-11-12: "Run now, hold numbers", "Patience 5"). The two configs
against E6/E17's recipe and the CE configs they pair with, and the release (project decision, 2026-11-24): FL in the shared
FlakeBench lists, nothing held back by A30, and no shared output saying it was not run."""
import importlib.util
import re
from pathlib import Path

import pytest

from src import pipeline as P

ROOT = Path(__file__).resolve().parents[1]
FL = {"codebert_focal_flakebench": "codebert_ce", "codebert_focal_flakebench_sixway": "codebert_ce_sixway"}
TEXT = {".md", ".json", ".tex", ".csv", ".txt", ".tsv"}


@pytest.mark.parametrize("name,ce", sorted(FL.items()))
def test_recipe_is_e6_e17s_on_the_ce_configs_task(name, ce):
    cfg, ref, e17 = (P.load_config(ROOT / f"configs/{n}.yaml") for n in (name, ce, "codebert_focal_reproflake"))
    assert cfg["name"] == name and cfg["model"] == "codebert" and cfg["dataset"] == "flakebench"
    assert (cfg["task"], cfg["calibration"], cfg["seed"]) == (ref["task"], ref["calibration"], ref["seed"])
    assert cfg["codebert"] == e17["codebert"] == {"loss": "focal", "weighted": True, "lr": 1.0e-5, "batch_size": 8,
                                                  "max_epochs": 40, "patience": 5}
    assert {k: v for k, v in ref["codebert"].items() if k not in ("loss", "weighted")} == \
        {k: v for k, v in cfg["codebert"].items() if k not in ("loss", "weighted")}     # only the loss differs


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_fl_is_released_on_flakebench():
    """The hold was lifted on 2026-11-24 (the working notes). FL enters
    the shared FlakeBench lists the way CodeBERT CE does, under the same name as on ReproFlake and IDoFT: the binary
    run for detection, the six-way run for categorization. A30 holds nothing back any more."""
    assert _load("fresh_runs").HELD_RUNS == ()
    det = {name: src for _, name, src in _load("usefulness").DETECTION["flakebench"]}
    assert det["FlakyLens focal"] == ("run", "codebert_focal_flakebench", "binary", (42, 43, 44))
    assert _load("per_category").FB_TRAINED["codebert_focal_flakebench_sixway"] == "FlakyLens focal"
    assert "FlakyLens focal" in _load("final_rq2").FB_MODELS
    assert _load("decisions").RUN_MODELS["codebert_focal_flakebench"] == "platt"


NOT_RUN = re.compile(r"FlakyLens[^.\n]{0,120}\b(?:not run|no FlakeBench (?:categorization )?run|has no FlakeBench)\b"
                     r"|\b(?:not run|has no FlakeBench run)[^.\n]{0,120}FlakyLens", re.I)


def test_no_shared_output_says_fl_was_not_run():
    """FL ran, so no shared output may say FlakyLens's recipe was "not run" on FlakeBench (`cd4bf77` fixed one)."""
    hits = []
    for p in (ROOT / "results/final").rglob("*"):
        if p.is_file() and p.suffix in TEXT and NOT_RUN.search(p.read_text(encoding="utf-8", errors="replace")):
            hits.append(str(p.relative_to(ROOT)))
    assert hits == []
    assert NOT_RUN.search("FlakyLens focal is not run on FlakeBench")
    assert NOT_RUN.search("FlakyLens had no FlakeBench categorization run")
    assert not NOT_RUN.search("FlakyLens focal is reported on FlakeBench. Hosted models were not run twice.")
