"""One harness for the hosted System One decision models (Clef, Clef-flash, Jev).

Every model gets the same `{state, questions}` body (Jev also gets `model`). The state is
`model_input(record)` (no test names). **One question per request**: the pilot found that asking Clef two
questions together changes its answers, so the binary Noul ("flaky") and the six-way Choice ("category")
always go in separate requests.

`Harness.run(model, records, questions)` writes one JSONL line per (test, question, model) to
`<out_dir>/<model>.jsonl`: raw response, parsed probabilities, P(flaky), token counts, latency, served model
identifier and cost. It is resumable (ids already answered are skipped), throttled (200 requests per minute
per model), retries with exponential backoff on rate limits, server and connection errors, and appends every
failure to `<out_dir>/failures.jsonl`. Spend is computed from input tokens and published prices, summed over
every model file in `out_dir`; the harness stops before the next request once it reaches the cap ($25 by
default: stop and ask before spending more; project cap $100).

Jev returns probabilities rounded to 2 decimals, including 0.00 and 1.00; they are stored as returned
(clip only for log loss, downstream).

Context (callees and setup one level deep): `run(..., context={test_id: pieces})` sends `model_input(record, context=pieces)` instead, and each
question's text gains `CONTEXT_SENTENCE` (the same question plus one sentence saying that the context
follows the test). Without `context` the requests are unchanged.

Credentials (environment or `.env`): CLOUDFLARE_ACCOUNT_ID, CLOUDFLARE_API_TOKEN (Clef, Clef-flash),
OPENROUTER_API_KEY (Jev). Clef and Clef-flash beyond smoke tests need the Workers Paid plan (with project approval).
"""
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path

from src.data.inputs import CONTEXT_SEPARATOR, require_model_inputs
from src.pipeline import (CATEGORIES, CATEGORY_DEFINITIONS, CATEGORY_QUESTION, FOURWAY_QUESTION,
                          REPROFLAKE_CATEGORIES, REPROFLAKE_DEFINITIONS)

# USD per million input tokens; output tokens are free (usage measured in the pilot).
PRICE_PER_M_INPUT = {"clef": 0.24, "clef-flash": 0.09, "jev": 0.042}
MODELS = {"clef": "@cf/cloudflare/clef", "clef-flash": "@cf/cloudflare/clef-flash", "jev": "typesafe/jev-1.13"}
JEV_URL = "https://openrouter.ai/api/alpha/decisions"
CF_URL = "https://api.cloudflare.com/client/v4/accounts/{account}/ai/run/{model}"

REQUESTS_PER_MINUTE = 200
SPEND_CAP_USD = 25.0
RETRY_STATUS = {408, 429, 500, 502, 503, 504, 520, 522, 524}
MAX_RETRIES = 6
BACKOFF_CAP_S = 60.0

# Jev requires both Noul criteria (found in the pilot); every model gets the same questions.
QUESTIONS = {
    "flaky": {"type": "noul", "instructions": "Is this test flaky?",
              "criteria": {"true": "The test can pass and fail on the same code (non-deterministic outcome).",
                           "false": "The test outcome is deterministic for the same code."}},
    "category": {"type": "choice", "instructions": CATEGORY_QUESTION,
                 "criteria": {c: CATEGORY_DEFINITIONS[c] for c in CATEGORIES}},
    # Final-report X3: the six-way question with the category names only (definitions sent as empty strings).
    "category_names": {"type": "choice", "instructions": CATEGORY_QUESTION, "criteria": {c: "" for c in CATEGORIES}},
    # Preliminary E17 (T6): ReproFlake's four-way question, the text Laya and Kev train on (project decision, 2026-10-20).
    "fourway": {"type": "choice", "instructions": FOURWAY_QUESTION,
                "criteria": {c: REPROFLAKE_DEFINITIONS[c] for c in REPROFLAKE_CATEGORIES}},
}
# The context experiment: the one sentence a question gains when the state carries context (`model_input(..., context=)`).
CONTEXT_SENTENCE = ("The test method comes first, followed by code it depends on (its class's setup and field "
                    f"initializers, and the methods it calls), each after a line \"{CONTEXT_SEPARATOR}\".")


class BudgetStop(RuntimeError):
    """Cumulative spend reached the cap: stop and ask before spending more."""


class ResponseError(ValueError):
    """A response that cannot be parsed into probabilities."""


def load_dotenv(path=".env"):
    """Minimal .env reader (KEY=VALUE lines); existing environment variables win."""
    p = Path(path)
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def endpoint(model):
    """(url, headers) for a model, from the environment."""
    if model == "jev":
        return JEV_URL, {"Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}"}
    url = CF_URL.format(account=os.environ["CLOUDFLARE_ACCOUNT_ID"], model=MODELS[model])
    return url, {"Authorization": f"Bearer {os.environ['CLOUDFLARE_API_TOKEN']}"}


def question(qid, context=False):
    """QUESTIONS[qid]; with `context`, its instructions followed by CONTEXT_SENTENCE (the context experiment). Same id and criteria."""
    q = QUESTIONS[qid]
    return {**q, "instructions": f"{q['instructions']} {CONTEXT_SENTENCE}"} if context else q


def request_body(model, state, qid, context=False):
    """The request for one (state, question). Exactly one question per request."""
    require_model_inputs([state])
    body = {"state": str(state), "questions": {qid: question(qid, context)}}
    if model == "jev":
        body["model"] = MODELS["jev"]
    return body


def parse(model, qid, raw):
    """{probs, p_flaky, model_version, provider, input_tokens, output_tokens, cost_reported} from a raw response.

    Workers AI wraps the output as {"result": ..., "success": ...}; Jev returns it bare. Probabilities are kept
    as returned (no renormalization, no clipping)."""
    out = raw.get("result", raw) if model != "jev" else raw
    if model != "jev" and raw.get("success") is False:
        raise ResponseError(f"{model}: success=false: {raw.get('errors')}")
    ans = (out.get("answers") or {}).get(qid)
    if not isinstance(ans, dict):
        raise ResponseError(f"{model}: no answer for {qid!r}")
    q = QUESTIONS[qid]
    if q["type"] == "noul":
        p = ans.get("noul")
        if not isinstance(p, (int, float)) or not 0.0 <= p <= 1.0:
            raise ResponseError(f"{model}: bad noul {p!r}")
        probs, p_flaky = {"true": float(p), "false": 1.0 - float(p)}, float(p)
    else:
        given = ans.get("probabilities") or {}
        if set(given) != set(q["criteria"]):
            raise ResponseError(f"{model}: choice options {sorted(given)} != {sorted(q['criteria'])}")
        if any(not isinstance(v, (int, float)) or not 0.0 <= v <= 1.0 for v in given.values()):
            raise ResponseError(f"{model}: bad choice probabilities {given}")
        probs = {c: float(given[c]) for c in q["criteria"]}
        p_flaky = 1.0 - probs["non-flaky"] if "non-flaky" in probs else None    # ReproFlake: every test is flaky
    usage = out.get("usage") or {}
    return {"probs": probs, "p_flaky": p_flaky, "model_version": out.get("model"), "provider": out.get("provider"),
            "input_tokens": usage.get("input_tokens", usage.get("prompt_tokens")),
            "output_tokens": usage.get("output_tokens", usage.get("completion_tokens")),
            "cost_reported": usage.get("cost")}


def cost_usd(model, input_tokens):
    return (input_tokens or 0) * PRICE_PER_M_INPUT[model] / 1e6


def _requests_post(url, headers, body, timeout):
    import requests
    r = requests.post(url, headers=headers, json=body, timeout=timeout)
    try:
        payload = r.json()
    except ValueError:
        payload = {"text": r.text[:2000]}
    return r.status_code, payload, dict(r.headers)


class Throttle:
    """At most `per_minute` calls per minute: waits until 60/per_minute s after the previous call."""

    def __init__(self, per_minute=REQUESTS_PER_MINUTE, clock=time.monotonic, sleep=time.sleep):
        self.interval, self.clock, self.sleep, self.last = 60.0 / per_minute, clock, sleep, None

    def wait(self):
        if self.last is not None:
            gap = self.interval - (self.clock() - self.last)
            if gap > 0:
                self.sleep(gap)
        self.last = self.clock()


class Harness:
    def __init__(self, out_dir, post=_requests_post, sleep=time.sleep, clock=time.monotonic,
                 spend_cap=SPEND_CAP_USD, per_minute=REQUESTS_PER_MINUTE, timeout=60, max_retries=MAX_RETRIES,
                 env=".env", log=print):
        if env:
            load_dotenv(env)
        self.out = Path(out_dir)
        self.out.mkdir(parents=True, exist_ok=True)
        self.post, self.sleep, self.clock, self.log = post, sleep, clock, log
        self.spend_cap, self.timeout, self.max_retries, self.per_minute = spend_cap, timeout, max_retries, per_minute

    # ------------------------------------------------------------ files

    def path(self, model):
        return self.out / f"{model}.jsonl"

    def answered(self, model):
        """{(test_id, question)} already answered for `model`."""
        p = self.path(model)
        if not p.exists():
            return set()
        with open(p, encoding="utf-8") as f:
            return {(r["test_id"], r["question"]) for r in map(json.loads, filter(str.strip, f))}

    def spend(self):
        """{model: USD} from input tokens x published price, over every model file in out_dir."""
        out = {}
        for m in MODELS:
            p = self.path(m)
            if p.exists():
                with open(p, encoding="utf-8") as f:
                    out[m] = sum(cost_usd(m, r["input_tokens"]) for r in map(json.loads, filter(str.strip, f)))
        return out

    def _fail(self, rec):
        with open(self.out / "failures.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": datetime.now(timezone.utc).isoformat(), **rec}) + "\n")

    # ------------------------------------------------------------ calls

    def _call(self, model, body, throttle, meta):
        """POST with retries; returns (raw, latency_s, attempts) or None after logging the failure."""
        url, headers = endpoint(model)
        for attempt in range(1, self.max_retries + 1):
            throttle.wait()
            t0 = self.clock()
            try:
                status, payload, rheaders = self.post(url, headers, body, self.timeout)
            except Exception as e:                                  # connection errors, timeouts
                status, payload, rheaders = None, {"error": f"{type(e).__name__}: {e}"[:500]}, {}
            latency = self.clock() - t0
            if status == 200:
                return payload, latency, attempt
            retry = status is None or status in RETRY_STATUS
            self._fail({**meta, "attempt": attempt, "status": status, "response": payload, "will_retry":
                        retry and attempt < self.max_retries})
            if not retry or attempt == self.max_retries:
                return None
            after = (rheaders or {}).get("Retry-After") or (rheaders or {}).get("retry-after")
            try:
                wait = float(after)
            except (TypeError, ValueError):
                wait = min(BACKOFF_CAP_S, 2.0 ** attempt)
            self.sleep(wait)
        return None

    def run(self, model, records, questions=("flaky", "category"), tag=None, context=None, sentence=True):
        """Ask every question of every record (one request each), skipping answered ids. Returns counts.

        `context` (the context experiment): {test_id: pieces}, covering every record (an empty list for a test with none). The state is
        then `model_input(record, context=pieces)` and each question carries CONTEXT_SENTENCE, unless `sentence` is
        False (the context experiment's no-sentence arm, 2026-10-27: the context state with the test-only question)."""
        if model not in MODELS:
            raise ValueError(f"unknown model {model!r}; expected one of {sorted(MODELS)}")
        from src.data.inputs import model_input
        done, throttle = self.answered(model), Throttle(self.per_minute, self.clock, self.sleep)
        counts, spent = {"answered": 0, "skipped": 0, "failed": 0}, self.spend()
        with open(self.path(model), "a", encoding="utf-8") as f:
            for r in records:
                for qid in questions:
                    if (r["test_id"], qid) in done:
                        counts["skipped"] += 1
                        continue
                    total = sum(spent.values())
                    if total >= self.spend_cap:
                        raise BudgetStop(f"cumulative spend ${total:.2f} reached the ${self.spend_cap:.2f} cap: "
                                         "stop and ask before spending more")
                    meta = {"test_id": r["test_id"], "question": qid, "model": model, "tag": tag}
                    state = model_input(r) if context is None else model_input(r, context=context[r["test_id"]])
                    got = self._call(model, request_body(model, state, qid, context is not None and sentence), throttle,
                                     meta)
                    if got is None:
                        counts["failed"] += 1
                        continue
                    raw, latency, attempts = got
                    try:
                        parsed = parse(model, qid, raw)
                    except ResponseError as e:
                        self._fail({**meta, "status": 200, "parse_error": str(e), "response": raw})
                        counts["failed"] += 1
                        continue
                    rec = {**meta, "ts": datetime.now(timezone.utc).isoformat(), "label": r.get("label_binary"),
                           "category": r.get("category"), **parsed,
                           "cost_usd": cost_usd(model, parsed["input_tokens"]), "latency_s": round(latency, 3),
                           "attempts": attempts, "raw": raw,
                           **({"context_pieces": len(context[r["test_id"]]), "context_sentence": sentence}
                              if context is not None else {})}
                    f.write(json.dumps(rec) + "\n")
                    f.flush()
                    spent[model] = spent.get(model, 0.0) + rec["cost_usd"]
                    done.add((r["test_id"], qid))
                    counts["answered"] += 1
        self.log(f"{model}: {counts}; spend so far {self.spend()}")
        return counts
