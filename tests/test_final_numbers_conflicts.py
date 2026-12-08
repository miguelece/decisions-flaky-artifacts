"""Macros for L9's three labellings and the FL release's pair tables (`scripts/final_numbers_conflicts.py`): every saved macro
against its source JSON, the family counts against the files' own structure, the builders on hand-built inputs, and
the names unique and TeX-safe."""
import importlib.util
import json
import re
import sys
import types
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


W = _load("final_numbers")
L = _load("final_numbers_conflicts")
N = types.SimpleNamespace(fmt=W.fmt, macro_name=W.macro_name, put=W.put, RQ2_MODEL=W.RQ2_MODEL)
TEX = dict(re.findall(r"\\newcommand\{\\([A-Za-z]+)\}\{([^}]*)\}", W.TEX.read_text(encoding="utf-8")))
J = lambda rel: json.loads((ROOT / rel).read_text(encoding="utf-8"))


def test_saved_macros_are_the_builders():
    built = W.l_macros()
    assert built and all(TEX[k] == v["value"] for k, v in built.items())
    rec = json.loads((W.OUT / "numbers.json").read_text(encoding="utf-8"))
    assert rec["counts"]["l"] == len(built)
    assert all(re.fullmatch(r"[A-Za-z]+", k) and not re.search(r"[%{}\\#&_$^~]", v["value"]) for k, v in built.items())


def test_counts_follow_the_files():
    l9, l9r, rq1, rq2 = J(L.L9), J(L.L9_RQ2), J(L.RQ1), J(L.RQ2)
    built = W.l_macros()
    n9 = 2 * 5 * len(l9["cells"]) + sum(len(v) for v in l9["brier"].values())
    n9r = 5 * sum(len(c["arms"]) for c in l9r["cells"])
    n1 = 9 * len(rq1["rows"])
    n2 = sum(4 + ("k_ahead" in x) + ("k_behind" in x) for per in rq2["tables"].values() for rows in per.values()
             for x in rows) + 3 * len(rq2["equivalence"])
    assert len(built) == n9 + n9r + n1 + n2
    assert sum(k.startswith("LNine") for k in built) == n9 + n9r
    assert sum(k.startswith("PairsRQOne") for k in built) == n1


def test_every_l9_cell_and_pair_reads_back():
    l9, rq1, rq2 = J(L.L9), J(L.RQ1), J(L.RQ2)
    model = L._tables_model()
    for c in l9["cells"]:
        for lab, tok in (("flaky_wins", "FlakyWins"), ("conflicts_left_out", "NoConflicts")):
            if c["family"] == "detection":
                b, m, s = c["key"]
                base = W.macro_name("LNine", tok, "Det", model[b], model[m], L.STAT[s][0])
            else:
                m, ref, _ = c["key"]
                base = W.macro_name("LNine", tok, "Pair", model[m], "Minus", model[ref], "Auprc")
            cell = c["labellings"][lab]
            assert TEX[base + "Verdict"] == cell["verdict"] and TEX[base + "Stable"] == ("yes" if cell["stable"] else "no")
    for x in rq1["rows"]:
        _, ds, _, m, ref, _ = x["key"]
        base = W.macro_name("PairsRQOne", L.DATASET[ds], model[m], "Minus", model[ref])
        assert TEX[base] == W.fmt(x["point"], "+3") and TEX[base + "Equivalence"] == x["equivalence"]
        assert TEX[base + "Verdict"] == x["final"]["verdict"]
    for t, per in rq2["tables"].items():
        for meth, rows in per.items():
            for x in rows:
                base = W.macro_name("PairsRQTwo", L.TABLE[t], L.METHOD[meth], W.RQ2_MODEL[x["a"]], "Minus",
                                    W.RQ2_MODEL[x["b"]])
                assert TEX[base + "Lo"] == W.fmt(x["diff"]["lo"], "+3") and TEX[base + "HolmP"] == W.fmt(x["p_holm"], "3")
    for e in rq2["equivalence"]:
        m = W.RQ2_MODEL[e["what"].split(" − ")[1]]
        base = W.macro_name("PairsRQTwoEquiv", L.METHOD[e["method"]], "FlakyLens", "Minus", m)
        assert TEX[base + "Verdict"] == e["verdict"] and TEX[base + "NinetyLo"] == W.fmt(e["ci90"][0], "+3")


def test_builders_on_hand_built_inputs():
    model = {"Length-only": "Length", "M": "Em", "R": "Ar"}
    cell = lambda v: {"point": 0.0123, "lo": -0.01, "hi": 0.03, "verdict": v, "stable": v == "level"}
    l9 = {"cells": [{"family": "detection", "key": ["Length-only", "M", "top5_per_100"],
                     "labellings": {"published": cell("ahead"), "flaky_wins": cell("level"),
                                    "conflicts_left_out": cell("ahead")}},
                    {"family": "3b", "key": ["M", "R", "auprc_fold"],
                     "labellings": {"published": cell("level"), "flaky_wins": cell("level"),
                                    "conflicts_left_out": cell("level")}}],
          "brier": {"M": {"published": 0.03, "flaky_wins": 0.02, "conflicts_left_out": 0.04}}}
    out = L.l9_macros(N, l9, model)
    assert out["LNineFlakyWinsDetLengthEmTopFive"]["value"] == "+0.0"           # per-100 statistics take one decimal
    assert out["LNineNoConflictsDetLengthEmTopFiveVerdict"]["value"] == "ahead"
    assert out["LNineFlakyWinsDetLengthEmTopFiveStable"]["value"] == "yes"
    assert out["LNineFlakyWinsPairEmMinusArAuprc"]["value"] == "+0.012"
    assert out["LNineFlakyWinsBrierEm"]["value"] == "+0.020" and len(out) == 2 * 2 * 5 + 3
    assert "LNinePublishedDetLengthEmTopFive" not in out                        # the published side is \TabBase...
    with pytest.raises(SystemExit, match="no token"):
        L.l9_macros(N, {"cells": l9["cells"][:1], "brier": {}}, {"Length-only": "Length"})
    with pytest.raises(SystemExit, match="used twice"):
        L.l9_macros(N, {"cells": l9["cells"][:1] * 2, "brier": {}}, model)
