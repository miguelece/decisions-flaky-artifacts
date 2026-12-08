"""The pipeline's four-way ReproFlake task (configs, targets, question, evaluation; no GPU)."""
from pathlib import Path

import numpy as np
import pytest
import yaml

from src import pipeline as P

ROOT = Path(__file__).resolve().parents[1]
CONFIGS = ["codebert_ce_reproflake", "codebert_focal_reproflake", "laya512_rlcd_advnone_reproflake",
           "laya512_ce_reproflake"]


def _cfg(tmp_path, **kw):
    path = tmp_path / "c.yaml"
    path.write_text(yaml.safe_dump({"name": "x", "model": "codebert", **kw}), encoding="utf-8")
    return path


def test_fourway_and_reproflake_go_together(tmp_path):
    with pytest.raises(ValueError):
        P.load_config(_cfg(tmp_path, task="sixway", dataset="reproflake"))
    with pytest.raises(ValueError):
        P.load_config(_cfg(tmp_path, task="fourway", dataset="flakebench"))
    cfg = P.load_config(_cfg(tmp_path, task="fourway", dataset="reproflake"))
    assert cfg["calibration"] == ["raw", "ts", "bcts"]


@pytest.mark.parametrize("name", CONFIGS)
def test_reproflake_configs_load(name):
    cfg = P.load_config(ROOT / "configs" / f"{name}.yaml")
    assert (cfg["task"], cfg["dataset"], cfg["name"]) == ("fourway", "reproflake", name)
    assert not cfg.get(cfg["model"], {}).get("rl_balanced")


def test_targets_and_prior():
    recs = [{"category": c, "label_binary": 1} for c in ("ID", "ID", "TD", "OD")]
    assert [P.target(r, "fourway") for r in recs] == [0, 0, 3, 1]
    assert P.class_prior(recs, "fourway").tolist() == [0.5, 0.25, 0.0, 0.25]
    assert P.n_classes("fourway") == 4 and P.n_classes("sixway") == 6 and P.n_classes("binary") == 2


def test_fourway_question_is_the_approved_text():
    q = P.choice_question("fourway")
    assert q["ins"] == "Which kind of flakiness does this flaky test have?"
    assert list(q["crit"]) == ["ID", "OD", "NIO", "TD"]
    assert q["crit"]["OD"] == "Depends on state left behind by other tests that ran before it."
    six = P.choice_question("sixway")                           # FlakeBench's question is unchanged
    assert six["ins"] == P.CATEGORY_QUESTION and list(six["crit"]) == P.CATEGORIES


def test_evaluate_fourway_and_summary():
    cats = ["ID", "ID", "OD", "TD", "NIO"]
    rows = [{"test_id": f"t{i}", "category": c, "project": "o/p", "label_binary": 1} for i, c in enumerate(cats)]
    probs = np.array([[.7, .1, .1, .1], [.6, .2, .1, .1], [.1, .7, .1, .1], [.1, .1, .1, .7], [.7, .1, .1, .1]])
    m = P.evaluate({"task": "fourway", "dataset": "reproflake"}, rows, {"raw": probs}, {"raw": {}})
    s = m["methods"]["raw"]["fourway"]
    assert m["by_category"] == {"ID": 2, "OD": 1, "NIO": 1, "TD": 1}
    assert s["accuracy"] == 0.8
    assert s["macro_f1_three_way"] == 1.0                      # the one error is the NIO test
    assert s["per_category_auprc"]["per_category"]["TD"]["auprc"] == 1.0
    table = P.summary_rows({"task": "fourway", "name": "x"}, m)
    assert "| x / raw | " in table and "AUPRC NIO" in table
