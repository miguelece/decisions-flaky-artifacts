"""Macros for L9's three labellings and the FL release's pair tables (the project decisions of 2026-11-24: L9 "as macros beside
A25's arms"; every FL value reaches the report only as a macro). Data only for `scripts/final_numbers.py`, which calls
`l_macros(N)` with its own `fmt`, `macro_name` and `put` in `N`.

Families (numbers formatted as the tables print them; text values "ahead" / "level" / "behind", "yes" / "no",
"equivalent" / "inconclusive" / "different"):
  \\LNine<labelling>Det<baseline><model><stat>[Lo|Hi|Verdict|Stable]
        `results/label_conflicts/three_labellings.json`, detection against each length baseline, for "flaky wins" (FlakyWins) and "conflicts
        left out" (NoConflicts); the published labels are the baselines table's `\\TabBase…`.
  \\LNine<labelling>Pair<model>Minus<reference>Auprc[Lo|Hi|Verdict|Stable]
        the same file, decision models (and FlakyLens's recipe) against the specialized classifiers, FlakyWins and
        NoConflicts; the published ones are `\\PairsRQOne…`.
  \\LNine<labelling>Brier<model>          Platt Brier skill, each fold's own share; Published, FlakyWins, NoConflicts.
  \\LNine<labelling>RQTwo<model><method><OverFloor|OverLength>[Lo|Hi|Verdict|Stable]
        `results/label_conflicts/rq2_conflicts.json`, FlakeBench categorization margins at 10,000 resamples, Published and NoConflicts.
  \\PairsRQOne<dataset><model>Minus<reference>[Lo|Hi|Verdict|Stable|HolmP|Equivalence|NinetyLo|NinetyHi]
        `results/pairs/rq1.json` (decision rule).
  \\PairsRQTwo<MacroF|TopOne><method><a>Minus<b>[Lo|Hi|HolmP|KAhead|KBehind]
        `results/pairs/rq2.json` (A3's method, project-only; k counts the fine-tuned side's seeds).
  \\PairsRQTwoEquiv<method>FlakyLensMinus<model>[NinetyLo|NinetyHi|Verdict]   the same file, A23's equivalence test.
"""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
L9 = "results/label_conflicts/three_labellings.json"
L9_RQ2 = "results/label_conflicts/rq2_conflicts.json"
RQ1 = "results/pairs/rq1.json"
RQ2 = "results/pairs/rq2.json"
LABELLING = {"published": "Published", "flaky_wins": "FlakyWins", "conflicts_left_out": "NoConflicts"}
STAT = {"auprc_fold": ("Auprc", "+3"), "top1_per_100": ("TopOne", "+1"), "top5_per_100": ("TopFive", "+1"),
        "top10_per_100": ("TopTen", "+1")}
DATASET = {"flakebench": "FlakeBench", "idoft": "Idoft"}
TABLE = {"fb_macro_f1": "MacroF", "fb_top1": "TopOne"}
METHOD = {"raw": "Raw", "bcts": "BCTS", "BCTS": "BCTS"}


def _tables_model():
    spec = importlib.util.spec_from_file_location("final_numbers_tables_for_l", ROOT / "scripts" / "final_numbers_tables.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.MODEL


def _load(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def _tok(table, name, what):
    if name not in table:
        raise SystemExit(f"L macros: no token for {what} {name!r}")
    return table[name]


def _interval(N, out, base, cell, fmt, src, key, point="point", lo="lo", hi="hi"):
    """Point, Lo, Hi of a cell dict, plus Verdict and Stable when the cell carries them."""
    for suffix, k in (("", point), ("Lo", lo), ("Hi", hi)):
        N.put(out, base + suffix, {"value": N.fmt(cell[k], fmt), "source": src, "key": f"{key}/{k}", "ledger": None})
    if "verdict" in cell:
        N.put(out, base + "Verdict", {"value": cell["verdict"], "source": src, "key": f"{key}/verdict", "ledger": None})
    if "stable" in cell:
        N.put(out, base + "Stable", {"value": "yes" if cell["stable"] else "no", "source": src,
                                     "key": f"{key}/stable", "ledger": None})


def l9_macros(N, l9, model):
    out = {}
    for i, c in enumerate(l9["cells"]):
        for lab in ("flaky_wins", "conflicts_left_out"):
            cell = c["labellings"][lab]
            key = f"cells/{i}/labellings/{lab}"
            if c["family"] == "detection":
                base_name, m, stat = c["key"]
                tok, fmt = STAT[stat]
                base = N.macro_name("LNine", LABELLING[lab], "Det", _tok(model, base_name, "baseline"),
                                    _tok(model, m, "model"), tok)
            else:                                     # 3b and 3: model minus reference, fold-averaged AUPRC
                m, ref, _ = c["key"]
                base = N.macro_name("LNine", LABELLING[lab], "Pair", _tok(model, m, "model"), "Minus",
                                    _tok(model, ref, "reference"), "Auprc")
                fmt = "+3"
            _interval(N, out, base, cell, fmt, L9, key)
    for m, labs in l9["brier"].items():
        for lab, v in labs.items():
            N.put(out, N.macro_name("LNine", LABELLING[lab], "Brier", _tok(model, m, "model")),
                  {"value": N.fmt(v, "+3"), "source": L9, "key": f"brier/{m}/{lab}", "ledger": None})
    return out


def l9_rq2_macros(N, r):
    out = {}
    for i, c in enumerate(r["cells"]):
        what, _, m, meth, stat = c["key"]
        margin = "OverFloor" if stat == "margin" else "OverLength"
        for arm, cell in c["arms"].items():
            base = N.macro_name("LNine", LABELLING[arm], "RQTwo", _tok(N.RQ2_MODEL, m, "model"), METHOD[meth], margin)
            _interval(N, out, base, cell, "+3", L9_RQ2, f"cells/{i}/arms/{arm}")
    return out


def rq1_macros(N, r, model):
    out = {}
    for i, x in enumerate(r["rows"]):
        _, ds, _, m, ref, _ = x["key"]
        base = N.macro_name("PairsRQOne", DATASET[ds], _tok(model, m, "model"), "Minus", _tok(model, ref, "reference"))
        key = f"rows/{i}"
        cell = {"point": x["point"], "lo": x["new"]["lo"], "hi": x["new"]["hi"], "verdict": x["final"]["verdict"],
                "stable": x["final"]["stable"]}
        _interval(N, out, base, cell, "+3", RQ1, key)
        for suffix, value in (("HolmP", N.fmt(x["p_holm"], "3")), ("Equivalence", x["equivalence"]),
                              ("NinetyLo", N.fmt(x["ci90"][0], "+3")), ("NinetyHi", N.fmt(x["ci90"][1], "+3"))):
            N.put(out, base + suffix, {"value": value, "source": RQ1, "key": f"{key}/{suffix}", "ledger": None})
    return out


def rq2_macros(N, r):
    out = {}
    for t, per in r["tables"].items():
        for meth, rows in per.items():
            for i, x in enumerate(rows):
                base = N.macro_name("PairsRQTwo", TABLE[t], METHOD[meth], _tok(N.RQ2_MODEL, x["a"], "model"), "Minus",
                                    _tok(N.RQ2_MODEL, x["b"], "model"))
                key = f"tables/{t}/{meth}/{i}"
                _interval(N, out, base, x["diff"], "+3", RQ2, f"{key}/diff")
                N.put(out, base + "HolmP", {"value": N.fmt(x["p_holm"], "3"), "source": RQ2, "key": f"{key}/p_holm",
                                            "ledger": None})
                for suffix, k in (("KAhead", "k_ahead"), ("KBehind", "k_behind")):
                    if k in x:
                        N.put(out, base + suffix, {"value": N.fmt(x[k], "d"), "source": RQ2, "key": f"{key}/{k}",
                                                   "ledger": None})
    for i, e in enumerate(r["equivalence"]):
        m = e["what"].split(" − ")[1]
        base = N.macro_name("PairsRQTwoEquiv", METHOD[e["method"]], "FlakyLens", "Minus", _tok(N.RQ2_MODEL, m, "model"))
        for suffix, value in (("NinetyLo", N.fmt(e["ci90"][0], "+3")), ("NinetyHi", N.fmt(e["ci90"][1], "+3")),
                              ("Verdict", e["verdict"])):
            N.put(out, base + suffix, {"value": value, "source": RQ2, "key": f"equivalence/{i}/{suffix}",
                                       "ledger": None})
    return out


def l_macros(N):
    """Every macro above, merged with no name used twice."""
    model = _tables_model()
    out = {}
    for group in (l9_macros(N, _load(L9), model), l9_rq2_macros(N, _load(L9_RQ2)), rq1_macros(N, _load(RQ1), model),
                  rq2_macros(N, _load(RQ2))):
        for k, v in group.items():
            N.put(out, k, v)
    return out
