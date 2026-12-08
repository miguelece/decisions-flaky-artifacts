"""The System One harness on recorded responses (no live calls)."""
import json
from pathlib import Path

import pytest

from src.api import systemone as so
from src.data.inputs import model_input
from src.pipeline import CATEGORIES

REC = json.loads((Path(__file__).parent / "fixtures" / "systemone_recorded.json").read_text(encoding="utf-8"))["responses"]
CODE = "@Test public void testX() throws Exception { Thread.sleep(100); assertTrue(done); }"


def _records(n):
    return [{"test_id": f"t{i}", "raw_code": CODE.replace("testX", f"test{i}"), "class_name": "C",
             "label_binary": i % 2, "category": "async wait" if i % 2 else "non-flaky"} for i in range(n)]


@pytest.fixture(autouse=True)
def creds(monkeypatch):
    for k in ("CLOUDFLARE_ACCOUNT_ID", "CLOUDFLARE_API_TOKEN", "OPENROUTER_API_KEY"):
        monkeypatch.setenv(k, "test")


class FakeAPI:
    """Replays recorded responses; `script` is a list of (status, payload) served before the recorded one."""

    def __init__(self, script=()):
        self.calls, self.script = [], list(script)

    def __call__(self, url, headers, body, timeout):
        self.calls.append(body)
        if self.script:
            status, payload = self.script.pop(0)
            if isinstance(payload, Exception):
                raise payload
            return status, payload, {}
        model = "jev" if "model" in body else ("clef-flash" if "clef-flash" in url else "clef")
        (qid,) = body["questions"]
        return 200, REC[f"{model}/{qid}"], {}


class Clock:
    def __init__(self):
        self.t, self.slept = 0.0, []

    def __call__(self):
        return self.t

    def sleep(self, s):
        self.slept.append(s)
        self.t += s


def _harness(tmp_path, api, **kw):
    clock = Clock()
    return so.Harness(tmp_path, post=api, sleep=clock.sleep, clock=clock, env=None, log=lambda *_: None, **kw), clock


@pytest.mark.parametrize("model", ["clef", "clef-flash", "jev"])
def test_parse_recorded_responses(model):
    n = so.parse(model, "flaky", REC[f"{model}/flaky"])
    assert 0 <= n["p_flaky"] <= 1 and n["probs"]["true"] == n["p_flaky"] and n["input_tokens"] > 0
    c = so.parse(model, "category", REC[f"{model}/category"])
    assert list(c["probs"]) == CATEGORIES
    assert c["p_flaky"] == pytest.approx(1 - c["probs"]["non-flaky"])
    assert c["model_version"]


def test_jev_rounded_probabilities_kept_as_returned():
    c = so.parse("jev", "category", REC["jev/category"])
    assert c["probs"]["non-flaky"] == 0 and c["p_flaky"] == 1.0          # 0.00 kept, not clipped
    assert c["cost_reported"] == pytest.approx(c["input_tokens"] * 0.042 / 1e6)


def test_parse_rejects_malformed():
    bad = json.loads(json.dumps(REC["clef/category"]))
    del bad["result"]["answers"]["category"]["probabilities"]["time"]
    with pytest.raises(so.ResponseError):
        so.parse("clef", "category", bad)
    with pytest.raises(so.ResponseError):
        so.parse("clef", "flaky", {"success": False, "errors": ["x"], "result": None})


def _fourway_response(probs):
    raw = json.loads(json.dumps(REC["clef/category"]))
    raw["result"]["answers"] = {"fourway": {"probabilities": probs}}
    return raw


def test_fourway_question_parses_over_reproflake_categories():
    """ReproFlake: the four-way Choice question (the text Laya and Kev get) and its parse."""
    from src.pipeline import REPROFLAKE_CATEGORIES, choice_question
    q = so.QUESTIONS["fourway"]
    assert (q["instructions"], q["criteria"]) == (choice_question("fourway")["ins"], choice_question("fourway")["crit"])
    probs = {"TD": 0.1, "ID": 0.6, "NIO": 0.1, "OD": 0.2}
    got = so.parse("clef", "fourway", _fourway_response(probs))
    assert list(got["probs"]) == REPROFLAKE_CATEGORIES and got["probs"]["ID"] == 0.6
    assert got["p_flaky"] is None
    with pytest.raises(so.ResponseError):
        so.parse("clef", "fourway", _fourway_response({"ID": 0.7, "OD": 0.3}))
    six = so.parse("clef", "category", REC["clef/category"])     # six-way parse unchanged
    assert list(six["probs"]) == CATEGORIES and six["p_flaky"] == pytest.approx(1 - six["probs"]["non-flaky"])


def test_one_question_per_request_and_model_input_state():
    r = _records(1)[0]
    body = so.request_body("jev", model_input(r), "category")
    assert list(body["questions"]) == ["category"] and body["model"] == so.MODELS["jev"]
    assert "test0" not in body["state"]                                   # names are stripped
    with pytest.raises(TypeError):
        so.request_body("clef", r["raw_code"], "flaky")                   # plain strings refused


def test_context_adds_one_sentence_to_the_same_question():
    """The context experiment: same id and criteria, the instructions plus CONTEXT_SENTENCE; nothing else."""
    for qid in ("flaky", "fourway"):
        q, qc = so.QUESTIONS[qid], so.question(qid, context=True)
        assert qc["instructions"] == q["instructions"] + " " + so.CONTEXT_SENTENCE
        assert {k: v for k, v in qc.items() if k != "instructions"} == {k: v for k, v in q.items() if k != "instructions"}
        assert so.question(qid) is q and "instructions" in q and so.CONTEXT_SENTENCE not in q["instructions"]
    assert so.CONTEXT_SENTENCE.count(".") == 1 and '"// ---"' in so.CONTEXT_SENTENCE
    r = _records(1)[0]
    body = so.request_body("jev", model_input(r), "flaky", context=True)
    assert list(body["questions"]) == ["flaky"] and body["questions"]["flaky"]["instructions"].endswith(so.CONTEXT_SENTENCE)
    assert so.request_body("jev", model_input(r), "flaky")["questions"]["flaky"] == so.QUESTIONS["flaky"]


def test_run_with_context_sends_the_context_input(tmp_path):
    api = FakeAPI()
    h, _ = _harness(tmp_path, api)
    recs = _records(2)
    ctx = {"t0": ["void helper() { done = true; }"], "t1": []}
    assert h.run("jev", recs, questions=("flaky",), context=ctx)["answered"] == 2
    assert [b["state"] for b in api.calls] == [str(model_input(r, context=ctx[r["test_id"]])) for r in recs]
    assert "// ---" in api.calls[0]["state"] and "// ---" not in api.calls[1]["state"]
    assert all(b["questions"]["flaky"]["instructions"].endswith(so.CONTEXT_SENTENCE) for b in api.calls)
    lines = [json.loads(l) for l in (tmp_path / "jev.jsonl").read_text(encoding="utf-8").splitlines()]
    assert [l["context_pieces"] for l in lines] == [1, 0] and all(l["context_sentence"] for l in lines)
    with pytest.raises(KeyError):                                  # every record needs an entry, empty or not
        h.run("jev", _records(3), questions=("flaky",), context=ctx)
    h2, _ = _harness(tmp_path / "plain", FakeAPI())
    h2.run("jev", recs, questions=("flaky",))
    assert "context_pieces" not in json.loads((tmp_path / "plain" / "jev.jsonl").read_text(encoding="utf-8").splitlines()[0])


def test_no_sentence_arm_sends_the_context_with_the_test_only_question(tmp_path):
    """Project decision, 2026-10-27: the context state with the question exactly as in the test-only runs."""
    api = FakeAPI()
    h, _ = _harness(tmp_path, api)
    recs, ctx = _records(2), {"t0": ["void helper() { done = true; }"], "t1": []}
    assert h.run("jev", recs, questions=("flaky",), context=ctx, sentence=False)["answered"] == 2
    assert [b["state"] for b in api.calls] == [str(model_input(r, context=ctx[r["test_id"]])) for r in recs]
    assert all(b["questions"] == {"flaky": so.QUESTIONS["flaky"]} for b in api.calls)
    lines = [json.loads(l) for l in (tmp_path / "jev.jsonl").read_text(encoding="utf-8").splitlines()]
    assert [(l["context_pieces"], l["context_sentence"]) for l in lines] == [(1, False), (0, False)]


def test_run_writes_one_line_per_test_question_and_resumes(tmp_path):
    api = FakeAPI()
    h, _ = _harness(tmp_path, api)
    assert h.run("clef", _records(3)) == {"answered": 6, "skipped": 0, "failed": 0}
    assert all(len(b["questions"]) == 1 for b in api.calls)
    lines = [json.loads(l) for l in (tmp_path / "clef.jsonl").read_text(encoding="utf-8").splitlines()]
    assert {(l["test_id"], l["question"]) for l in lines} == {(f"t{i}", q) for i in range(3) for q in ("flaky", "category")}
    assert all(l["raw"] and l["model_version"] == "clef" and l["latency_s"] >= 0 for l in lines)
    # resume: only the new record is asked
    assert h.run("clef", _records(4)) == {"answered": 2, "skipped": 6, "failed": 0}
    assert len(api.calls) == 8


def test_retry_with_backoff_then_success_logs_failures(tmp_path):
    api = FakeAPI(script=[(429, {"errors": ["rate"]}), (503, {}), (None, ConnectionError("reset"))])
    h, clock = _harness(tmp_path, api)
    assert h.run("jev", _records(1), questions=("flaky",))["answered"] == 1
    fails = [json.loads(l) for l in (tmp_path / "failures.jsonl").read_text(encoding="utf-8").splitlines()]
    assert [f["status"] for f in fails] == [429, 503, None] and all(f["will_retry"] for f in fails)
    assert [s for s in clock.slept if s >= 1] == [2.0, 4.0, 8.0]
    line = json.loads((tmp_path / "jev.jsonl").read_text(encoding="utf-8"))
    assert line["attempts"] == 4


def test_non_retryable_and_exhausted_failures_are_skipped_not_written(tmp_path):
    api = FakeAPI(script=[(400, {"errors": ["bad request"]})] + [(500, {})] * 3)
    h, _ = _harness(tmp_path, api, max_retries=3)
    assert h.run("clef", _records(2), questions=("flaky",)) == {"answered": 0, "skipped": 0, "failed": 2}
    assert not (tmp_path / "clef.jsonl").read_text(encoding="utf-8")
    fails = [json.loads(l) for l in (tmp_path / "failures.jsonl").read_text(encoding="utf-8").splitlines()]
    assert len(fails) == 4 and fails[0]["status"] == 400 and not fails[0]["will_retry"] and not fails[-1]["will_retry"]


def test_parse_error_is_logged_as_failure(tmp_path):
    api = FakeAPI(script=[(200, {"result": {"answers": {}}, "success": True})])
    h, _ = _harness(tmp_path, api)
    assert h.run("clef", _records(1), questions=("flaky",))["failed"] == 1
    assert "parse_error" in (tmp_path / "failures.jsonl").read_text(encoding="utf-8")


def test_spend_cap_stops_before_the_next_request(tmp_path):
    api = FakeAPI()
    cost_one = so.cost_usd("clef", REC["clef/flaky"]["result"]["usage"]["input_tokens"])
    h, _ = _harness(tmp_path, api, spend_cap=cost_one * 2.5)
    with pytest.raises(so.BudgetStop):
        h.run("clef", _records(5), questions=("flaky",))
    assert len(api.calls) == 3                                            # the 3rd call crosses the cap
    assert h.spend()["clef"] == pytest.approx(3 * cost_one)
    with pytest.raises(so.BudgetStop):                                    # cumulative over models and runs
        h.run("jev", _records(1), questions=("flaky",))


def test_throttle_spaces_calls_at_200_per_minute():
    clock = Clock()
    t = so.Throttle(200, clock, clock.sleep)
    for _ in range(3):
        t.wait()
    assert clock.slept == [pytest.approx(0.3), pytest.approx(0.3)]
