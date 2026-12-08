"""Final-report X1-X3 and L11 (results/extensions/PREREG.md): the cue-line edits, the subgroup statistics, the decision rules
on hand-built cells, the spend cap, and the saved reports."""
import json
import re
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import idoft_record as L11
import subgroup_detection as X1
import cue_deletion as X2
import cue_deletion_variants as V
import names_only_score as X3S
import extensions_api

SLEEP, LOCK = r"\bThread\.sleep\b", r"\bsynchronized\b"
TEXT = """@Test
public void testMethod() throws Exception {
    start();
    Thread.sleep(50);
    int n = count();
    if (n > 0) {
        stop();
    }
    assertEquals(1, n);
}"""


# ---------------------------------------------------------------- X2: the edits

def test_touched_lines_and_body():
    assert V.touched(TEXT, SLEEP) == {3}
    assert V.touched("a\nfoo(\nbar\nb", r"foo\(\nbar") == {1, 2}           # a match over two lines touches both
    assert V.body(TEXT.split("\n")) == list(range(2, 9))
    assert V.body(["int x;"]) is None


def test_edit_deletes_the_cue_lines_and_as_many_control_lines():
    e = V.edit(TEXT, SLEEP, [SLEEP, LOCK], np.random.default_rng(1))
    assert "Thread.sleep" not in e["cue"] and e["deleted"] == 1
    assert len(e["cue"].split("\n")) == len(e["control"].split("\n")) == len(TEXT.split("\n")) - 1
    assert "Thread.sleep" in e["control"]                                   # the control keeps every cue line
    assert e["control"].split("\n")[:2] == TEXT.split("\n")[:2]             # and the signature
    gone = [l for l in TEXT.split("\n") if l not in e["control"].split("\n")]
    assert len(gone) == 1 and gone[0].strip() not in ("}", "")              # never a punctuation-only line
    assert e == V.edit(TEXT, SLEEP, [SLEEP, LOCK], np.random.default_rng(1))


@pytest.mark.parametrize("text, reason", [
    ("int x;\nThread.sleep(1);", "no method body"),
    ("synchronized void testMethod() {\n    Thread.sleep(1);\n    run();\n}", None),
    ("void testMethod() {\n    Thread.sleep(1);\n}", "empty body"),
    ("void testMethod() {\n    Thread.sleep(1);\n    Thread.sleep(2);\n    run();\n}", "too few control lines"),
    ("@Test(timeout = 5)\nvoid testMethod() throws E { \n    Thread.sleep(1);\n    run();\n    go();\n}", None),
])
def test_edit_drop_reasons(text, reason):
    e = V.edit(text, SLEEP, [SLEEP, LOCK], np.random.default_rng(1))
    assert e.get("drop") == reason


def test_edit_drops_a_cue_on_the_signature():
    for text in ("synchronized void testMethod() {\n    a();\n    b();\n}",
                 "synchronized void testMethod() {\n    synchronized (x) {\n    }\n    a();\n    b();\n}"):   # and in the body
        assert V.edit(text, LOCK, [SLEEP, LOCK], np.random.default_rng(1)) == {"drop": "cue outside the body"}


def test_edit_control_avoids_every_cue_line():
    text = "void testMethod() {\n    Thread.sleep(1);\n    synchronized (x) {\n    }\n    a();\n}"
    for s in range(20):
        e = V.edit(text, SLEEP, [SLEEP, LOCK], np.random.default_rng(s))
        assert "synchronized" in e["control"] and "a();" not in e["control"]


def test_edited_texts_go_through_model_input():
    from src.data.inputs import ModelInput, model_input
    rec = {"test_id": "t", "raw_code": "@Test public void fooTest() { Thread.sleep(5); run(); assertTrue(ok); }",
           "class_name": "FooTest"}
    assert V.check_route(rec)
    text = str(model_input(rec))
    e = V.edit(text, SLEEP, [SLEEP], np.random.default_rng(0))
    sent = model_input(V.edited_record(rec, e["cue"]))
    assert isinstance(sent, ModelInput) and "sleep" not in sent and "testMethod" in sent


# ---------------------------------------------------------------- X1

def test_subgroup_values_recall_gap_and_skipped_folds():
    F6 = X1._load("usefulness")
    score = np.array([0.9, 0.8, 0.7, 0.2, 0.1, 0.05])
    yy = np.array([1, 1, 0, 0, 1, 0], float)
    sub = {s: np.zeros(6) for s in X1.SUBGROUPS}
    sub["async wait"] = np.array([1, 0, 0, 0, 0, 0], float)
    sub[X1.TOD] = np.array([0, 0, 0, 0, 1, 0], float)
    sub[X1.CUE] = np.array([1, 1, 0, 0, 0, 0], float)
    sub[X1.NOTHING] = np.array([0, 0, 0, 0, 1, 0], float)
    fold = np.array([1, 1, 1, 2, 2, 2])
    v = X1.values(F6, F6.per_category.Ranking(score), F6.Budget(score), yy, np.ones(6), sub, np.ones(6), fold, [1, 2])
    # the top 5% of 6 tests is 0.3 of the first test: the one async-wait test is worth 0.3
    assert v["recall5", "async wait"] == pytest.approx(0.3)
    assert v["recall5", X1.TOD] == 0.0
    assert v["gap5", f"async wait − {X1.TOD}"] == pytest.approx(0.3)
    assert v["auprc_fold", "async wait"] is not None                         # fold 2 has none: skipped, not an error
    masked = X1.values(F6, F6.per_category.Ranking(score), F6.Budget(score), yy, np.array([0, 1, 1, 1, 1, 1.0]), sub, np.ones(6),
                       fold, [1, 2])
    assert masked["recall5", "async wait"] is None                           # every test of the subgroup left out


def _row(lab, model, gap, verdict="ahead", stable=True, lo=0.1):
    return {"key": ["X1", lab, model, "gap5", gap], "p": 0.001, "new": {"lo": lo},
            "final": {"verdict": verdict, "stable": stable}}


def test_a_gap_counts_only_with_kev_and_two_hosted_under_every_labelling():
    gaps = [f"{a} − {b}" for a, b in X1.GAPS]
    models = (X1.KEV, *X1.HOSTED, X1.LENGTH)
    base = [_row(lab, m, g) for lab in X1.L9.LABELLINGS for m in models for g in gaps]
    p = {(r["key"][1], r["key"][2], r["key"][4]): 0.01 for r in base}
    g0 = gaps[0]
    assert X1.verdicts(base, p)[g0]["counts"]

    def broken(change):
        rows = [dict(r) for r in base]
        change(rows)
        return X1.verdicts(rows, p)[g0]["counts"]

    def fail(match):
        def f(rows):
            for r in rows:
                if match(r):
                    r["final"] = {"verdict": "level", "stable": True}
        return f
    last = X1.L9.LABELLINGS[-1]
    assert not broken(fail(lambda r: r["key"][2] == X1.KEV and r["key"][1] == last and r["key"][4] == g0))
    assert broken(fail(lambda r: r["key"][2] == X1.HOSTED[0] and r["key"][1] == last and r["key"][4] == g0))
    two = X1.HOSTED[:2]
    assert not broken(fail(lambda r: r["key"][2] in two and r["key"][1] == last and r["key"][4] == g0))
    rows = [dict(r) for r in base]
    rows[0]["final"] = {"verdict": "ahead", "stable": False}                  # a † verdict is not stated as holding
    assert not X1.verdicts(rows, p)[gaps[0]]["counts"]
    p2 = {**p, (X1.L9.LABELLINGS[0], X1.KEV, g0): 0.06}                       # Holm above 0.05
    assert not X1.verdicts(base, p2)[g0]["counts"]


# ---------------------------------------------------------------- X3 and X2 decisions

def _cell(point, lo, hi, ci90, verdict="behind", stable=True):
    return {"point": point, "new": {"lo": lo, "hi": hi}, "ci90": ci90, "final": {"verdict": verdict, "stable": stable}}


def test_x3_decision_rule():
    d = lambda c, p=0.001, m="macro_f1": X3S.decide(c, p, m)[0]
    assert d(_cell(-0.2, -0.3, -0.1, [-0.28, -0.12])) == "meaningful drop"
    assert d(_cell(0.2, 0.1, 0.3, [0.12, 0.28], "ahead")) == "meaningful rise"
    assert d(_cell(-0.2, -0.3, -0.1, [-0.28, -0.12]), p=0.2) == "no difference shown"     # Holm
    assert d(_cell(-0.05, -0.08, -0.02, [-0.07, -0.03])) == "equivalent"                  # below the threshold
    assert d(_cell(0.01, -0.02, 0.04, [-0.01, 0.03], "level")) == "equivalent"
    assert d(_cell(-0.05, -0.3, 0.2, [-0.26, 0.16], "level")) == "no difference shown"
    assert d(_cell(-0.1, -0.2, -0.01, [-0.19, -0.02]), m="top1") == "difference below the threshold"


def test_x3_prediction_reads_raw_macro_f1_only():
    cells = {(m, "raw", "macro_f1"): {"verdict": v} for m, v in zip(X3S.NAMES, ("equivalent", "meaningful drop"))}
    assert X3S.prediction(cells) == {"jev": "supported", "clef-flash": "refuted"}


def test_x2_top1_share_matches_f6_ties():
    cats = ["a", "b", "c"]
    assert X2.top1_share({"a": 0.6, "b": 0.3, "c": 0.1}, "a", cats) == 1.0
    assert X2.top1_share({"a": 0.4, "b": 0.4, "c": 0.1}, "a", cats) == 0.5
    assert X2.top1_share({"a": 0.1, "b": 0.4, "c": 0.4}, "a", cats) == 0.0


def test_x2_decision_rule():
    ok = {"verdict": "behind", "stable": True, "p_holm": 0.01, "point": -0.1, "ci90": [-0.2, -0.05], "lo": -0.2, "hi": -0.04}
    assert X2.decide(ok, "p_label") == ("lowered", None)
    assert X2.decide({**ok, "p_holm": 0.2}, "p_label")[0] == "no difference shown"
    assert X2.decide({**ok, "stable": False}, "p_label")[0] == "no difference shown"
    level = {**ok, "verdict": "level", "p_holm": 0.5, "lo": -0.05, "hi": 0.04, "ci90": [-0.04, 0.03]}
    assert X2.decide(level, "top1") == ("equivalent", "equivalent")
    assert X2.decide(level, "p_label") == ("no difference shown", None)              # no threshold for P(label)


def test_names_only_question_is_the_six_way_one_without_definitions():
    from src.api import systemone as so
    q, full = so.QUESTIONS["category_names"], so.QUESTIONS["category"]
    assert q["instructions"] == full["instructions"] and q["type"] == full["type"]
    assert list(q["criteria"]) == list(full["criteria"]) and set(q["criteria"].values()) == {""}


# ---------------------------------------------------------------- spend cap and L11

def test_spend_is_summed_over_folders_and_failures_ignored(tmp_path):
    (tmp_path / "a").mkdir()
    (tmp_path / "a" / "jev.jsonl").write_text('{"cost_usd": 0.5}\n{"cost_usd": 0.25}\n', encoding="utf-8")
    (tmp_path / "a" / "failures.jsonl").write_text('{"cost_usd": 9}\n', encoding="utf-8")
    assert extensions_api.spent([tmp_path / "a"]) == 0.75


def test_l11_counts_by_hand():
    rows_of = {"t1": ["i1"], "t2": ["i2", "i3"], "t3": ["i4"], "t4": ["i5"]}
    info = {"i1": {"tier": "exact", "category": "OD-Vic", "status": "Opened"},
            "i2": {"tier": "exact", "category": "NIO;ID", "status": ""},
            "i3": {"tier": "exact", "category": "UD", "status": "Accepted"},
            "i4": {"tier": "none", "category": "OD", "status": "Accepted"},                # not joined
            "i5": {"tier": "exact", "category": "NDOD;UD", "status": "DeveloperFixed"}}
    r = L11.counts(set(rows_of), rows_of, info)
    assert (r["tests"], r["joined"], r["od_or_id"], r["accepted_fix"]) == (4, 3, 2, 2)
    cat = {"a": "test order dependency", "b": "non-flaky", "c": "time", "d": "non-flaky"}
    assert L11.both_label_od([["a", "b"], ["c", "d"]], cat) == 1


# ---------------------------------------------------------------- saved outputs

@pytest.mark.parametrize("path, module, name", [
    ("results/extensions/subgroup_detection.json", X1, "subgroup_detection.md"), ("results/extensions/cue_deletion.json", X2, "cue_deletion.md"),
    ("results/extensions/names_only.json", X3S, "names_only.md"), ("results/label_noise/idoft_record.json", L11, "idoft_record.md")])
def test_saved_reports(path, module, name):
    p = ROOT / path
    if not p.exists():
        pytest.skip("not run yet")
    r = json.loads(p.read_text(encoding="utf-8"))
    md = (p.parent / name).read_text(encoding="utf-8")
    assert md == module.render(r) and not [w for w in module.BARRED if w in md + json.dumps(r, ensure_ascii=False)]


def test_saved_report_is_the_build_and_prose_is_guarded():
    import extensions_report as R
    load = lambda rel: json.loads((ROOT / rel).read_text(encoding="utf-8"))
    x1, x2, x3 = (load(f"results/extensions/{n}.json") for n in ("subgroup_detection", "cue_deletion", "names_only"))
    tex = R.macros(ROOT / "results/final/numbers.tex")
    md = (ROOT / "results/extensions/REPORT.md").read_text(encoding="utf-8")
    try:
        spent = extensions_api.spent()
    except KeyError:                     # the published answers leave out the cost fields
        spent = float(re.search(r"API spend: \$([0-9.]+) of", md).group(1))
    assert md == R.build(x1, x2, x3, load("results/label_noise/idoft_record.json"), tex, spent)
    assert not [w for w in R.BARRED if w in md]
    with pytest.raises(SystemExit):
        R.check_prose(x1, {**x2, "prediction_holds": False}, x3)
    with pytest.raises(SystemExit):
        R.fill(r"\NoSuchMacro{}", tex)


def test_l11_saved_counts():
    p = ROOT / "results/label_noise/idoft_record.json"
    r = json.loads(p.read_text(encoding="utf-8"))
    assert (r["tests"], r["pairs"], r["pairs_od"]) == (126, 47, 47)
