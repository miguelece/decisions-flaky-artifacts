"""Hosted answer accounting: the answer checks, the scored-as-wrong fill, the code citations, and the saved table's checks."""
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("hosted_accounting", ROOT / "scripts" / "hosted_accounting.py")
accounting = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(accounting)


def test_check_probs():
    assert accounting.check_probs({"true": 0.3, "false": 0.7}, "flaky") == (True, True, pytest.approx(0.0))
    ok, rng, dev = accounting.check_probs({"true": 0.3}, "flaky")
    assert not ok and rng
    ok, rng, dev = accounting.check_probs({c: 0.25 for c in accounting.QUESTIONS["fourway"]["criteria"]}, "fourway")
    assert ok and rng and dev == pytest.approx(0.0)
    four = {c: 0.33 for c in accounting.QUESTIONS["fourway"]["criteria"]}            # 1.32: in range, sum far off
    assert accounting.check_probs(four, "fourway")[2] == pytest.approx(0.32)
    assert not accounting.check_probs({"true": 1.2, "false": -0.2}, "flaky")[1]


def test_scored_as_wrong():
    out = accounting.scored_as_wrong({"a": [0.2, 0.8]}, ["a", "b", "c"], {"a": "true", "b": "true", "c": "false"},
                              ["false", "true"])
    assert out["a"] == [0.2, 0.8]                                            # answered rows untouched
    assert out["b"] == [1.0, 0.0] and out["c"] == [0.0, 1.0]                 # all mass on a wrong outcome


def test_account_counts(tmp_path, monkeypatch):
    monkeypatch.setattr(accounting, "ROOT", tmp_path)
    d = tmp_path / "x"
    d.mkdir()
    rec = lambda t, a, p: {"test_id": t, "question": "flaky", "model": "jev", "attempts": a,
                           "probs": {"true": p, "false": 1 - p}}
    (d / "jev.jsonl").write_text("\n".join(json.dumps(r) for r in
                                           [rec("idoft-1", 1, 0.2), rec("idoft-2", 2, 0.9), rec("fb-1", 1, 0.5)]) + "\n")
    fails = [{"test_id": "idoft-2", "question": "flaky", "model": "jev", "attempt": 1, "status": 429, "will_retry": True},
             {"test_id": "idoft-3", "question": "flaky", "model": "jev", "attempt": 6, "status": None, "will_retry": False}]
    (d / "failures.jsonl").write_text("\n".join(map(json.dumps, fails)) + "\n")
    row, fl, off = accounting.account("context", "jev", "IDoFT", "flaky", "context", "x/jev.jsonl", True,
                               ["idoft-1", "idoft-2", "idoft-3"])
    assert (row["requests"], row["answered"], row["failed"], row["retried"], row["posts"]) == (3, 2, 1, 1, 4)
    assert row["failed_attempts"] == {"429": 1, "None": 1} and len(fl) == 2 and not off
    assert fl[0]["answered_later"] and not fl[1]["answered_later"]


def test_treatment_citations_resolve():
    for _, _, _, (rel, needle) in accounting.TREATMENT:
        assert accounting.line_of(rel, needle).startswith(rel + ":")


def test_saved_table():
    out = ROOT / "results/hosted_accounting/hosted_accounting.json"
    if not out.exists():
        pytest.skip("hosted accounting not run")
    res = json.loads(out.read_text(encoding="utf-8"))
    for r in res["rows"]:
        assert r["answered"] + r["failed"] == r["requests"]
        assert r["posts"] >= r["answered"] and r["retried"] <= r["answered"]
        assert r["sum_off_within_rounding"] == r["sum_off"]               # only rounding, never a real mismatch
        if r["model"] != "Jev":
            assert r["sum_off"] == 0
    assert res["totals"]["failed"] == 0 and res["recomputed_rows"] == []
    text = out.read_text(encoding="utf-8") + (out.parent / "hosted_accounting.md").read_text(encoding="utf-8")
    assert '"probs"' not in text and "answers" not in res                     # counts only in shared output
