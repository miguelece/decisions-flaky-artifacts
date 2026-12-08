"""Macros for X1-X3 and L11 (results/extensions/PREREG.md; the project decisions of 2026-12-04: "Every new number gets a macro").
Data only for `scripts/final_numbers.py`, which calls `x_macros(N)` with its own `fmt`, `macro_name` and `put` in `N`.

Families (macro names hold letters only, so X1 is `XOne`):
  \\ATwentyFiveSetOdOrId, \\ATwentyFiveSetAcceptedFix, \\ATwentyFiveSetBothLabelOdPairs       L11
  \\XOneSize<labelling><subgroup>                       flaky tests per subgroup
  \\XOneRecall<subgroup><model>[Lo|Hi]                  recall at the top 5%, published labels
  \\XOneGap<subgroup>Minus<subgroup><labelling><model>[Lo|Hi|HolmP]     a gap in recall (no HolmP for length-only)
  \\XOneGap<subgroup>Minus<subgroup>Counts              yes / no, the pre-registered rule
  \\XOneGap<subgroup>Minus<subgroup>Ok<labelling>       yes / no, the rule's part for one labelling
  \\XTwoKept, \\XTwoSampled, \\XTwoUnread, \\XTwoPredictionHolds
  \\XTwo<model><PLabel|TopOne><Unread|All><category|All>[Original|Cue|Control|Lo|Hi|HolmP|Verdict]
  \\XThree<model><Raw|BCTS><MacroF|TopOne>[Names|Definitions|Lo|Hi|HolmP|Verdict]   names-only minus definitions
  \\XThreePrediction<model>
  \\XThreeRepeat<model><MacroF|TopOne>[First|Again|Diff|DiffLo|DiffHi]   the with-definitions question asked twice
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
X1 = "results/extensions/subgroup_detection.json"
X2 = "results/extensions/cue_deletion.json"
X3 = "results/extensions/names_only.json"
L11 = "results/label_noise/idoft_record.json"
MODEL = {"Kev-4B (six-way head)": "Kev", "Jev (six-way P(flaky))": "Jev", "Clef (six-way P(flaky))": "Clef",
         "Clef-flash (six-way P(flaky))": "ClefFlash", "Length-only": "Length"}
HOSTED = {"jev": "Jev", "clef-flash": "ClefFlash", "clef": "Clef"}
LABELLING = {"published": "Published", "flaky_wins": "FlakyWins", "conflicts_left_out": "NoConflicts"}
METRIC = {"macro_f1": "MacroF", "top1": "TopOne", "p_label": "PLabel"}
METHOD = {"raw": "Raw", "bcts": "BCTS"}


def _load(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


class Put:
    """Formats and registers one value under a name, with its source and key."""

    def __init__(self, N, src):
        self.N, self.src, self.out = N, src, {}

    def __call__(self, parts, value, fmt, key):
        text = value if fmt is None else self.N.fmt(value, fmt)
        self.N.put(self.out, self.N.macro_name(*parts),
                   {"value": text, "source": self.src, "key": key, "ledger": None})


def yes(b):
    return "yes" if b else "no"


def l11_macros(N, r):
    p = Put(N, L11)
    for name, k in (("OdOrId", "od_or_id"), ("AcceptedFix", "accepted_fix"), ("BothLabelOdPairs", "pairs_od")):
        p(("A25", "Set", name), r[k], "d", k)
    return p.out


def x1_macros(N, r):
    p = Put(N, X1)
    for lab, tok in LABELLING.items():
        for s, n in r["sizes"][lab].items():
            p(("X1", "Size", tok, s), n, "d", f"sizes/{lab}/{s}")
    for m, tok in MODEL.items():
        for s, c in r["values"]["published"][m]["recall5"].items():
            key = f"values/published/{m}/recall5/{s}"
            for suf, k in (("", "point"), ("Lo", "lo"), ("Hi", "hi")):
                p(("X1", "Recall", s, tok, suf), c[k], "2", f"{key}/{k}")
    for g, x in r["gaps"].items():
        a, b = g.split(" − ")
        gap = ("X1", "Gap", a, "Minus", b)
        for lab, ltok in LABELLING.items():
            for m, tok in MODEL.items():
                c = r["values"][lab][m]["gap5"][g]
                key = f"values/{lab}/{m}/gap5/{g}"
                for suf, k in (("", "point"), ("Lo", "lo"), ("Hi", "hi")):
                    p((*gap, ltok, tok, suf), c[k], "+2", f"{key}/{k}")
                if c["p_holm"] is not None:
                    p((*gap, ltok, tok, "HolmP"), c["p_holm"], "3", f"{key}/p_holm")
            p((*gap, "Ok", ltok), yes(x["per_labelling"][lab]["ok"]), None, f"gaps/{g}/per_labelling/{lab}/ok")
        p((*gap, "Counts"), yes(x["counts"]), None, f"gaps/{g}/counts")
    return p.out


def x2_macros(N, r):
    p = Put(N, X2)
    for tok, k in (("Sampled", "sampled"), ("Kept", "kept"), ("Unread", "unread")):
        p(("X2", tok), r[k], "d", k)
    p(("X2", "PredictionHolds"), yes(r["prediction_holds"]), None, "prediction_holds")
    for i, c in enumerate(r["cells"]):
        base = ("X2", HOSTED[c["model"]], METRIC[c["metric"]], {"unread": "Unread", "all": "All"}[c["arm"]],
                "All" if c["category"] is None else c["category"])
        key = f"cells/{i}"
        for tok, k in (("Original", "original"), ("Cue", "cue"), ("Control", "control")):
            p((*base, tok), c["means"][k], "3", f"{key}/means/{k}")
        for suf, k in (("", "point"), ("Lo", "lo"), ("Hi", "hi")):
            p((*base, "Diff", suf), c[k], "+3", f"{key}/{k}")
        if c["p_holm"] is not None:
            p((*base, "HolmP"), c["p_holm"], "3", f"{key}/p_holm")
            p((*base, "Verdict"), c["verdict"], None, f"{key}/verdict")
        p((*base, "N"), c["n"], "d", f"{key}/n")
    return p.out


def x3_macros(N, r):
    p = Put(N, X3)
    for m, v in r["prediction"].items():
        p(("X3", "Prediction", HOSTED[m]), v, None, f"prediction/{m}")
    for i, c in enumerate(r["cells"]):
        base = ("X3", HOSTED[c["model"]], METHOD[c["method"]], METRIC[c["metric"]])
        key = f"cells/{i}"
        p((*base, "Names"), c["names"], "3", f"{key}/names")
        p((*base, "Definitions"), c["definitions"], "3", f"{key}/definitions")
        for suf, k in (("", "point"), ("Lo", "lo"), ("Hi", "hi")):
            p((*base, "Diff", suf), c[k], "+3", f"{key}/{k}")
        p((*base, "HolmP"), c["p_holm"], "3", f"{key}/p_holm")
        p((*base, "Verdict"), c["verdict"], None, f"{key}/verdict")
    for i, c in enumerate(r["repeat"]):
        base, key = ("X3", "Repeat", HOSTED[c["model"]], METRIC[c["metric"]]), f"repeat/{i}"
        p((*base, "First"), c["first"], "3", f"{key}/first")
        p((*base, "Again"), c["again"], "3", f"{key}/again")
        for suf, k in (("", "point"), ("Lo", "lo"), ("Hi", "hi")):
            p((*base, "Diff", suf), c[k], "+3", f"{key}/{k}")
    return p.out


def x_macros(N):
    """Every macro above, merged with no name used twice."""
    out = {}
    for group in (l11_macros(N, _load(L11)), x1_macros(N, _load(X1)), x2_macros(N, _load(X2)),
                  x3_macros(N, _load(X3))):
        for k, v in group.items():
            N.put(out, k, v)
    return out
