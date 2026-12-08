"""The Jev runner with context (no live calls)."""
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load():
    spec = importlib.util.spec_from_file_location("context_jev", ROOT / "scripts" / "context_jev.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


J = _load()


def _line(test_id, qid, probs, version="typesafe/jev-1.13-20260917", tokens=1000):
    return json.dumps({"test_id": test_id, "question": qid, "probs": probs, "model_version": version,
                       "input_tokens": tokens, "cost_usd": tokens * 0.042 / 1e6})


def test_idoft_control_set_is_balanced_seeded_and_fixed():
    recs = [{"test_id": f"idoft-{i:05d}", "label_binary": int(i % 5 == 0)} for i in range(200)]
    s = J.control_records("idoft", recs)
    assert len(s) == 20 and sum(r["label_binary"] for r in s) == 10
    assert [r["test_id"] for r in s] == sorted(r["test_id"] for r in s)
    assert [r["test_id"] for r in s] == [r["test_id"] for r in J.control_records("idoft", recs)]


def test_compare_reads_the_largest_change_and_argmax_per_test(tmp_path):
    (tmp_path / "idoft_control").mkdir()
    (tmp_path / "idoft_control" / "jev.jsonl").write_text(
        _line("a", "flaky", {"true": 0.7, "false": 0.3}) + "\n" + _line("b", "flaky", {"true": 0.2, "false": 0.8}) + "\n",
        encoding="utf-8")
    then = tmp_path / "test_only.jsonl"
    then.write_text("\n".join([_line("a", "flaky", {"true": 0.6, "false": 0.4}),
                               _line("b", "flaky", {"true": 0.6, "false": 0.4}),
                               _line("b", "category", {"non-flaky": 1.0}),          # another question: ignored
                               _line("c", "flaky", {"true": 0.5, "false": 0.5})]) + "\n", encoding="utf-8")
    res = J.compare("idoft", out=tmp_path, test_only={"idoft": then})
    assert res["tests"] == 2 and res["max_abs_diff"] == pytest.approx(0.4)
    assert res["mean_abs_diff"] == pytest.approx(0.25) and res["argmax_agree"] == 1
    assert json.loads((tmp_path / "idoft_control" / "control.json").read_text(encoding="utf-8")) == res


def test_cap_counts_spend_in_every_other_context_directory(tmp_path, monkeypatch):
    monkeypatch.setattr(J, "OUT", tmp_path)
    for d, usd in (("reproflake_control", 1.0), ("idoft", 2.5)):
        (tmp_path / d).mkdir()
        (tmp_path / d / "jev.jsonl").write_text(_line("x", "flaky", {}, tokens=usd / 0.042 * 1e6) + "\n",
                                                encoding="utf-8")
    assert {k: round(v, 6) for k, v in J.spend().items()} == {"idoft": 2.5, "reproflake_control": 1.0}
    assert J.harness("reproflake").spend_cap == pytest.approx(10.0 - 3.5)
    assert J.harness("idoft").spend_cap == pytest.approx(10.0 - 1.0)


def test_check_states_refuses_an_input_that_is_not_a_context_input(tmp_path, monkeypatch):
    from src.data.inputs import model_input
    recs = [{"test_id": "t0", "raw_code": "@Test public void testA() { assertTrue(x()); }", "class_name": "C"}]
    ctx = {"t0": ["boolean x() { return true; }"]}
    path = tmp_path / "context_inputs.jsonl"
    monkeypatch.setitem(J.context.INPUTS, "idoft", path)
    path.write_text(json.dumps({"test_id": "t0", "context_text": str(model_input(recs[0], context=ctx["t0"]))}) + "\n",
                    encoding="utf-8")
    J.check_states("idoft", recs, ctx)
    with pytest.raises(SystemExit):
        J.check_states("idoft", recs, {"t0": []})


@pytest.mark.parametrize("step, name, sentence", [("main", "idoft", True), ("nosentence", "idoft_nosentence", False)])
def test_main_and_nosentence_send_the_context_to_their_own_directory(monkeypatch, step, name, sentence):
    seen = {}

    class FakeHarness:
        def run(self, model, recs, **kw):
            seen.update(kw, model=model, n=len(recs))

    checked = []
    monkeypatch.setattr(J, "records", lambda d: [{"test_id": "t0"}])
    monkeypatch.setattr(J, "pieces", lambda d: {"t0": ["p"]})
    monkeypatch.setattr(J, "check_states", lambda d, recs, ctx: checked.append(d))
    monkeypatch.setattr(J, "harness", lambda n: seen.update(dir=n) or FakeHarness())
    monkeypatch.setattr(J, "status", lambda: None)
    monkeypatch.setattr("sys.argv", ["context_jev.py", step, "idoft"])
    J.main()
    assert (seen["dir"], seen["sentence"], seen["context"], seen["questions"]) == (name, sentence, {"t0": ["p"]}, ("flaky",))
    assert checked == ["idoft"] and seen["model"] == "jev"


@pytest.mark.parametrize("dataset", ["reproflake", "idoft"])
def test_states_are_the_context_inputs_for_every_test(dataset):
    """The runner's states equal `context.py inputs`' context text for every test of the frozen folds."""
    if not (Path(J.context.INPUTS[dataset]).exists() and Path(J.context.CONTEXT[dataset]).exists()):
        pytest.skip("context inputs absent")
    recs = J.records(dataset)
    J.check_states(dataset, recs, J.pieces(dataset))
    assert len(recs) == {"reproflake": 941, "idoft": 3693}[dataset]
