"""The Kev budget cut with context (on a one-token-per-character stand-in tokenizer) and the length summary."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("context_kev_inputs", ROOT / "scripts" / "context_kev_inputs.py")
KI = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(KI)

ENC, DEC = (lambda s: list(s)), (lambda ids: "".join(ids))      # one token per character


def test_fit_keeps_short_inputs_cuts_long_ones_from_the_end_and_never_cuts_the_test():
    test, ctx = "TEST", "TEST\n// ---\nABCDEFGHIJ"
    state, l = KI.fit(ENC, DEC, test, ctx, test, max_state=100)
    assert state == ctx and not l["cut"] and l["final"] == len(ctx) + 1
    state, l = KI.fit(ENC, DEC, test, ctx, test, max_state=10)                     # 9 tokens of state
    assert state == ctx[:9] and state.startswith(test) and l["cut"] and l["final"] == 10
    long_test = "T" * 20
    state, l = KI.fit(ENC, DEC, long_test, long_test + "\n// ---\nX", "T" * 9, max_state=10)
    assert state == "T" * 9 and l["dropped"] and not l["cut"]                       # the test-only truncated state


def test_summarize_per_category_shares():
    lengths = {"a": {"test": 10, "full": 50, "final": 30, "cut": True, "dropped": False},
               "b": {"test": 20, "full": 20, "final": 20, "cut": False, "dropped": False},
               "c": {"test": 5, "full": 9, "final": 9, "cut": False, "dropped": False}}
    s = KI.summarize(lengths, {"a": "ID", "b": "ID", "c": "OD"})
    assert (s["ID"]["tests"], s["ID"]["cut"], s["ID"]["cut_share"], s["ID"]["with_context"]) == (2, 1, 0.5, 1)
    assert s["all"]["final_tokens"]["max"] == 30 and s["OD"]["test_tokens"]["median"] == 5
