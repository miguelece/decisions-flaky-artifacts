"""One client for hosted System One decision models: Cloudflare Clef / Clef-flash and Jev (OpenRouter).

All three take the same {state, questions} request and return per-option probabilities. Every call is
appended to a JSONL log with the served model version, input tokens and cost.

Credentials (from the environment or .env):
    CLOUDFLARE_ACCOUNT_ID, CLOUDFLARE_API_TOKEN   for clef, clef-flash
    OPENROUTER_API_KEY                            for jev

Clef's head is joint: questions sent in one request can influence each other. Call `decide` with one
question per request to keep them independent (the project's default for Clef and Clef-flash).
"""
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

from src.data.inputs import require_model_inputs

# USD per million input tokens; output tokens are free for all three.
# Checked 2026-10-03: developers.cloudflare.com/workers-ai/platform/pricing/, openrouter.ai/typesafe/jev-1.13
PRICE_PER_M_INPUT = {"clef": 0.24, "clef-flash": 0.09, "jev": 0.042}

MODELS = {
    "clef": "@cf/cloudflare/clef",
    "clef-flash": "@cf/cloudflare/clef-flash",
    "jev": "typesafe/jev-1.13",
}

FLAKY_NOUL = {
    "type": "noul",
    "instructions": "Is this test flaky?",
    "criteria": {
        "true": "The test can pass and fail on the same code (non-deterministic outcome).",
        "false": "The test outcome is deterministic for the same code.",
    },
}

FLAKY_CATEGORY = {
    "type": "choice",
    "instructions": "Which kind of flakiness, if any, does this test have?",
    "criteria": {
        "async wait": "Depends on asynchronous work finishing within a fixed wait.",
        "concurrency": "Depends on thread interleaving or shared state between threads.",
        "time": "Depends on the system clock, dates or time zones.",
        "unordered collections": "Assumes an order for an unordered collection.",
        "test order dependency": "Depends on state left behind by other tests.",
        "non-flaky": "Not flaky.",
    },
}


def load_dotenv(path=".env"):
    """Minimal .env reader (KEY=VALUE lines); existing environment variables win."""
    p = Path(path)
    if not p.exists():
        return
    for line in p.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


class SystemOneClient:
    def __init__(self, model, log_path="results/pilot/systemone_calls.jsonl", timeout=60, retries=3):
        if model not in MODELS:
            raise ValueError(f"unknown model {model!r}; expected one of {sorted(MODELS)}")
        load_dotenv()
        self.model, self.timeout, self.retries = model, timeout, retries
        self.log_path = Path(log_path)
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        self.session = requests.Session()
        if model == "jev":
            self.url = "https://openrouter.ai/api/alpha/decisions"
            self.session.headers["Authorization"] = f"Bearer {os.environ['OPENROUTER_API_KEY']}"
        else:
            account = os.environ["CLOUDFLARE_ACCOUNT_ID"]
            self.url = f"https://api.cloudflare.com/client/v4/accounts/{account}/ai/run/{MODELS[model]}"
            self.session.headers["Authorization"] = f"Bearer {os.environ['CLOUDFLARE_API_TOKEN']}"

    def _post(self, body):
        for attempt in range(self.retries):
            r = self.session.post(self.url, json=body, timeout=self.timeout)
            if r.status_code in (429, 500, 502, 503, 504) and attempt < self.retries - 1:
                time.sleep(2 ** attempt)
                continue
            r.raise_for_status()
            return r.json()

    def decide(self, state, questions, tag=None):
        """Send one request; return {"answers", "model_version", "input_tokens", "cost_usd", "raw"}."""
        require_model_inputs([state])
        body = {"state": state, "questions": questions}
        if self.model == "jev":
            body["model"] = MODELS["jev"]
        t0 = time.perf_counter()
        resp = self._post(body)
        latency = time.perf_counter() - t0
        # Workers AI wraps the model output as {"result": ..., "success": ...}
        out = resp.get("result", resp) if self.model != "jev" else resp
        usage = out.get("usage") or {}
        input_tokens = usage.get("input_tokens", usage.get("prompt_tokens"))
        cost = usage.get("cost")
        if cost is None and input_tokens is not None:
            cost = input_tokens * PRICE_PER_M_INPUT[self.model] / 1e6
        rec = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "client_model": self.model,
            "model_version": out.get("model"),
            "provider": out.get("provider"),
            "tag": tag,
            "question_ids": list(questions),
            "input_tokens": input_tokens,
            "cost_usd": cost,
            "latency_s": round(latency, 3),
            "usage_raw": usage,
            "answers": out.get("answers"),
        }
        with self.log_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")
        return {"answers": out.get("answers"), "model_version": rec["model_version"],
                "input_tokens": input_tokens, "cost_usd": cost, "raw": resp}


def p_flaky(answer):
    """P(flaky) from a noul answer, or 1 - P(non-flaky) from the category choice answer."""
    if answer.get("type") == "noul":
        return answer["noul"]
    return 1.0 - answer["probabilities"].get("non-flaky", 0.0)
