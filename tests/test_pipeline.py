"""The pipeline's data, calibration and scoring path on real fold 1 with stand-in logits (no GPU)."""
import json
from pathlib import Path

import numpy as np
import pytest

from src.data.datasets import FLAKEBENCH_CSV
from src.pipeline import (CATEGORIES, ROOT, calibrate, evaluate, fold_splits, load_config, read_predictions,
                          summary_rows, target, write_predictions)

pytestmark = pytest.mark.skipif(not Path(FLAKEBENCH_CSV).exists(), reason="data/raw absent")


@pytest.fixture(scope="module")
def splits():
    return fold_splits(1)


def _logits(rows, task, rng):
    """Stand-in logits with some signal: the true class gets +1.5."""
    k = 2 if task == "binary" else len(CATEGORIES)
    z = rng.normal(0, 1, (len(rows), k))
    z[:, 0] += 3.0                                              # mostly non-flaky
    z[np.arange(len(rows)), [target(r, task) for r in rows]] += 1.5
    return z


def test_fold_splits_match_the_frozen_file(splits):
    frozen = json.loads((ROOT / "data/processed/folds/flakebench.json").read_text(encoding="utf-8"))
    s1 = frozen["splits"][0]
    assert (len(splits["train"]), len(splits["val"]), len(splits["test"])) == (s1["train"], s1["val"], s1["test"])
    ids = {k: {r["test_id"] for r in v} for k, v in splits.items()}
    assert not (ids["train"] & ids["val"]) and not (ids["train"] & ids["test"]) and not (ids["val"] & ids["test"])
    assert sum(r["label_binary"] for r in splits["test"]) == s1["test_flaky"]


@pytest.mark.parametrize("config", ["configs/codebert_ce.yaml", "configs/laya512_ce_sixway.yaml"])
def test_calibrate_and_evaluate(splits, config, tmp_path):
    cfg = load_config(ROOT / config)
    rng = np.random.default_rng(0)
    zv, zt = _logits(splits["val"], cfg["task"], rng), _logits(splits["test"], cfg["task"], rng)
    probs, info = calibrate(cfg, splits["val"], zv, splits["test"], zt, splits["train"])
    assert set(probs) == set(cfg["calibration"])
    for p in probs.values():
        assert p.shape == zt.shape and np.allclose(p.sum(1), 1)
    em = "platt_em" if cfg["task"] == "binary" else "bcts_em"
    assert info[em]["em"]["converged"]
    metrics = evaluate(cfg, splits["test"], probs, info)
    assert metrics["n_test"] == len(splits["test"])
    assert metrics["methods"]["raw"]["detection"]["overall"]["auprc"] > metrics["flaky_rate"]
    if cfg["task"] == "sixway":
        assert set(metrics["methods"]["raw"]["sixway"]["per_category_f1"]) == set(CATEGORIES)
    # The baselines are the length baselines' own fold-1 predictions: their AUPRC equals their per-fold value.
    lb = json.loads((ROOT / "results/length_baselines/length_baselines.json").read_text(encoding="utf-8"))
    for name in ("length", "length+boundary"):
        want = lb["runs"]["flakebench/fresh"]["baselines"][name]["per_fold"]["1"]["auprc"]
        assert metrics["baselines"][name]["detection"]["overall"]["auprc"] == pytest.approx(want)
    assert "| length |" in summary_rows(cfg, metrics)
    write_predictions(tmp_path / "p.jsonl", splits["test"], zt, [False] * len(zt), 1, 42, cfg["task"])
    back = read_predictions(tmp_path / "p.jsonl")
    assert len(back) == len(zt) and back[0]["test_id"] == splits["test"][0]["test_id"]
    assert set(back[0]) == {"test_id", "fold", "seed", "label", "probs", "logits", "truncated"}


@pytest.fixture(scope="module")
def idoft_splits():
    return fold_splits(1, "idoft")


def test_idoft_fold_splits_match_the_frozen_file(idoft_splits):
    frozen = json.loads((ROOT / "data/processed/folds/idoft.json").read_text(encoding="utf-8"))
    s1 = frozen["splits"][0]
    s = idoft_splits
    assert (len(s["train"]), len(s["val"]), len(s["test"])) == (s1["train"], s1["val"], s1["test"])
    assert sum(r["label_binary"] for r in s["test"]) == s1["test_flaky"]
    assert all(r["dataset"] == "idoft" for rows in s.values() for r in rows)


@pytest.mark.parametrize("config", ["configs/codebert_ce_idoft.yaml", "configs/laya512_rlcd_advnone_idoft.yaml",
                                    "configs/laya512_ce_idoft.yaml"])
def test_idoft_configs_match_their_flakebench_models(config):
    cfg = load_config(ROOT / config)
    fb = load_config(ROOT / config.replace("_idoft", ""))
    assert cfg["dataset"] == "idoft" and cfg["name"] == fb["name"] + "_idoft" and not cfg["keep_comments"]
    assert {k: v for k, v in cfg.items() if k not in ("name", "dataset")} == \
           {k: v for k, v in fb.items() if k not in ("name", "dataset")}


@pytest.mark.parametrize("config", ["configs/codebert_ce_idoft_comments.yaml",
                                    "configs/laya512_rlcd_advnone_idoft_comments.yaml"])
def test_javadoc_kept_arm_configs_differ_from_stripped_only_in_comments(config):
    cfg = load_config(ROOT / config)
    stripped = load_config(ROOT / config.replace("_comments", ""))
    assert cfg["keep_comments"] and not stripped["keep_comments"] and cfg["name"] == stripped["name"] + "_comments"
    assert {k: v for k, v in cfg.items() if k not in ("name", "keep_comments")} == \
           {k: v for k, v in stripped.items() if k not in ("name", "keep_comments")}


@pytest.mark.parametrize("base", ["codebert_ce_idoft", "codebert_ce_idoft_comments", "codebert_ls", "codebert_ls_sixway"])
def test_patience_check_configs_differ_only_in_patience(base):
    """Each patience-20 rerun config is its patience-5 config with patience 20."""
    p5, p20 = load_config(ROOT / f"configs/{base}.yaml"), load_config(ROOT / f"configs/{base}_p20.yaml")
    assert p20["name"] == base + "_p20" and p5["codebert"]["patience"] == 5 and p20["codebert"]["patience"] == 20
    assert p20["codebert"]["max_epochs"] == 40
    strip = lambda c: {**{k: v for k, v in c.items() if k != "name"}, "codebert": {**c["codebert"], "patience": None}}
    assert strip(p20) == strip(p5)


def test_saved_weights_config_differs_only_in_saving():
    """codebert_ce_saved is CodeBERT CE with trained weights saved (reusable for later scoring): codebert_ce with
    save_weights on; saving is off by default."""
    base, saved = load_config(ROOT / "configs/codebert_ce.yaml"), load_config(ROOT / "configs/codebert_ce_saved.yaml")
    assert saved["save_weights"] and not base["save_weights"] and saved["name"] == "codebert_ce_saved"
    assert {k: v for k, v in saved.items() if k not in ("name", "save_weights")} == \
           {k: v for k, v in base.items() if k not in ("name", "save_weights")}


def test_run_codebert_saves_weights_only_when_asked(splits, tmp_path, monkeypatch):
    """The restored model and tokenizer go to weights_dir; without it nothing is written (stand-in model)."""
    from src import pipeline as P
    from src.models import codebert as C
    saved = []

    class Fake:
        pad_token_id = 0

        def save_pretrained(self, d):
            saved.append((type(self).__name__, Path(d)))

    class Model(Fake):
        pass

    monkeypatch.setattr(C, "train", lambda *a, **k: (Model(), Fake(), {"best_epoch": 1}))
    monkeypatch.setattr(C, "encode", lambda tok, texts: (texts, [False] * len(texts)))
    monkeypatch.setattr(C, "predict_logits", lambda model, ids, pad, device: np.zeros((len(ids), 2)))
    cfg = load_config(ROOT / "configs/codebert_ce_saved.yaml")
    small = {s: rows[:3] for s, rows in splits.items()}
    _, info = P.run_codebert(cfg, small, "cpu", lambda m: None)
    assert saved == [] and "weights_dir" not in info
    _, info = P.run_codebert(cfg, small, "cpu", lambda m: None, weights_dir=tmp_path / "w")
    assert saved == [("Model", tmp_path / "w"), ("Fake", tmp_path / "w")] and info["weights_dir"] == str(tmp_path / "w")


@pytest.mark.parametrize("base", ["laya512_ce_idoft", "laya512_rlcd_advnone_idoft", "codebert_ce_idoft",
                                  "codebert_focal_idoft"])
def test_xfb_configs_differ_only_in_extra_scoring(base):
    """The _xfb configs train exactly as their IDoFT configs and also score FlakeBench."""
    a, b = load_config(ROOT / f"configs/{base}.yaml"), load_config(ROOT / f"configs/{base}_xfb.yaml")
    assert b["extra_test"] == "flakebench" and a["extra_test"] is None and b["name"] == base + "_xfb"
    assert {k: v for k, v in a.items() if k not in ("name", "extra_test")} == \
           {k: v for k, v in b.items() if k not in ("name", "extra_test")}


def test_focal_idoft_config_differs_from_ce_idoft_only_in_the_loss():
    """FlakyLens (focal, balanced alpha) on IDoFT at CodeBERT CE's settings, patience 5."""
    ce, fl = load_config(ROOT / "configs/codebert_ce_idoft.yaml"), load_config(ROOT / "configs/codebert_focal_idoft.yaml")
    assert fl["codebert"] == {**ce["codebert"], "loss": "focal", "weighted": True}
    assert fl["codebert"]["patience"] == 5
    assert {k: v for k, v in fl.items() if k not in ("name", "codebert")} == \
           {k: v for k, v in ce.items() if k not in ("name", "codebert")}


def test_rlcd_sixway_config_is_ce_sixway_with_the_rlcd_term():
    ce = load_config(ROOT / "configs/laya512_ce_sixway.yaml")
    rl, rl_bin = load_config(ROOT / "configs/laya512_rlcd_advnone_sixway.yaml"), load_config(ROOT / "configs/laya512_rlcd_advnone.yaml")
    assert rl["laya"] == rl_bin["laya"] and rl["task"] == "sixway"
    assert {k: v for k, v in rl.items() if k not in ("name", "laya")} == {k: v for k, v in ce.items() if k not in ("name", "laya")}


def test_extra_test_rows_are_every_fold_test():
    from src.pipeline import extra_test_rows
    rows = extra_test_rows("flakebench")
    assert len(rows) == 8210 and sum(r["label_binary"] for r in rows) == 276


def test_run_codebert_scores_the_extra_split(splits, monkeypatch):
    from src import pipeline as P
    from src.models import codebert as C

    class Fake:
        pad_token_id = 0

    monkeypatch.setattr(C, "train", lambda *a, **k: (Fake(), Fake(), {"best_epoch": 1}))
    monkeypatch.setattr(C, "encode", lambda tok, texts: (texts, [False] * len(texts)))
    monkeypatch.setattr(C, "predict_logits", lambda model, ids, pad, device: np.zeros((len(ids), 2)))
    cfg = load_config(ROOT / "configs/codebert_ce_idoft_xfb.yaml")
    small = {**{s: rows[:3] for s, rows in splits.items()}, "extra": splits["test"][:5]}
    out, _ = P.run_codebert(cfg, small, "cpu", lambda m: None)
    assert set(out) == {"val", "test", "extra"} and out["extra"][0].shape == (5, 2)


def test_extra_test_must_be_another_dataset_and_binary(tmp_path):
    for body in ("configs/codebert_ce.yaml", "configs/laya512_ce_sixway.yaml"):
        (tmp_path / "c.yaml").write_text((ROOT / body).read_text(encoding="utf-8") + "extra_test: flakebench\n",
                                         encoding="utf-8")
        with pytest.raises(ValueError, match="another dataset"):
            load_config(tmp_path / "c.yaml")


def test_save_weights_is_refused_for_laya(tmp_path):
    cfg = (ROOT / "configs/laya512_ce.yaml").read_text(encoding="utf-8") + "save_weights: true\n"
    (tmp_path / "c.yaml").write_text(cfg, encoding="utf-8")
    with pytest.raises(ValueError, match="CodeBERT only"):
        load_config(tmp_path / "c.yaml")


def test_idoft_evaluate_uses_idoft_baselines(idoft_splits):
    cfg = load_config(ROOT / "configs/codebert_ce_idoft.yaml")
    rng = np.random.default_rng(0)
    s = idoft_splits
    zv, zt = _logits(s["val"], "binary", rng), _logits(s["test"], "binary", rng)
    probs, info = calibrate(cfg, s["val"], zv, s["test"], zt, s["train"])
    metrics = evaluate(cfg, s["test"], probs, info)
    overall = metrics["methods"]["raw"]["detection"]["overall"]
    assert metrics["methods"]["raw"]["detection"]["per_category"] == {}
    assert 0 < overall["auprc_nonflaky_positive"] < 1
    assert len(metrics["methods"]["raw"]["detection"]["ci"]["auprc_nonflaky_positive"]) == 3
    lb = json.loads((ROOT / "results/length_baselines/length_baselines.json").read_text(encoding="utf-8"))
    for name in ("length", "length+boundary"):
        want = lb["runs"]["idoft/fresh"]["baselines"][name]["per_fold"]["1"]["auprc"]
        assert metrics["baselines"][name]["detection"]["overall"]["auprc"] == pytest.approx(want)


def test_idoft_refuses_the_sixway_task(tmp_path):
    p = tmp_path / "c.yaml"
    p.write_text("name: x\nmodel: codebert\ntask: sixway\ndataset: idoft\n", encoding="utf-8")
    with pytest.raises(ValueError, match="IDoFT"):
        load_config(p)


def test_calibration_refuses_test_ids_in_validation(splits):
    cfg = load_config(ROOT / "configs/codebert_ce.yaml")
    z = np.zeros((len(splits["val"]), 2))
    with pytest.raises(ValueError, match="share"):
        calibrate(cfg, splits["val"], z, splits["val"], z, splits["train"])


def test_balanced_config_and_training_rows():
    """Balanced training: codebert_ce on each fold's balanced subsample; validation and test untouched."""
    from src.pipeline import class_prior, training_rows
    ce, bal = load_config(ROOT / "configs/codebert_ce.yaml"), load_config(ROOT / "configs/codebert_ce_balanced.yaml")
    assert bal["train_subsample"] == "balanced" and ce["train_subsample"] is None
    assert {k: v for k, v in ce.items() if k not in ("name", "train_subsample")} == \
           {k: v for k, v in bal.items() if k not in ("name", "train_subsample")}
    train = fold_splits(2)["train"]
    rows = training_rows(bal, train, 2)
    assert class_prior(rows, "binary").tolist() == [0.5, 0.5]
    assert sum(r["label_binary"] for r in rows) == sum(r["label_binary"] for r in train)
    assert training_rows(ce, train, 2) is train
    assert training_rows({**bal, "seed": 43}, train, 2) != rows


def test_train_subsample_is_binary_only(tmp_path):
    body = (ROOT / "configs/codebert_ce_sixway.yaml").read_text(encoding="utf-8") + "train_subsample: balanced\n"
    (tmp_path / "c.yaml").write_text(body, encoding="utf-8")
    with pytest.raises(ValueError):
        load_config(tmp_path / "c.yaml")
