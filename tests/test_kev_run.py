"""Kev record building and prediction rows (no GPU, no kev venv)."""
import importlib.util
import json
from pathlib import Path

import pytest

from src.data.datasets import FLAKEBENCH_CSV

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


KR = _load("kev_run_4bit")


def test_run_names_follow_the_laya_scheme():
    assert KR.run_name("flakebench", "binary") == "kev4b"
    assert KR.run_name("flakebench", "sixway") == "kev4b_sixway"
    assert KR.run_name("idoft", "binary") == "kev4b_idoft"
    assert KR.run_name("idoft", "binary", "flakebench") == "kev4b_idoft_xfb"
    assert KR.run_name("reproflake", "fourway", context=True) == "kev4b_reproflake_context"     # context experiment
    assert KR.run_name("idoft", "binary", context=True) == "kev4b_idoft_context"


def test_train_argv_pins_the_clean_revision_and_long_states():
    argv = KR.train_argv("d.jsonl", "out", 43)
    opt = dict(zip(argv[1::2], argv[2::2]))
    assert opt["--init_from"].endswith("@c1b3758b14b30d9e0e7f2e90aa12a1823ff2df46")      # v7-base, never main
    assert (opt["--max_state"], opt["--epochs"], opt["--lr"], opt["--seed"]) == ("7552", "2", "5e-5", "43")
    assert opt["--length_sort"] == "1" and int(opt["--pass_tokens_max"]) > 7552


def test_prediction_rows_use_our_label_order():
    noul = {"state": "s", "questions": {"flaky": {"type": "noul", "instructions": "?", "label": True}},
            "_meta": {"id": "fb-00001"}}
    row = KR.prediction_row(noul, {"true": 2.0, "false": -1.0}, 1, 42)
    assert row["label"] == 1 and row["logits"] == [-1.0, 2.0] and row["probs"][1] > 0.9
    assert abs(sum(row["probs"]) - 1) < 1e-12
    crit = {"non-flaky": "a", "async wait": "b", "time": "c"}
    choice = {"state": "s", "questions": {"flaky": {"type": "choice", "instructions": "?", "criteria": crit,
                                                    "label": "time"}}, "_meta": {"id": "fb-00002"}}
    row = KR.prediction_row(choice, {"time": 0.5, "non-flaky": 3.0, "async wait": 0.0}, 2, 43)
    assert row["label"] == 2 and row["logits"] == [3.0, 0.0, 0.5] and (row["fold"], row["seed"]) == (2, 43)


def test_scoring_request_tags_every_question_and_leaves_the_record_alone():
    rec = {"state": "s", "questions": {"flaky": {"type": "noul", "instructions": "?", "label": False}},
           "_meta": {"id": "fb-00003"}}
    req = KR.scoring_request(rec, "flakebench_binary")
    assert req["questions"]["flaky"] == {"src": "flakebench_binary", "type": "noul", "instructions": "?", "label": False}
    assert req["state"] == "s" and req["_meta"] == {"id": "fb-00003"}
    assert "src" not in rec["questions"]["flaky"]                     # the input record is not mutated


@pytest.mark.skipif(not Path(FLAKEBENCH_CSV).exists(), reason="data/raw absent")
def test_kev_records_carry_model_input_and_laya_questions(tmp_path):
    from src.data.inputs import model_input
    from src.pipeline import CATEGORIES, fold_splits
    data = _load("kev_data")
    data.main(out=tmp_path, sets=(("flakebench", "sixway"),))
    recs = KR.read(tmp_path / "flakebench_sixway" / "fold1_test.jsonl")
    rows = fold_splits(1)["test"]
    assert [r["_meta"]["id"] for r in recs] == [r["test_id"] for r in rows]
    assert recs[0]["state"] == str(model_input(rows[0]))
    q = recs[0]["questions"]["flaky"]
    assert q["type"] == "choice" and list(q["criteria"]) == CATEGORIES
    assert [KR.label_index(r["questions"]["flaky"]) for r in recs] == [CATEGORIES.index(r["category"]) for r in rows]
    assert data.question(rows[0], "binary")["instructions"] == "Is this test flaky?"


@pytest.mark.skipif(not Path("data/processed/reproflake/tests.jsonl").exists(), reason="ReproFlake tests absent")
def test_kev_reproflake_records_ask_layas_four_way_question(tmp_path):
    """Kev's four-way records carry the same question Laya trains on (src/pipeline.py::choice_question)."""
    from src.pipeline import REPROFLAKE_CATEGORIES, choice_question, fold_splits
    assert KR.run_name("reproflake", "fourway") == "kev4b_reproflake"
    data = _load("kev_data")
    data.main(out=tmp_path, sets=(("reproflake", "fourway"),))
    recs = KR.read(tmp_path / "reproflake_fourway" / "fold2_val.jsonl")
    rows = fold_splits(2, "reproflake")["val"]
    q, laya = recs[0]["questions"]["flaky"], choice_question("fourway")
    assert (q["instructions"], q["criteria"]) == (laya["ins"], laya["crit"])
    assert [KR.label_index(r["questions"]["flaky"]) for r in recs] == [REPROFLAKE_CATEGORIES.index(r["category"])
                                                                       for r in rows]


def test_gpu_guard_refuses_a_busy_card_and_caps_below_what_is_free():
    """GPU guard 1-2 (2026-10-27): a ceiling below the free memory, and no start on a card something else holds."""
    gib = KR.GIB
    assert KR.vram_ceiling(11.2 * gib, 11.94 * gib) == pytest.approx(11.2 * gib - KR.VRAM_MARGIN)
    assert KR.vram_ceiling(11.2 * gib, 11.94 * gib) < 11.94 * gib
    with pytest.raises(SystemExit, match="Something else holds the card"):
        KR.vram_ceiling(6.0 * gib, 11.94 * gib)


def test_gpu_lock_admits_one_process_at_a_time(tmp_path):
    lock = tmp_path / "gpu.lock"
    with KR.gpu_lock(lock):
        with pytest.raises(SystemExit, match="another Kev process"):
            with KR.gpu_lock(lock):                                    # a second holder is refused, not queued
                pass
    with KR.gpu_lock(lock):                                            # released on exit
        pass


def test_a_run_without_a_mode_trains_and_scores_in_two_processes(monkeypatch):
    """GPU guard 3: scoring never runs in the process that trained."""
    calls = []
    monkeypatch.setattr(KR.subprocess, "call", lambda argv: calls.append(argv[2:]) or 0)
    monkeypatch.setattr(KR, "gpu_lock", lambda *a: pytest.fail("the parent must not take the GPU"))
    args = ["--dataset", "idoft", "--task", "binary", "--fold", "3", "--seed", "42", "--context"]
    monkeypatch.setattr("sys.argv", ["kev_run_4bit.py", *args])
    KR.main()
    assert calls == [args + ["--train_only"], args + ["--score_only"]]
    calls.clear()
    monkeypatch.setattr(KR.subprocess, "call", lambda argv: calls.append(argv[2:]) or 1)     # training fails
    with pytest.raises(SystemExit):
        KR.main()
    assert calls == [args + ["--train_only"]]                         # so nothing is scored


def test_score_only_refuses_the_zero_length_files_a_crash_leaves(tmp_path, monkeypatch):
    monkeypatch.setattr(KR, "WEIGHTS", tmp_path / "kev_runs")
    monkeypatch.setattr(KR, "GPU_LOCK", tmp_path / "kev_runs" / ".gpu.lock")
    monkeypatch.setattr(KR, "RUNS", tmp_path / "runs")
    run = tmp_path / "kev_runs" / "kev4b_reproflake_context" / "fold2_seed42"
    run.mkdir(parents=True)
    (run / "head.pt").write_bytes(b"")
    monkeypatch.setattr("sys.argv", ["kev_run_4bit.py", "--dataset", "reproflake", "--task", "fourway", "--fold", "2",
                                     "--seed", "42", "--context", "--score_only"])
    with pytest.raises(SystemExit):
        KR.main()
    assert not (tmp_path / "runs").exists()                            # refused before touching anything


class _OOM(Exception):
    pass


def test_guarded_predict_reads_long_rows_efficiently_and_redoes_an_exact_read_that_runs_out():
    """GPU guard 4: the exact kernel up to EXACT_ROW_TOKENS, Kev's long-row kernels past it or after an OOM."""
    limits, cleared = [], []
    setter, is_oom, clear = limits.append, lambda e: isinstance(e, _OOM), lambda: cleared.append(1)
    assert KR.guarded_predict(lambda r: {"logits": 1}, "r", setter, is_oom, clear) == ({"logits": 1}, "exact")
    assert KR.guarded_predict(lambda r: {"logits": 1, "kernels": "efficient"}, "r", setter, is_oom, clear)[1] == "efficient"
    assert limits == [KR.EXACT_ROW_TOKENS, KR.EXACT_ROW_TOKENS] and not cleared
    tries = iter([_OOM(), {"logits": 2, "kernels": "efficient"}])

    def flaky(r):
        x = next(tries)
        if isinstance(x, Exception):
            raise x
        return x
    limits.clear()
    assert KR.guarded_predict(flaky, "r", setter, is_oom, clear) == ({"logits": 2, "kernels": "efficient"},
                                                                    "efficient after OOM")
    assert limits == [KR.EXACT_ROW_TOKENS, 0, KR.EXACT_ROW_TOKENS] and cleared == [1]     # the limit is restored

    def always(r):
        raise _OOM()
    with pytest.raises(SystemExit, match="even with the long-row kernels"):
        KR.guarded_predict(always, "r", setter, is_oom, clear)
    with pytest.raises(ValueError):                                    # any other error is not swallowed
        KR.guarded_predict(lambda r: (_ for _ in ()).throw(ValueError("x")), "r", setter, is_oom, clear)
    assert limits[-1] == KR.EXACT_ROW_TOKENS


def test_balanced_runs_are_named_and_read_their_own_training_file(tmp_path):
    assert KR.run_name("flakebench", "binary", train_subsample="balanced") == "kev4b_balanced"
    src = tmp_path / "flakebench_binary"
    assert KR.train_file(src, 3, 43) == src / "fold3_train.jsonl"
    assert KR.train_file(src, 3, 43, "balanced") == tmp_path / "flakebench_binary_balanced" / "fold3_seed43_train.jsonl"


@pytest.mark.skipif(not Path(FLAKEBENCH_CSV).exists(), reason="data/raw absent")
def test_kev_balanced_files_copy_the_balanced_subsample(tmp_path):
    from src.data.resample import balanced_subsample
    from src.pipeline import fold_splits
    data = _load("kev_data")
    data.main(out=tmp_path, sets=(("flakebench", "binary"),))
    full = KR.read(tmp_path / "flakebench_binary" / "fold2_train.jsonl")
    full[0]["state"] = "truncated elsewhere"                               # an edit the copy must keep
    (tmp_path / "flakebench_binary" / "fold2_train.jsonl").write_text(
        "".join(json.dumps(r) + "\n" for r in full), encoding="utf-8")
    data.balanced(out=tmp_path, seeds=(44,))
    recs = KR.read(tmp_path / "flakebench_binary_balanced" / "fold2_seed44_train.jsonl")
    want = [r["test_id"] for r in balanced_subsample(fold_splits(2)["train"], 2, 44)]
    assert [r["_meta"]["id"] for r in recs] == want
    assert sum(r["questions"]["flaky"]["label"] for r in recs) * 2 == len(recs)
    by_id = {r["_meta"]["id"]: r for r in full}
    assert all(r == by_id[r["_meta"]["id"]] for r in recs)
    km = _load("kev_metrics")
    assert km.kev_config("kev4b_balanced", 44)["train_subsample"] == "balanced"
    assert km.kev_config("kev4b", 44)["train_subsample"] is None
