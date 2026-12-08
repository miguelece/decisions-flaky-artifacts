"""Write-up A30: the Kev and trained-model manifest checks on hand-built manifests, the start-loss rule, the run loader,
the training-code call check, Laya's pin history and the resume search on a fake repository, the cache reader, the
summary's unverified list, and the saved report's consistency and wording."""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


A30 = _load("fresh_runs")
OUT = ROOT / "results" / "fresh_runs"
INIT, BASE = "jaredpalmer/kev-4b@c1b3758b14b30d9e0e7f2e90aa12a1823ff2df46", "1001bb4d826a52d1f399e183466143f4da7b741b"


def kev_info(run, k, s, init=INIT, base=BASE, out_fs=None, data_name=None):
    out = f"/home/u/kev_runs/{run}/{out_fs or f'fold{k}_seed{s}'}"
    argv = ["kev.train", "--base_revision", base, "--init_from", init, "--seed", str(s),
            "--data", f"/x/data/{data_name or f'fold{k}_train.jsonl'}", "--out", out]
    return {"fold": k, "seed": s, "train_argv": argv, "weights_dir": out}


def ok(checks):
    return {c: o for c, o, _ in checks}


def test_kev_manifest_checks():
    assert ok(A30.kev_checks("kev4b", 2, 43, kev_info("kev4b", 2, 43), INIT, BASE)) == {"start": True, "own": True}
    assert not ok(A30.kev_checks("kev4b", 2, 43, kev_info("kev4b", 2, 43, init=INIT[:-1] + "0"), INIT, BASE))["start"]
    assert not ok(A30.kev_checks("kev4b", 2, 43, kev_info("kev4b", 2, 43, base="0" * 40), INIT, BASE))["start"]
    assert not ok(A30.kev_checks("kev4b", 2, 43, kev_info("kev4b", 2, 43, out_fs="fold1_seed43"), INIT, BASE))["own"]
    assert not ok(A30.kev_checks("kev4b", 2, 43, kev_info("kev4b", 2, 43, data_name="fold3_train.jsonl"), INIT, BASE))["own"]
    assert ok(A30.kev_checks("kev4b_balanced", 1, 44,
                             kev_info("kev4b_balanced", 1, 44, data_name="fold1_seed44_train.jsonl"), INIT, BASE))["own"]
    bad_dir = kev_info("kev4b", 2, 43)
    bad_dir["weights_dir"] = "/home/u/kev_runs/kev4b/fold2_seed42"
    assert not ok(A30.kev_checks("kev4b", 2, 43, bad_dir, INIT, BASE))["own"]
    bad_seed = kev_info("kev4b", 2, 43)
    bad_seed["seed"] = 44                                                     # paths right, recorded seed wrong
    assert not ok(A30.kev_checks("kev4b", 2, 43, bad_seed, INIT, BASE))["own"]


def test_kev_transfer_arms_score_their_source_runs_same_fold_seed():
    arm = "kev4b_reproflake_on_flakebench"
    good = kev_info("kev4b_reproflake", 3, 42)
    assert ok(A30.kev_checks(arm, 3, 42, good, INIT, BASE))["own"]
    other_seed = kev_info("kev4b_reproflake", 3, 43)
    other_seed["seed"] = 42
    assert not ok(A30.kev_checks(arm, 3, 42, other_seed, INIT, BASE))["own"]
    assert not ok(A30.kev_checks("kev4b", 3, 42, good, INIT, BASE))["own"]       # only the mapped arms may


def trained_info(k, s, first, last):
    return {"fold": k, "config": {"seed": s}, "history": [{"train_loss": first}, {"train_loss": last}]}


def test_trained_manifest_checks_and_the_start_loss_rule():
    assert ok(A30.trained_checks(2, 43, trained_info(2, 43, 0.16, 0.01), 0.012)) == {"own": True, "start loss": True}
    assert not ok(A30.trained_checks(2, 43, trained_info(3, 43, 0.16, 0.01), 0.012))["own"]
    assert not ok(A30.trained_checks(2, 43, trained_info(2, 42, 0.16, 0.01), 0.012))["own"]
    assert not ok(A30.trained_checks(2, 43, trained_info(2, 43, 0.011, 0.005), 0.012))["start loss"]   # a warm start
    assert not ok(A30.trained_checks(2, 43, {"fold": 2, "config": {"seed": 43}}, 0.012))["start loss"]


def test_check_runs_uses_each_sets_median_last_loss(tmp_path):
    for fs, first, last in (("fold1_seed42", 0.16, 0.010), ("fold2_seed42", 0.17, 0.020), ("fold3_seed42", 0.009, 0.009)):
        d = tmp_path / "codebert_x" / fs
        d.mkdir(parents=True)
        k, s = int(fs[4]), int(fs[-2:])
        (d / "train_info.json").write_text(json.dumps(trained_info(k, s, first, last)))
    d = tmp_path / "kev4b" / "fold1_seed42"
    d.mkdir(parents=True)
    (d / "train_info.json").write_text(json.dumps(kev_info("kev4b", 1, 42)))
    saved = A30.runs(tmp_path)
    assert sorted(saved) == ["codebert_x", "kev4b"] and len(saved["codebert_x"]) == 3
    res = A30.check_runs(saved, INIT, BASE)
    loss = {fs: [c["ok"] for c in v if c["check"] == "start loss"][0] for fs, v in res["codebert_x"]["checks"].items()}
    assert loss == {"fold1_seed42": True, "fold2_seed42": True, "fold3_seed42": False}      # median last 0.010
    assert res["kev4b"]["family"] == "Kev" and all(c["ok"] for c in res["kev4b"]["checks"]["fold1_seed42"])


# ---------------------------------------------------------------- code and history

def test_calls_in_and_the_code_check():
    src = "import torch\ndef train(x):\n    m = Auto.from_pretrained(ID)\n    o = torch.optim.AdamW(m.parameters())\n" \
          "def other():\n    load()\n"
    assert A30.calls_in(src, "train") == {"Auto.from_pretrained", "torch.optim.AdamW", "m.parameters"}
    assert A30.calls_in(src, "missing") == set()
    real = A30.code_checks()
    assert all(c["ok"] for c in real) and len(real) == 3
    fake = {p: (ROOT / p).read_text(encoding="utf-8") for p, _ in A30.FRESH_CALLS}
    fake[A30.CODEBERT_SRC] = fake[A30.CODEBERT_SRC].replace("AutoModelForSequenceClassification.from_pretrained(",
                                                            "build_once(")
    checks = A30.code_checks(lambda p: fake[p])
    assert [c["ok"] for c in checks] == [False, True, True]
    assert checks[0]["missing"] == ["AutoModelForSequenceClassification.from_pretrained"]


def _fake_git(laya_sources, resume_lines=""):
    def git(*args):
        if args[0] == "log" and "-G" in args:
            return resume_lines
        if args[0] == "log":
            return "\n".join(laya_sources) + "\n"
        if args[0] == "show":
            return laya_sources[args[1].split(":")[0]]
        raise AssertionError(args)
    return git


def test_laya_pin_history_and_the_resume_search():
    pin = f'LAYA_REVISION = "{A30.LAYA_PIN}"\n'
    h = A30.history_checks(_fake_git({"c1": pin, "c2": "x = 1\n" + pin}))
    assert h["laya_pin_constant"] and h["never_resumed"] and h["laya_pins"] == {"c1": A30.LAYA_PIN, "c2": A30.LAYA_PIN}
    h = A30.history_checks(_fake_git({"c1": pin, "c2": 'LAYA_REVISION = "' + "a" * 40 + '"\n'}, "c9 feat: resume runs\n"))
    assert not h["laya_pin_constant"] and not h["never_resumed"] and h["resume_commits"] == ["c9 feat: resume runs"]
    assert A30.pin_of("no pin here") is None


def test_cache_reader_takes_nested_refs(tmp_path):
    m = tmp_path / A30.CACHE["codebert"]
    (m / "snapshots" / "aaa").mkdir(parents=True)
    (m / "snapshots" / "bbb").mkdir()
    (m / "refs" / "refs" / "pr").mkdir(parents=True)
    (m / "refs" / "main").write_text("aaa\n")
    (m / "refs" / "refs" / "pr" / "9").write_text("bbb")
    c = A30.cache_snapshots(tmp_path)
    assert c["codebert"] == {"snapshots": ["aaa", "bbb"], "refs": {"main": "aaa", "refs/pr/9": "bbb"}}
    assert c["laya"] == {"snapshots": [], "refs": {}}


def test_summary_lists_what_cannot_be_verified():
    res = {"codebert_x": {"family": "CodeBERT", "fold_seeds": 2, "checks": {
               "fold1_seed42": [{"check": "own", "ok": True, "detail": ""}, {"check": "start loss", "ok": True, "detail": ""}],
               "fold2_seed42": [{"check": "own", "ok": True, "detail": ""}, {"check": "start loss", "ok": False, "detail": "warm"}]}},
           "laya_y": {"family": "Laya", "fold_seeds": 1, "checks": {"fold1_seed42": [{"check": "own", "ok": True, "detail": ""}]}},
           "kev4b": {"family": "Kev", "fold_seeds": 1, "checks": {"fold1_seed42": [{"check": "start", "ok": True, "detail": ""}]}}}
    code = [{"ok": True}]
    cache = {"laya": {"snapshots": [A30.LAYA_PIN], "refs": {}}, "codebert": {"snapshots": ["a"], "refs": {"main": "a"}}}
    s = A30.summarize(res, code, {"laya_pin_constant": True, "never_resumed": True}, cache, {})
    got = {(u["run"], u["check"]) for u in s["unverified"]}
    assert got == {("codebert_x", "start loss"), ("codebert_x", "start"), ("codebert_x", "process"), ("laya_y", "process")}
    assert s["laya_start_verified"] and s["fresh_code"]
    rows = {r["run"]: r for r in s["rows"]}
    assert rows["laya_y"]["start"] == {"ok": 1, "of": 1} and rows["codebert_x"]["start"] == {"ok": 0, "of": 2}
    assert rows["kev4b"]["separate_processes"] and not rows["laya_y"]["separate_processes"]
    s = A30.summarize(res, code, {"laya_pin_constant": False, "never_resumed": True}, cache, {})
    assert ("laya_y", "start") in {(u["run"], u["check"]) for u in s["unverified"]}
    two = {**cache, "laya": {"snapshots": [A30.LAYA_PIN, "b" * 40], "refs": {}}}    # another snapshot could be loaded
    s = A30.summarize(res, code, {"laya_pin_constant": True, "never_resumed": True}, two, {})
    assert not s["laya_start_verified"] and ("laya_y", "start") in {(u["run"], u["check"]) for u in s["unverified"]}
    assert not A30.summarize(res, code, {"laya_pin_constant": True, "never_resumed": False}, cache, {})["fresh_code"]


# ---------------------------------------------------------------- the saved report

def test_saved_report_is_consistent():
    r = json.loads((OUT / "fresh_runs.json").read_text(encoding="utf-8"))
    md = (OUT / "fresh_runs.md").read_text(encoding="utf-8")
    assert r["n_fold_seeds"] == sum(r["by_family"].values()) == sum(x["fold_seeds"] for x in r["rows"])
    saved = (ROOT / "results" / "runs").glob("*/fold*_seed*/train_info.json")
    assert r["n_fold_seeds"] == len([t for t in saved if t.parent.parent.name not in A30.HELD_RUNS])
    assert r["fresh_code"] and r["laya_start_verified"] and r["history"]["never_resumed"]
    for row in r["rows"]:
        if row["family"] == "Kev":
            assert row["start"]["ok"] == row["own"]["ok"] == row["fold_seeds"] and row["separate_processes"]
        else:
            assert row["own"]["ok"] == row["start loss"]["ok"] == row["fold_seeds"]
        assert f"| {row['run']} |" in md
    assert {u["check"] for u in r["unverified"]} == {"start", "process"}
    for path in (OUT / "fresh_runs.md", OUT / "fresh_runs.json"):
        text = path.read_text(encoding="utf-8")
        for word in ("issue", "T4", "A22"):
            assert word not in text, (path.name, word)
