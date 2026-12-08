"""Write-up W step 3: the RQ2 table across FlakeBench and ReproFlake. The length-only reader, the checks against A13,
A2, A16 and F4, the limits recount, the cell formats, and the saved outputs against the published files (A13's and
A15's rows, A2, A16, T) and values copied by hand from their reports."""
import csv
import importlib.util
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


W = _load("final_rq2")
OUT = W.OUT


def _json(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


# ---------------------------------------------------------------- units

def _panel():
    labels = ["non-flaky", "a", "b"]
    return SimpleNamespace(labels=labels, cats=[1, 2], ids=["t0", "t1", "t2"], flaky=np.array([False, True, True]))


def _csv(tmp_path, rows, cols=("p_a", "p_b")):
    p = tmp_path / "len.csv"
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["test_id", *cols])
        w.writerows(rows)
    return p


def test_fb_length_probs(tmp_path):
    P = W.fb_length_probs(_panel(), _csv(tmp_path, [["t1", 0.2, 0.8], ["t2", 0.6, 0.4]]))
    assert P.tolist() == [[0, 0, 0], [0, 0.2, 0.8], [0, 0.6, 0.4]]
    with pytest.raises(SystemExit, match="do not cover"):
        W.fb_length_probs(_panel(), _csv(tmp_path, [["t1", 0.2], ["t2", 0.6]], cols=("p_a",)))
    with pytest.raises(SystemExit, match="not the FlakeBench flaky tests"):
        W.fb_length_probs(_panel(), _csv(tmp_path, [["t1", 0.2, 0.8]]))


def _row(key, point, lo, hi, kind="seeds", k=3, verdict="ahead", nlo=None, nhi=None):
    return {"key": list(key), "point": point, "old": {"lo": lo, "hi": hi}, "new": {"lo": nlo or lo, "hi": nhi or hi},
            "kind": kind, "units": 3 if kind == "seeds" else 1, "k_above": k, "old_verdict": verdict,
            "new_verdict": verdict}


def test_check_a13():
    k = ("margins", "FlakeBench", "Kev-4B", "raw", "margin")
    mine = [_row(k, 0.5, 0.3, 0.7), _row(("W3", "x", "y", "raw", "z"), 0, 0, 0)]
    assert W.check_a13(mine, [_row(k, 0.5, 0.3, 0.7)]) == ([], 1)
    bad, _ = W.check_a13(mine, [_row(k, 0.5, 0.3, 0.71)])
    assert bad and bad[0][1] == "hi"
    bad, _ = W.check_a13(mine, [_row(k, 0.5, 0.3, 0.7, k=2)])
    assert bad == [(k, "k_above", 3, 2)]
    assert W.check_a13(mine, [])[0] == [(k, "missing in A13")]


def test_check_a2_and_a16():
    k = ("W3", "ReproFlake", "Kev-4B", "raw", "margin_idodtd")
    a2 = {"margins": {"raw": {"Kev-4B": {"idodtd": {"margin": {"point": 0.2, "lo": 0.1, "hi": 0.3}, "k_ahead": 3}}}}}
    assert W.check_a2([_row(k, 0.2, 0.1, 0.3)], a2) == ([], 1)
    assert W.check_a2([_row(k, 0.2, 0.1, 0.3, k=2)], a2)[0] == [(list(k), "k", 2, 3)]
    rows = [_row(("W3", "FlakeBench", "Length-only", "raw", "macro_f1"), 0.28, 0.2, 0.34, kind="fixed"),
            _row(("W3", "FlakeBench", "Jev", "bcts", "minus_length"), 0.1, 0.0, 0.2, kind="runs", k=0)]
    a16 = {"tables": {"length": {"f4": {"macro_f1": {"point": 0.28, "lo": 0.2, "hi": 0.34}}}},
           "differences": {"Jev|bcts|length|macro_f1": {"point": 0.1, "ci95": [0.0, 0.2], "k_ahead": 0},
                           "Jev|bcts|length_surface|macro_f1": {"point": 9, "ci95": [9, 9], "k_ahead": 0},
                           "length|floor|macro_f1": {"point": 9, "ci95": [9, 9]}}}
    assert W.check_a16(rows, a16) == ([], 2)
    a16["differences"]["Jev|bcts|length|macro_f1"]["ci95"] = [0.0, 0.21]
    assert W.check_a16(rows, a16)[0][0][1] == "hi"


def test_limits_recount():
    ids = ["NIO"] * 5 + ["OD"] * 4 + ["TD"] * 2 + ["ID"] * 3
    groups = ["junit-quickcheck"] * 5 + ["ormlite-core"] * 3 + ["x"] + ["y", "y"] + ["z", "x", "w"]
    data = SimpleNamespace(y_lab=ids, groups=groups, source=["iDoFT"] * 11 + ["Jira", "Jira", "iDoFT"],
                           no_overlap=np.array([False] * 9 + [True] * 5))
    data.source = ["iDoFT"] * 9 + ["Jira", "Jira"] + ["iDoFT"] * 3
    logged = {**W.LOGGED, "nio": {**W.LOGGED["nio"], "count": (5, 5)}, "od": {**W.LOGGED["od"], "count": (3, 4)}}
    orig = W.LOGGED
    try:
        W.LOGGED = logged
        out = W.limits(data)
        assert out["nio"] == {"project": "junit-quickcheck", "count": 5, "of": 5, "share": 1.0, "projects": 1}
        assert (out["od"]["count"], out["od"]["of"]) == (3, 4)
        assert out["single_category"] == {"repositories": 6, "one": 5, "two": 1, "three_or_more": 0}
        assert out["td"] == {"tests": 2, "sources": {"Jira": 2}}
        assert out["overlap"] == {"in_frozen": 9, "kept_without": 5}
        W.LOGGED = {**logged, "od": {**logged["od"], "count": (4, 4)}}
        with pytest.raises(SystemExit):
            W.limits(data)
        W.LOGGED = logged
        data.source[9] = "iDoFT"
        with pytest.raises(SystemExit):
            W.limits(data)
    finally:
        W.LOGGED = orig


def test_cells():
    seeds = {"point": 0.4589, "new": {"lo": 0.3, "hi": 0.6}, "new_verdict": "ahead", "k_above": 3, "kind": "seeds",
             "units": 3}
    runs = {**seeds, "kind": "runs", "units": 2, "k_above": 1, "new_verdict": "level"}
    c = W._cell(seeds, "here")
    assert c == {"point": 0.4589, "lo": 0.3, "hi": 0.6, "source": "here", "verdict": "ahead", "k": 3}
    assert W._cell(runs, "here")["k"] is None
    assert W.md_cell(c, True) == "+0.459 [+0.300, +0.600] 3/3 **ahead**"
    assert W.md_cell({**W._cell(runs, "h"), "stable": False}, True) == "+0.459 [+0.300, +0.600] †"
    assert W.md_cell({"point": -0.0213, "lo": -0.1, "hi": 0.05}) == "−0.021 [−0.100, 0.050]"
    assert W.tex_cell(c, True) == r"\textbf{+0.459}\,3/3"
    assert W.tex_cell({**c, "verdict": "level", "k": None, "point": -0.5, "stable": False}, True) == r"$-$0.500$^\dagger$"
    assert W.md_cell(None) == "—" and W.tex_cell(None) == "---"


def test_barred_words():
    assert W.barred_words("a review of P6") == ["review", "P6"]


# ---------------------------------------------------------------- the saved outputs

@pytest.fixture(scope="module")
def saved():
    return (_json("results/final/w/rq2/rq2.json"), (OUT / "rq2.md").read_text(encoding="utf-8"),
            (OUT / "rq2.tex").read_text(encoding="utf-8"))


def _by(rows):
    return {tuple(r["key"]): r for r in rows}


def test_floor_cells_are_a15s(saved):
    r, _, _ = saved
    a15 = _by(_json("results/borderline/categories.json")["rows"])
    unstable = {tuple(x["key"]) for x in _json("results/borderline/borderline.json")["not_stable"]}
    n = 0
    for row in r["table"]:
        if row["model"] == "Length-only":
            continue
        for ds, blk in (("FlakeBench", row["flakebench"]), ("ReproFlake", row["four_way"])):
            if blk is None:
                continue
            k = ("margins", ds, row["model"], row["method"], "margin")
            c, p = blk["minus_floor"], a15[k]
            assert (c["point"], c["lo"], c["hi"], c["verdict"]) == (p["point"], p["new"]["lo"], p["new"]["hi"],
                                                                    p["new_verdict"]), k
            assert c["stable"] == (k not in unstable) and c["source"].startswith("A15")
            n += 1
    assert n == 2 * (8 + 8)                     # eight FlakeBench models with FlakyLens focal (FL release)
    t15 = _by(_json("results/borderline/category_transfer.json")["rows"])
    for t in r["transfer"]:
        k = ("category_transfer", "main", t["from"], t["to"], t["model"], t["method"], "transfer_minus_floor")
        assert t["transfer_minus_floor"]["point"] == t15[k]["point"]


def test_values_against_their_reports(saved):
    """Copied by hand: F4/S (Kev-4B FlakeBench raw 0.640, BCTS 0.577), A2 (ID/OD/TD Kev-4B raw 0.547, BCTS 0.579,
    Jev BCTS 0.578), A16 (length-only 0.285; Kev-4B raw minus it +0.355), A15/S1 (Kev-4B FlakeBench raw margin
    +0.459, ReproFlake raw +0.185), T (Kev-4B FlakeBench to ReproFlake 0.657), A10/A2 floors."""
    r, _, _ = saved
    t = {(x["model"], x["method"]): x for x in r["table"]}
    f = lambda c: round(c["point"], 3)
    assert f(t["Kev-4B", "raw"]["flakebench"]["macro_f1"]) == 0.640
    assert f(t["Kev-4B", "bcts"]["flakebench"]["macro_f1"]) == 0.577
    assert f(t["Kev-4B", "raw"]["idodtd"]["macro_f1"]) == 0.547
    assert f(t["Kev-4B", "bcts"]["idodtd"]["macro_f1"]) == 0.579
    assert f(t["Jev", "bcts"]["idodtd"]["macro_f1"]) == 0.578
    assert f(t["Length-only", "raw"]["flakebench"]["macro_f1"]) == 0.285
    assert f(t["Kev-4B", "raw"]["flakebench"]["minus_length"]) == 0.355
    assert f(t["Kev-4B", "raw"]["flakebench"]["minus_floor"]) == 0.459
    assert f(t["Kev-4B", "raw"]["four_way"]["minus_floor"]) == 0.185
    assert t["Kev-4B", "raw"]["flakebench"]["minus_floor"]["k"] == 3
    assert t["Jev", "raw"]["flakebench"]["minus_floor"]["k"] is None
    assert round(t["Kev-4B", "raw"]["idodtd"]["macro_f1"]["point"] - t["Kev-4B", "raw"]["idodtd"]["minus_floor"]["point"],
                 3) == 0.315
    tr = {(x["from"], x["model"], x["method"]): x for x in r["transfer"]}
    assert round(tr["flakebench", "Kev-4B", "raw"]["transfer"], 3) == 0.657
    assert round(tr["flakebench", "Kev-4B", "raw"]["transfer_minus_floor"]["point"], 3) == 0.342
    assert t["FlakyLens focal", "raw"]["flakebench"] is not None      # FL release


def test_limits_saved(saved):
    lim = saved[0]["limits"]
    assert lim["tests"] == 941
    assert (lim["nio"]["count"], lim["nio"]["of"]) == (100, 105) and "junit-quickcheck" in lim["nio"]["project"]
    assert (lim["od"]["count"], lim["od"]["of"]) == (85, 123) and "ormlite-core" in lim["od"]["project"]
    assert lim["td"]["sources"] == {"Jira": 36}
    assert lim["overlap"]["kept_without"] == 323 and lim["overlap"]["in_frozen"] == 941 - 323


def test_differences_are_value_minus_reference(saved):
    """Each computed difference's point is the model's macro-F1 minus length-only's (same metric), and ID/OD/TD's
    floor margin is the macro-F1 minus the drawn floor (A2: 0.315); a swapped reference breaks one of these."""
    r, _, _ = saved
    t = {(x["model"], x["method"]): x for x in r["table"]}
    length = t["Length-only", "raw"]
    floor3 = t["Kev-4B", "raw"]["idodtd"]["macro_f1"]["point"] - t["Kev-4B", "raw"]["idodtd"]["minus_floor"]["point"]
    assert abs(floor3 - _json("results/reproflake_idodtd/reproflake_idodtd.json")["floors"]["idodtd_drawn"]) < 1e-9
    n = 0
    for (name, meth), row in t.items():
        if name == "Length-only":
            continue
        for blk in ("flakebench", "idodtd", "four_way"):
            b, lb = row[blk], length[blk]
            if b is None:
                continue
            assert abs(b["minus_length"]["point"] - (b["macro_f1"]["point"] - lb["macro_f1"]["point"])) < 1e-9, (name, blk)
            n += 1
            if blk == "idodtd":
                assert abs(b["minus_floor"]["point"] - (b["macro_f1"]["point"] - floor3)) < 1e-9
    assert n == 2 * 8 + 2 * 8 * 2                # FlakyLens focal on FlakeBench (FL release)


def test_every_cell_says_where_it_comes_from(saved):
    r, _, _ = saved
    for row in r["table"]:
        for blk in (row["flakebench"], row["idodtd"], row["four_way"]):
            for c in (blk or {}).values():
                if c is not None:
                    assert c["source"] in ("A15, 10,000 resamples", "computed here, 1,000 resamples")
                    assert c["lo"] <= c["point"] <= c["hi"]


def test_captions_and_words(saved):
    r, md, tex = saved
    A31 = _load("table_hygiene")
    rows = A31.check_captions(md, {"rq2.tex": tex})
    tables = {x["table"]: x["missing"] for x in rows}
    for t in ("RQ2 across both datasets", "Transfer (T)", "Without the IDoFT-overlap tests (S2)",
              "RQ2 across FlakeBench and ReproFlake"):
        assert tables[t] == [], t
    blob = md + tex + json.dumps(r, ensure_ascii=False)
    assert W.barred_words(blob) == []
    for text in (tex, W.CAPTION):                                         # the project decisions of 2026-11-24
        assert "A15's" not in text and "10,000 resamples" in text
    assert r["checks"] and all(n > 0 for n in r["checks"].values())
