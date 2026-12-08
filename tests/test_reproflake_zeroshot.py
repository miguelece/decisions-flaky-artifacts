"""ReproFlake: the zero-shot runner's smoke set and spend cap across phases (no live calls)."""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load():
    spec = importlib.util.spec_from_file_location("reproflake_zeroshot",
                                                  ROOT / "scripts" / "reproflake_zeroshot.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


rf_zeroshot = _load()


def _recs():
    cats = ["ID"] * 20 + ["OD"] * 6 + ["NIO"] * 5 + ["TD"] * 4
    return [{"test_id": f"r{i:03d}", "category": c} for i, c in enumerate(cats)]


def test_smoke_set_is_stratified_seeded_and_fixed():
    recs = _recs()
    s = rf_zeroshot.smoke_records(recs)
    assert [r["category"] for r in s].count("ID") == 3 and [r["category"] for r in s].count("TD") == 2
    assert len(s) == 10 and len({r["test_id"] for r in s}) == 10
    assert [r["test_id"] for r in s] == [r["test_id"] for r in rf_zeroshot.smoke_records(recs)]       # same set before/after
    assert [r["test_id"] for r in s] == sorted(r["test_id"] for r in s)


def test_cap_counts_spend_in_the_other_phase_directories(tmp_path, monkeypatch):
    monkeypatch.setattr(rf_zeroshot, "OUT", tmp_path)
    for d, usd in (("smoke_before", 4.0), ("main", 3.0)):
        (tmp_path / d).mkdir()
        # clef costs $0.24 per million input tokens
        line = {"test_id": "x", "question": "fourway", "input_tokens": usd / 0.24 * 1e6}
        (tmp_path / d / "clef.jsonl").write_text(json.dumps(line) + "\n", encoding="utf-8")
    s = rf_zeroshot.spend()
    assert round(s["smoke_before"]["clef"], 6) == 4.0 and round(s["main"]["clef"], 6) == 3.0
    seen = {}

    class FakeHarness:
        def __init__(self, out_dir, spend_cap=None, **kw):
            seen["cap"] = spend_cap
        def run(self, *a, **kw):
            pass
        def spend(self):
            return {}

    monkeypatch.setattr(rf_zeroshot, "Harness", lambda *a, **kw: FakeHarness(*a, **kw) if "spend_cap" in kw else
                        __import__("src.api.systemone", fromlist=["Harness"]).Harness(*a, **kw))
    monkeypatch.setattr(rf_zeroshot, "records", _recs)
    rf_zeroshot.run_phase("smoke-after", ["clef"])
    assert round(seen["cap"], 6) == 10.0 - 7.0
