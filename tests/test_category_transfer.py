"""The category mapping, mapped logits, transfer records and `--score_on` (no GPU)."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.special import softmax

from src.eval.transfer import MAPPED, mapped_label, mapped_logits, mapping, source_question_label
from src.pipeline import CATEGORIES, REPROFLAKE_CATEGORIES

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_the_mapping_is_the_table_king_approved():
    assert mapping("flakebench") == {"unordered collections": "ID", "test order dependency": "OD",
                                     "async wait": "TD", "concurrency": "TD"}
    assert mapping("reproflake") == {"ID": "ID", "OD": "OD", "TD": "TD"}
    for left_out, ds in (("time", "flakebench"), ("non-flaky", "flakebench"), ("NIO", "reproflake")):
        assert mapped_label(left_out, ds) is None
    assert mapped_label("concurrency", "flakebench", "without_concurrency") is None       # the sensitivity
    assert mapped_label("async wait", "flakebench", "without_concurrency") == MAPPED.index("TD")
    with pytest.raises(ValueError):
        mapping("idoft")


def test_mapped_logits_restrict_merge_and_renormalize_the_source_probabilities():
    rng = np.random.default_rng(0)
    z = rng.normal(size=(5, len(CATEGORIES)))
    p = softmax(z, axis=1)
    keep = {c: [CATEGORIES.index(s) for s, m in mapping("flakebench").items() if m == c] for c in MAPPED}
    want = np.stack([p[:, keep[c]].sum(axis=1) for c in MAPPED], axis=1)
    want /= want.sum(axis=1, keepdims=True)
    assert np.allclose(softmax(mapped_logits(z, CATEGORIES, "flakebench"), axis=1), want)
    # the sensitivity drops concurrency's probability before renormalizing
    no_conc = softmax(mapped_logits(z, CATEGORIES, "flakebench", "without_concurrency"), axis=1)
    td = p[:, CATEGORIES.index("async wait")]
    assert np.allclose(no_conc[:, 2], td / (td + p[:, keep["ID"]].sum(1) + p[:, keep["OD"]].sum(1)))
    # ReproFlake's NIO is dropped, the rest kept as they are
    z4 = rng.normal(size=(4, 4))
    p4 = softmax(z4[:, [0, 1, 3]], axis=1)
    assert np.allclose(softmax(mapped_logits(z4, REPROFLAKE_CATEGORIES, "reproflake"), axis=1), p4)


def test_a_transfer_record_keeps_the_target_state_and_asks_the_source_question():
    tk = _load("category_transfer_kev_inputs")
    rf = {"state": "@Test void t() {}", "_meta": {"id": "reproflake-0001"},
          "questions": {"flaky": {"type": "choice", "instructions": "?", "criteria": {}, "label": "TD"}}}
    r = tk.transfer_record(rf, "reproflake", "sixway")
    q = r["questions"]["flaky"]
    assert r["state"] == rf["state"] and r["_meta"] == {"id": "reproflake-0001", "category": "TD"}
    assert list(q["criteria"]) == CATEGORIES and q["label"] == "async wait"          # a TD label of the source
    nio = {**rf, "questions": {"flaky": {**rf["questions"]["flaky"], "label": "NIO"}}}
    assert tk.transfer_record(nio, "reproflake", "sixway") is None
    fb = {**rf, "questions": {"flaky": {**rf["questions"]["flaky"], "label": "concurrency"}}}
    q = tk.transfer_record(fb, "flakebench", "fourway")["questions"]["flaky"]
    assert list(q["criteria"]) == REPROFLAKE_CATEGORIES and q["label"] == "TD"
    for left_out in ("time", "non-flaky"):
        assert source_question_label(left_out, "flakebench") is None


def test_transfer_files_hold_each_fold_s_mapped_test_tests(tmp_path):
    tk = _load("category_transfer_kev_inputs")
    q = lambda lab: {"flaky": {"type": "choice", "instructions": "?", "criteria": {}, "label": lab}}
    for name, labels in (("reproflake_fourway", ["ID", "NIO", "OD"]),
                         ("flakebench_sixway", ["non-flaky", "time", "concurrency"])):
        (tmp_path / name).mkdir()
        for k in (1, 2, 3, 4):
            (tmp_path / name / f"fold{k}_test.jsonl").write_text(
                "".join(json.dumps({"state": f"s{k}{i}", "questions": q(lab), "_meta": {"id": f"{name}-{k}{i}"}}) + "\n"
                        for i, lab in enumerate(labels)), encoding="utf-8")
    tk.main(tmp_path)
    rf = tk.read(tmp_path / "flakebench_sixway_on_reproflake" / "fold3_test.jsonl")
    assert [r["_meta"]["id"] for r in rf] == ["reproflake_fourway-30", "reproflake_fourway-32"]   # NIO left out
    fb = tk.read(tmp_path / "reproflake_fourway_on_flakebench" / "fold2_test.jsonl")
    assert [(r["state"], r["_meta"]["category"]) for r in fb] == [("s22", "concurrency")]


def test_configs_accept_extra_test_across_the_two_category_datasets_only(tmp_path):
    from src.pipeline import load_config
    ok = [("flakebench", "sixway", "reproflake"), ("reproflake", "fourway", "flakebench"),
          ("idoft", "binary", "flakebench")]
    bad = [("flakebench", "sixway", "flakebench"), ("flakebench", "sixway", "idoft"), ("reproflake", "fourway", "idoft")]
    for i, (ds, task, extra) in enumerate(ok + bad):
        p = tmp_path / f"c{i}.yaml"
        p.write_text(f"name: c{i}\nmodel: codebert\ntask: {task}\ndataset: {ds}\nextra_test: {extra}\n", encoding="utf-8")
        if (ds, task, extra) in ok:
            assert load_config(p)["extra_test"] == extra
        else:
            with pytest.raises(ValueError, match="extra_test"):
                load_config(p)


@pytest.mark.skipif(not (ROOT / "data/processed/kev/flakebench_sixway_on_reproflake").exists(),
                    reason="category transfer's Kev records absent")
def test_pipeline_transfer_rows_are_the_kev_transfer_tests_with_a_source_label():
    """CodeBERT and Laya score the same target tests as Kev, each carrying a label of the source task."""
    from src.pipeline import LABELS, transfer_rows
    tk = _load("category_transfer_kev_inputs")
    for target, src_set, task in (("reproflake", "flakebench_sixway", "sixway"),
                                  ("flakebench", "reproflake_fourway", "fourway")):
        for k in (1, 4):
            rows = transfer_rows(target, k)
            kev = tk.read(ROOT / "data/processed/kev" / f"{src_set}_on_{target}" / f"fold{k}_test.jsonl")
            assert [r["test_id"] for r in rows] == [r["_meta"]["id"] for r in kev]
            assert [r["target_category"] for r in rows] == [r["_meta"]["category"] for r in kev]
            assert all(r["category"] in LABELS[task] for r in rows)


KR = _load("kev_run_4bit")


@pytest.mark.parametrize("args", [
    ["--dataset", "flakebench", "--task", "sixway", "--score_on", "reproflake"],              # not --score_only
    ["--dataset", "flakebench", "--task", "binary", "--score_on", "reproflake", "--score_only"],
    ["--dataset", "reproflake", "--task", "fourway", "--score_on", "reproflake", "--score_only"],
    ["--dataset", "reproflake", "--task", "fourway", "--score_on", "flakebench", "--score_only", "--context"],
])
def test_score_on_is_scoring_only_and_only_across_the_two_category_datasets(args, tmp_path, monkeypatch):
    monkeypatch.setattr(KR, "RUNS", tmp_path / "runs")
    monkeypatch.setattr(KR.subprocess, "call", lambda argv: pytest.fail("nothing may train or score"))
    monkeypatch.setattr("sys.argv", ["kev_run_4bit.py", *args, "--fold", "1", "--seed", "42"])
    with pytest.raises(SystemExit):
        KR.main()
    assert not (tmp_path / "runs").exists()


def test_score_on_refuses_the_zero_length_files_a_crash_leaves(tmp_path, monkeypatch):
    monkeypatch.setattr(KR, "WEIGHTS", tmp_path / "kev_runs")
    monkeypatch.setattr(KR, "GPU_LOCK", tmp_path / "kev_runs" / ".gpu.lock")
    monkeypatch.setattr(KR, "RUNS", tmp_path / "runs")
    (tmp_path / "kev_runs" / "kev4b_sixway" / "fold1_seed42").mkdir(parents=True)
    (tmp_path / "kev_runs" / "kev4b_sixway" / "fold1_seed42" / "head.pt").write_bytes(b"")
    monkeypatch.setattr("sys.argv", ["kev_run_4bit.py", "--dataset", "flakebench", "--task", "sixway", "--fold", "1",
                                     "--seed", "42", "--score_only", "--score_on", "reproflake"])
    with pytest.raises(SystemExit):
        KR.main()
    assert not (tmp_path / "runs").exists()
