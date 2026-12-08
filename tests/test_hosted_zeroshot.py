"""The zero-shot full-pass script on recorded responses (no live calls)."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

from src.api import systemone as so

ROOT = Path(__file__).resolve().parents[1]
REC = json.loads((Path(__file__).parent / "fixtures" / "systemone_recorded.json").read_text(encoding="utf-8"))["responses"]


def _load():
    spec = importlib.util.spec_from_file_location("hosted_zeroshot", ROOT / "scripts" / "hosted_zeroshot.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


zeroshot = _load()


@pytest.fixture(autouse=True)
def creds(monkeypatch):
    for k in ("CLOUDFLARE_ACCOUNT_ID", "CLOUDFLARE_API_TOKEN", "OPENROUTER_API_KEY"):
        monkeypatch.setenv(k, "test")


def _api(calls):
    def post(url, headers, body, timeout):
        calls.append(body)
        model = "jev" if "model" in body else ("clef-flash" if "clef-flash" in url else "clef")
        (qid,) = body["questions"]
        return 200, REC[f"{model}/{qid}"], {}
    return post


def _run(tmp_path, model, calls, **kw):
    return zeroshot.run(model, out=tmp_path, post=_api(calls), sleep=lambda s: None, env=None, log=lambda *_: None, **kw)


def test_canonical_sets_are_the_frozen_fold_ids():
    assert zeroshot.expected() == {("flakebench", "flaky"): 8210, ("flakebench", "category"): 8210, ("idoft", "flaky"): 3693}
    fb = zeroshot.records("flakebench")
    assert [r["test_id"] for r in fb] == sorted(zeroshot.load_folds("flakebench")["fold_of"])


def test_six_way_question_on_flakebench_only_and_one_dir_per_model(tmp_path):
    calls = []
    counts = _run(tmp_path, "jev", calls, limit=3)
    assert counts == {"flakebench": {"answered": 6, "skipped": 0, "failed": 0},
                      "idoft": {"answered": 3, "skipped": 0, "failed": 0}}
    rows = [json.loads(l) for l in (tmp_path / "jev" / "jev.jsonl").read_text(encoding="utf-8").splitlines()]
    asked = {(r["test_id"][:3], r["question"], r["tag"]) for r in rows}
    assert asked == {("fb-", "flaky", "zeroshot:flakebench"), ("fb-", "category", "zeroshot:flakebench"),
                     ("ido", "flaky", "zeroshot:idoft")}
    assert all(len(b["questions"]) == 1 for b in calls)
    # resume: nothing is asked twice
    assert _run(tmp_path, "jev", calls, limit=3)["idoft"] == {"answered": 0, "skipped": 3, "failed": 0}
    assert len(calls) == 9


def test_each_model_gets_a_third_of_the_spend_stop(tmp_path, monkeypatch):
    assert zeroshot.PER_MODEL_CAP * len(so.MODELS) == pytest.approx(so.SPEND_CAP_USD)
    monkeypatch.setattr(zeroshot, "PER_MODEL_CAP", 1e-9)
    calls = []
    with pytest.raises(so.BudgetStop):
        _run(tmp_path, "clef", calls, limit=2)
    assert len(calls) == 1                                               # stops before the second request


def _score():
    spec = importlib.util.spec_from_file_location("hosted_zeroshot_score", ROOT / "scripts" / "hosted_zeroshot_score.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.parametrize("question", ["flaky", "category"])
def test_scorer_pools_every_test_once_raw_as_returned_and_fits_on_validation(question):
    sc = _score()
    folds = zeroshot.load_folds("idoft" if question == "flaky" else "flakebench")
    recs = zeroshot.records("idoft" if question == "flaky" else "flakebench")
    by_id = {r["test_id"]: r for r in recs}
    rng = np.random.default_rng(0)
    k = len(sc.OUTCOMES[question])
    ans = {}
    for r in recs:                                   # informative but miscalibrated; some exact zeros (Jev-like)
        p = rng.dirichlet(np.ones(k))
        p[-1 if question == "flaky" else 0] += 2.0 * (r["label_binary"] if question == "flaky" else 1 - r["label_binary"])
        p[rng.integers(k)] = 0.0 if rng.random() < 0.1 else p[rng.integers(k)]
        ans[r["test_id"], question] = list(p / p.sum())
    dataset = "idoft" if question == "flaky" else "flakebench"
    ids, probs, fold_ids, params = sc.pooled("jev", dataset, question, ans, by_id, folds)
    assert sorted(ids) == sorted(folds["fold_of"]) and len(ids) == len(set(ids))
    assert all(folds["fold_of"][t] == f for t, f in zip(ids, fold_ids))
    assert np.array_equal(probs["raw"], np.array([ans[t, question] for t in ids]))
    assert set(probs) == set(sc.HEADS[dataset, question]) and set(params) == {1, 2, 3, 4}
    for m, p in probs.items():
        assert p.shape == (len(ids), k) and np.isfinite(p).all()
        assert np.allclose(p.sum(1), 1.0)


def test_status_reports_coverage_spend_and_unanswered_failures(tmp_path, capsys):
    _run(tmp_path, "clef", [], limit=2, datasets=("idoft",))
    (tmp_path / "clef" / "failures.jsonl").write_text(
        json.dumps({"test_id": "idoft-99999", "question": "flaky"}) + "\n", encoding="utf-8")
    lines = zeroshot.status(tmp_path)
    assert "idoft/flaky 2/3693" in lines[0] and "flakebench/category 0/8210" in lines[0]
    assert "1 still unanswered" in lines[0]
    assert lines[-1].startswith("total spend $")
