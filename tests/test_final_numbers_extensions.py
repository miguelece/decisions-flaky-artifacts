"""Macros for X1-X3 and L11 (`scripts/final_numbers_extensions.py`): the saved numbers.tex against the builders, and values read
back from each source JSON."""
import importlib.util
import json
import re
import sys
from pathlib import Path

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
XM = _load("final_numbers_extensions")
TEX = dict(re.findall(r"\\newcommand\{\\([A-Za-z]+)\}\{([^}]*)\}", W.TEX.read_text(encoding="utf-8")))
J = lambda rel: json.loads((ROOT / rel).read_text(encoding="utf-8"))


def test_saved_macros_are_the_builders():
    built = W.x_macros()
    assert built and all(TEX[k] == v["value"] for k, v in built.items())
    rec = json.loads((W.OUT / "numbers.json").read_text(encoding="utf-8"))
    assert rec["counts"]["x"] == len(built)


def test_values_read_back():
    x1, x2, x3, l11 = J(XM.X1), J(XM.X2), J(XM.X3), J(XM.L11)
    assert TEX["ATwentyFiveSetOdOrId"] == str(l11["od_or_id"])
    assert TEX["ATwentyFiveSetAcceptedFix"] == str(l11["accepted_fix"])
    assert TEX["ATwentyFiveSetBothLabelOdPairs"] == str(l11["pairs_od"])
    c = x1["values"]["published"]["Kev-4B (six-way head)"]["recall5"]["mapped cue"]
    assert TEX["XOneRecallMappedCueKev"] == f"{c['point']:.2f}" and TEX["XOneRecallMappedCueKevLo"] == f"{c['lo']:.2f}"
    g = x1["gaps"]["mapped cue − nothing visible"]
    assert TEX["XOneGapMappedCueMinusNothingVisibleCounts"] == ("yes" if g["counts"] else "no")
    v = x1["values"]["published"]["Kev-4B (six-way head)"]["gap5"]["mapped cue − nothing visible"]
    assert TEX["XOneGapMappedCueMinusNothingVisiblePublishedKev"] == f"{v['point']:+.2f}"
    j = next(c for c in x2["cells"] if (c["model"], c["metric"], c["arm"], c["category"]) == ("jev", "p_label", "unread", None))
    base = "XTwoJevPLabelUnreadAll"
    assert (TEX[base + "Cue"], TEX[base + "Control"]) == (f"{j['means']['cue']:.3f}", f"{j['means']['control']:.3f}")
    assert TEX[base + "Diff"] == f"{j['point']:+.3f}" and TEX[base + "Verdict"] == j["verdict"]
    y = next(c for c in x3["cells"] if (c["model"], c["method"], c["metric"]) == ("jev", "raw", "macro_f1"))
    assert TEX["XThreeJevRawMacroFDiff"] == f"{y['point']:+.3f}" and TEX["XThreePredictionJev"] == x3["prediction"]["jev"]
