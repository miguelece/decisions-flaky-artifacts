"""Write-up W (step 1): `results/final/numbers.tex`, one LaTeX macro per number the final report cites.

Project decision 2026-11-11 ("Ledger + new results"): the macros are
* every number in N1's ledger (`results/final/ledger.csv`), at its recomputed (corrected) value. A value with several
  numbers is split: "a / b" and "a; b" and "a vs b" into A and B, "lo–hi" into Lo and Hi, "a → b" into From and To,
  "p [lo, hi]" into the point, Lo and Hi. Claims without a number (prose verdicts) get no macro and are listed;
* C1's differences (each row and arm: refitted baseline, combined, difference with its interval);
* C2's cue validation (each mapped pair and arm: precision, recall, precision minus label share, with intervals);
* PR's macros, as `practicality.json` holds them;
* H's public mutation score, as `results/mutation_public/summary.json` holds its macros;
* A-task headline figures (W step 2; project decision 2026-11-11, "Full list"): the figures each A task's log entry states as its
  results, as listed in `scripts/final_numbers_tasks.py`. Each is read from the task's saved JSON at a named key, or is a
  declared count, sum, minimum or maximum over named keys (project decision: "Compute in final_numbers"); a key that runs through
  a list position is pinned to the row's own id, and the script stops if the row moved. Figures with no JSON source
  get no macro and are listed in `numbers.json` (project decision: "List them, no macro");
* RQ2 across FlakeBench and ReproFlake (W step 3, `results/final/w/rq2/rq2.json`; project decision 2026-11-11, "Add them
  first"): each cell's point, interval ends and k/3, the transfer rows, the overlap sensitivity, each dataset's drawn
  floor (macro-F1 minus the margin, the same in every row) and the limits recounted on the frozen set;
* Brier skill under A17's rule (W step 5; project decision 2026-11-11, "recompute under the rule"): every binary Brier skill
  figure above that was scored against the pooled share takes its value from `results/final/brier_rule.json`
  (`scripts/final_brier_rule.py`), with the pooled value kept beside it in `numbers.json`;
* every printed cell of the final table set (`results/final/tables/tables.json`; project decision 2026-11-13, "Add the missing
  macros"): point, interval ends, SD, seeds above / below zero, dropped resamples and the verdict word, parsed by
  `scripts/final_numbers_tables.py` and copied as the table prints them. These are the final values: where an
  A-task macro holds the same quantity on the preliminary analysis's project-only interval, the table's macro is the one to cite.
It reads only saved outputs. Values are copied as their source formats them (the ledger's recomputed text, PR's
macro strings) or formatted here (C1 three decimals with a sign, C2 two decimals); a percent sign is dropped and the
Unicode minus becomes "-". Macro names are letters only (digits spelled out).

    python scripts/final_numbers.py      # -> results/final/numbers.tex, results/final/numbers.json
"""
import csv
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

TEX = ROOT / "results" / "final" / "numbers.tex"
OUT = ROOT / "results" / "final"
LEDGER = ROOT / "results" / "final" / "ledger.csv"
C1_JSON = ROOT / "results" / "combined_baseline" / "combined_baseline.json"
C2_JSON = ROOT / "results" / "cue_validation" / "cue_validation.json"
PR_JSON = ROOT / "results" / "practicality" / "practicality.json"
H_JSON = ROOT / "results" / "mutation_public" / "summary.json"
A_SPEC = ROOT / "scripts" / "final_numbers_tasks.py"
BARRED = ("issue", "T4", "A22",
          "review", "Review", "P6", "lesson", "Lesson", "pass_")
MODEL = {"Kev-4B (binary head)": "KevBinary", "Kev-4B (six-way head)": "KevSixWay", "CodeBERT CE": "CodeBERT",
         "Jev": "Jev", "Clef": "Clef", "Clef-flash": "ClefFlash"}
CUE = {"sleep or wait": "Sleep", "clock or date": "Clock", "hash-based or unordered iteration": "Hash",
       "threads": "Threads"}
C1_ARMS = {"primary": "", "relabelled": "Relabelled"}
C2_ARMS = {"unread": "", "all": "All"}

# ---------------------------------------------------------------- names

_ONES = ["Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten", "Eleven", "Twelve",
         "Thirteen", "Fourteen", "Fifteen", "Sixteen", "Seventeen", "Eighteen", "Nineteen"]
_TENS = ["", "", "Twenty", "Thirty", "Forty", "Fifty", "Sixty", "Seventy", "Eighty", "Ninety"]


def words(n):
    """0..99 in words, capitalised and joined ("SeventyEight")."""
    n = int(n)
    if not 0 <= n < 100:
        raise ValueError(n)
    return _ONES[n] if n < 20 else _TENS[n // 10] + (_ONES[n % 10] if n % 10 else "")


def macro_name(*parts):
    """Letters only: each run of digits spelled out, each run of letters capitalised ("5L" -> "FiveL", "1a" ->
    "OneA"), everything else dropped."""
    return "".join(words(t) if t.isdigit() else t[:1].upper() + t[1:]
                   for p in parts for t in re.findall(r"\d+|[A-Za-z]+", str(p)))


def put(out, name, entry):
    if name in out:
        raise SystemExit(f"macro name used twice: {name}")
    out[name] = entry


def ledger_name(claim_id):
    return macro_name("Ledger", *claim_id.split("-"))


# ---------------------------------------------------------------- the ledger's values

NUM = r"[+\-−]?\d[\d,]*(?:\.\d+)?%?"
SUFFIX = re.compile(r"\s+(per 100|tests)$")
SIMPLE = [(re.compile(rf"^({NUM})$"), ("",)),
          (re.compile(rf"^({NUM}) \[({NUM}), ({NUM})\]$"), ("", "Lo", "Hi")),
          (re.compile(rf"^({NUM})–({NUM})$"), ("Lo", "Hi")),
          (re.compile(rf"^({NUM}) → ({NUM})$"), ("From", "To"))]
SPLIT = ("; ", " vs ", " / ")


def clean(v):
    return v.replace("−", "-").rstrip("%")


def parse_simple(text):
    text = SUFFIX.sub("", text.strip())
    for rx, labels in SIMPLE:
        m = rx.match(text)
        if m:
            return [(lab, clean(g)) for lab, g in zip(labels, m.groups())]
    return None


def parse_value(text):
    """[(suffix, value)] for a ledger value, or None when it holds no clean number."""
    got = parse_simple(text)
    if got is not None:
        return got
    for sep in SPLIT:
        parts = text.split(sep)
        if len(parts) > 1:
            each = [parse_simple(p) for p in parts]
            if all(e is not None for e in each):
                return [(chr(ord("A") + i) + lab, v) for i, e in enumerate(each) for lab, v in e]
    return None


LEAD = re.compile(rf"^({NUM})(?:×)?(?=$|[ (])")


def parse_lead(text):
    """Fallback: the number each "; "-separated part starts with ("0.030 (per seed ...)", "4.1× (binary, pooled)");
    None unless every part starts with one."""
    parts = text.split("; ")
    leads = [LEAD.match(p.strip()) for p in parts]
    if not all(leads):
        return None
    if len(parts) == 1:
        return [("", clean(leads[0].group(1)))]
    return [(chr(ord("A") + i), clean(m.group(1))) for i, m in enumerate(leads)]


# Ledger claims whose recomputed text lists several labelled numbers: each read from the claim's own source.
# (claim id, suffix, file, key, decimals)
EXTRA = [
    ("P-A-1", "PooledBinary", "results/usefulness/usefulness.json", "detection/flakebench/models/Kev-4B (binary head)/auprc/point", 3),
    ("P-A-1", "PooledSixWay", "results/usefulness/usefulness.json", "detection/flakebench/models/Kev-4B (six-way head)/auprc/point", 3),
    ("P-A-1", "FoldBinary", "results/fold_detection/fold_detection.json", "flakebench/models/Kev-4B (binary head)/values/auprc_fold/point", 3),
    ("P-A-1", "FoldSixWay", "results/fold_detection/fold_detection.json", "flakebench/models/Kev-4B (six-way head)/values/auprc_fold/point", 3),
    ("P-R-15", "Short", "results/laya_context_length/context.json", "lengths/512/over_seeds/auprc/mean", 3),     # 512 tokens
    ("P-R-15", "Long", "results/laya_context_length/context.json", "lengths/8192/over_seeds/auprc/mean", 3),     # 8,192 tokens
]


def segments(keys):
    """A key path as its segments: a "/"-joined string, or a list when a segment itself contains "/"."""
    return keys.split("/") if isinstance(keys, str) else list(keys)


def step(o, k):
    return o[int(k)] if isinstance(o, list) else o[k]


_JSON = {}


def load_json(path):
    if path not in _JSON:
        _JSON[path] = json.loads((ROOT / path).read_text(encoding="utf-8"))
    return _JSON[path]


def get(path, keys):
    o = load_json(path)
    for k in segments(keys):
        o = step(o, k)
    return o


def ledger_macros(rows):
    """({name: entry}, [claim ids without a macro]) from the ledger's rows, the leading-number rule and EXTRA."""
    out, skipped = {}, []
    extra_ids = {e[0] for e in EXTRA}
    for r in rows:
        cid = r["claim_id"]
        if cid in extra_ids:
            continue
        if r["match"] == "unchecked" or not r["recomputed"]:
            skipped.append(cid)
            continue
        parts, rule = parse_value(r["recomputed"]), "value"
        if parts is None:
            parts, rule = parse_lead(r["recomputed"]), "leading number"
        if parts is None:
            skipped.append(cid)
            continue
        for suffix, v in parts:
            put(out, ledger_name(cid) + suffix, {"value": v, "source": "results/final/ledger.csv",
                                                 "key": f"{cid}/recomputed", "ledger": cid, "rule": rule})
    for cid, suffix, path, key, nd in EXTRA:
        put(out, ledger_name(cid) + suffix, {"value": f"{get(path, key):.{nd}f}", "source": path, "key": key,
                                             "ledger": cid, "rule": "source"})
    return out, skipped


# ---------------------------------------------------------------- C1, C2, PR

def signed(x, nd=3):
    return f"{x:+.{nd}f}"


def c1_macros(c1):
    out = {}
    for arm, tag in C1_ARMS.items():
        for i, row in enumerate(c1["arms"][arm]["rows"]):
            base = macro_name("COne", MODEL[row["model"]], tag)
            key = f"arms/{arm}/rows/{i}"
            vals = {"Diff": signed(row["diff"]["point"]), "DiffLo": signed(row["diff"]["lo"]),
                    "DiffHi": signed(row["diff"]["hi"]), "Combined": f"{row['combined']:.3f}",
                    "Baseline": f"{row['refitted_baseline']:.3f}"}
            for suffix, v in vals.items():
                out[base + suffix] = {"value": v, "source": "results/combined_baseline/combined_baseline.json", "key": key, "ledger": None}
    return out


def c2_macros(c2):
    out = {}
    for arm, tag in C2_ARMS.items():
        a = c2["arms"][arm]
        out[macro_name("CTwo", tag, "Tests")] = {"value": str(a["n"]), "source": "results/cue_validation/cue_validation.json",
                                                 "key": f"arms/{arm}/n", "ledger": None}
        for cue, short in CUE.items():
            for stat, sname in (("precision", "Precision"), ("recall", "Recall"),
                                ("precision_minus_share", "OverShare")):
                s = a["stats"][f"{cue}|{stat}"]
                fmt = (lambda x: f"{x:+.2f}") if stat == "precision_minus_share" else (lambda x: f"{x:.2f}")
                for suffix, f in (("", "point"), ("Lo", "lo"), ("Hi", "hi")):
                    out[macro_name("CTwo", short, sname, tag, suffix)] = {
                        "value": fmt(s[f]), "source": "results/cue_validation/cue_validation.json",
                        "key": f"arms/{arm}/stats/{cue}|{stat}/{f}", "ledger": None}
    return out


def pr_macros(pr):
    return {k: {"value": v, "source": "results/practicality/practicality.json", "key": f"macros/{k}", "ledger": None}
            for k, v in pr["macros"].items()}


def h_macros(h):
    """H's public mutation score (scripts/mutation_public.py)."""
    return {k: {"value": v, "source": "results/mutation_public/summary.json", "key": f"macros/{k}", "ledger": None}
            for k, v in h["macros"].items()}


# ---------------------------------------------------------------- A tasks

def fmt(x, f):
    """Format a number as its log entry writes it. f: "3" three decimals; "+3" signed; "%1" times 100, one decimal;
    "+%1"; "d" an integer with thousands commas; "<3" an upper bound (the value must be below 0.001; written
    "0.001")."""
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise SystemExit(f"not a number: {x!r}")
    if f == "d":
        if x != int(x):
            raise SystemExit(f"not an integer: {x!r}")
        return f"{int(x):,}"
    if f.startswith("<"):
        nd = int(f[1:])
        bound = 10.0 ** -nd
        if not x < bound:
            raise SystemExit(f"{x!r} is not below {bound}")
        return f"{bound:.{nd}f}"
    sign, f = f.startswith("+"), f.lstrip("+")
    pct, f = f.startswith("%"), f.lstrip("%")
    v = x * 100 if pct else x
    return f"{v:+.{int(f)}f}" if sign else f"{v:.{int(f)}f}"


def matches(o, want):
    return isinstance(o, dict) and all(o.get(k) in (w if isinstance(w, tuple) else (w,)) for k, w in want.items())


def walk(o, segs, loose=False):
    """Every value a pattern reaches. A segment "*" takes every key or index; a tuple takes the keys it lists; a dict
    takes the items (of a list or dict) whose fields hold the given values (a tuple: any of them). Below a "*" or a
    filter, an item without the rest of the path is skipped; elsewhere a missing key stops the script."""
    if not segs:
        yield o
        return
    k, rest = segs[0], segs[1:]
    if k == "*" or isinstance(k, dict):
        items = list(enumerate(o)) if isinstance(o, list) else list(o.items())
        for _, child in items:
            if k == "*" or matches(child, k):
                yield from walk(child, rest, True)
        return
    for kk in (k if isinstance(k, tuple) else (k,)):
        try:
            child = step(o, kk)
        except (KeyError, IndexError, TypeError, ValueError):
            if loose:
                continue
            raise SystemExit(f"missing key {kk!r}")
        yield from walk(child, rest, loose)


def aggregate(rule, vals):
    """sum, min, max, maxabs (largest absolute value), len (length of the one object reached), count (how many are
    true), count_false, count_ne:a:b (how many dicts have field a different from field b)."""
    if rule == "len":
        if len(vals) != 1:
            raise SystemExit(f"len needs one object, got {len(vals)}")
        return len(vals[0])
    if rule == "count":
        return sum(1 for v in vals if v)
    if rule == "count_false":
        return sum(1 for v in vals if not v)
    if rule.startswith("count_ne:"):
        _, a, b = rule.split(":")
        return sum(1 for v in vals if v[a] != v[b])
    f = {"sum": sum, "min": min, "max": max, "maxabs": lambda xs: max(abs(x) for x in xs)}[rule]
    return f(vals)


def key_text(keys):
    if isinstance(keys, str):
        return keys
    return [list(k) if isinstance(k, tuple) else k for k in keys]


def a_macros(spec):
    """{name: entry} for the A-task headline figures in `spec` (final_numbers_tasks.SPEC)."""
    out = {}
    for e in spec:
        name = macro_name(e["task"][0], e["task"][1:], e["name"])     # "A6" -> \ASix..., "L5" -> \LFive...
        for k, want in (e.get("pin") or {}).items():
            got = get(e["file"], k)
            if got != want:
                raise SystemExit(f"{name}: the row moved ({k} is {got!r}, not {want!r})")
        if "rule" in e:
            vals = list(walk(load_json(e["file"]), segments(e["key"])))
            if len(vals) != e["n"]:
                raise SystemExit(f"{name}: the pattern reached {len(vals)} values, not {e['n']}")
            x, rule = aggregate(e["rule"], vals), e["rule"]
        else:
            x, rule = get(e["file"], e["key"]), "source"
        put(out, name, {"value": fmt(x, e["fmt"]), "source": e["file"], "key": key_text(e["key"]), "ledger": None,
                        "rule": rule, "task": e["task"]})
    return out


def load_spec(path=A_SPEC):
    spec = importlib.util.spec_from_file_location("final_numbers_tasks", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["final_numbers_tasks"] = mod
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- RQ2 (W step 3)

RQ2_JSON = ROOT / "results" / "final" / "w" / "rq2" / "rq2.json"
RQ2_SRC = "results/final/w/rq2/rq2.json"
RQ2_MODEL = {"CodeBERT CE": "CodeBERT", "FlakyLens focal": "FlakyLens", "RLCD Laya-512": "LayaRLCD",
             "CE-only Laya-512": "LayaCE", "Kev-4B": "Kev", "Clef": "Clef", "Clef-flash": "ClefFlash", "Jev": "Jev",
             "Length-only": "Length"}
RQ2_METHOD = {"raw": "Raw", "bcts": "BCTS"}
RQ2_DATASET = {"flakebench": "FlakeBench", "idodtd": "IDODTD", "four_way": "FourWay"}
RQ2_TABLE_STAT = {"macro_f1": "", "minus_floor": "OverFloor", "minus_length": "OverLength"}
RQ2_FROM = {"flakebench": "FromFlakeBench", "reproflake": "FromReproFlake"}
RQ2_TRANSFER_STAT = {"transfer_minus_floor": "OverFloor", "transfer_minus_in_dataset": "OverInDataset"}


def rq2_lookup(table, k):
    if k not in table:
        raise SystemExit(f"RQ2: no macro name for {k!r}")
    return table[k]


def rq2_cell(out, base, key, c, signed_value):
    """A cell's point, interval ends and (fine-tuned models) k/3; None (no such cell) gives no macro."""
    if c is None:
        return
    f = "+3" if signed_value else "3"
    for suffix, part in (("", "point"), ("Lo", "lo"), ("Hi", "hi")):
        put(out, base + suffix, {"value": fmt(c[part], f), "source": RQ2_SRC, "key": f"{key}/{part}",
                                 "ledger": None, "rule": "source"})
    if c.get("k") is not None:
        put(out, base + "K", {"value": fmt(c["k"], "d"), "source": RQ2_SRC, "key": f"{key}/k", "ledger": None,
                              "rule": "source"})


def rq2_floors(table, tol=1e-9):
    """Each dataset's drawn floor, as macro-F1 minus the margin over the floor; every row must give the same one."""
    got = {}
    for row in table:
        for ds in RQ2_DATASET:
            d = row.get(ds)
            if d is None or d.get("macro_f1") is None or d.get("minus_floor") is None:
                continue
            got.setdefault(ds, []).append(d["macro_f1"]["point"] - d["minus_floor"]["point"])
    for ds, xs in got.items():
        if max(xs) - min(xs) > tol:
            raise SystemExit(f"RQ2: the {ds} floor differs across rows ({min(xs)} to {max(xs)})")
    return {ds: xs[0] for ds, xs in got.items()}


def rq2_macros(rq2):
    """{name: entry} for W step 3's RQ2 table, transfer rows, overlap sensitivity, floors and recounted limits.
    Names: RQTwo + model + method + dataset + statistic + Lo/Hi/K (k/3, seeds above zero)."""
    out = {}
    for i, row in enumerate(rq2["table"]):
        m, meth = rq2_lookup(RQ2_MODEL, row["model"]), rq2_lookup(RQ2_METHOD, row["method"])
        for ds, dname in RQ2_DATASET.items():
            for stat, sname in RQ2_TABLE_STAT.items():
                c = (row.get(ds) or {}).get(stat)
                rq2_cell(out, macro_name("RQTwo", m, meth, dname, sname), f"table/{i}/{ds}/{stat}", c,
                         stat != "macro_f1")
    for ds, x in rq2_floors(rq2["table"]).items():
        put(out, macro_name("RQTwoFloor", RQ2_DATASET[ds]), {"value": fmt(x, "3"), "source": RQ2_SRC,
                                                             "key": f"table/*/{ds}/macro_f1 - minus_floor",
                                                             "ledger": None, "rule": "difference"})
    for i, t in enumerate(rq2["transfer"]):
        base = macro_name("RQTwoTransfer", rq2_lookup(RQ2_FROM, t["from"]), rq2_lookup(RQ2_MODEL, t["model"]),
                          rq2_lookup(RQ2_METHOD, t["method"]))
        for field, suffix in (("transfer", ""), ("in_dataset", "InDataset"), ("floor", "Floor")):
            if t.get(field) is not None:
                put(out, base + suffix, {"value": fmt(t[field], "3"), "source": RQ2_SRC,
                                         "key": f"transfer/{i}/{field}", "ledger": None, "rule": "source"})
        for stat, sname in RQ2_TRANSFER_STAT.items():
            rq2_cell(out, base + sname, f"transfer/{i}/{stat}", t.get(stat), True)
    for d in RQ2_FROM:
        ns = {t["n"] for t in rq2["transfer"] if t["from"] == d}
        if len(ns) != 1:
            raise SystemExit(f"RQ2: transfer from {d} has test counts {sorted(ns)}")
        put(out, macro_name("RQTwoTransfer", RQ2_FROM[d], "Tests"),
            {"value": fmt(ns.pop(), "d"), "source": RQ2_SRC, "key": f"transfer/*/n (from {d})", "ledger": None,
             "rule": "source"})
    for i, row in enumerate(rq2["sensitivity"]):
        base = macro_name("RQTwoWithoutOverlap", rq2_lookup(RQ2_MODEL, row["model"]),
                          rq2_lookup(RQ2_METHOD, row["method"]))
        for stat, sname in (("minus_floor", "OverFloor"), ("minus_length", "OverLength")):
            rq2_cell(out, base + sname, f"sensitivity/{i}/{stat}", row.get(stat), True)
    lim = rq2["limits"]
    for name, key, f in (("Tests", "tests", "d"),
                         ("Repositories", "single_category/repositories", "d"),
                         ("RepositoriesOneCategory", "single_category/one", "d"),
                         ("NIOTopProject", "nio/count", "d"), ("NIOTests", "nio/of", "d"),
                         ("NIOTopProjectShare", "nio/share", "%0"),
                         ("ODTopProject", "od/count", "d"), ("ODTests", "od/of", "d"),
                         ("ODTopProjectShare", "od/share", "%0"),
                         ("TDTests", "td/tests", "d"), ("TDJira", "td/sources/Jira", "d"),
                         ("OverlapTests", "overlap/in_frozen", "d"), ("WithoutOverlapTests", "overlap/kept_without", "d")):
        x = lim
        for k in key.split("/"):
            x = x[k]
        put(out, macro_name("RQTwoLimit", name), {"value": fmt(x, f), "source": RQ2_SRC, "key": f"limits/{key}",
                                                  "ledger": None, "rule": "source"})
    for name, x, key in (("Computed", rq2["resamples"]["computed"], "resamples/computed"),
                         ("AFifteen", rq2["resamples"]["a15"]["categories"], "resamples/a15/categories")):
        put(out, macro_name("RQTwoResamples", name), {"value": fmt(x, "d"), "source": RQ2_SRC, "key": key,
                                                      "ledger": None, "rule": "source"})
    return out


# ---------------------------------------------------------------- Brier skill under the rule (W step 5)

BRIER_RULE_JSON = ROOT / "results" / "final" / "brier_rule.json"
BRIER_RULE_SRC = "results/final/brier_rule.json"


def brier_rule(macros, rule):
    """Every binary Brier skill figure cited against the pooled share takes its value under A17's rule (each test
    fold's own share; `scripts/final_brier_rule.py`; project decision 2026-11-11), keeping the pooled value beside it."""
    out = dict(macros)
    for name, r in rule["macros"].items():
        if name not in out:
            raise SystemExit(f"Brier rule: no macro {name}")
        e = out[name]
        out[name] = {**e, "value": fmt(r["rule"], r["fmt"]), "source": BRIER_RULE_SRC, "key": f"macros/{name}/rule",
                     "pooled_share": {"value": e["value"], "source": e["source"], "key": e["key"]},
                     "brier_reference": "each test fold's own share (A17's rule)"}
    return out


# ---------------------------------------------------------------- output

def tex(macros):
    L = ["% numbers.tex: one macro per number the final report cites (scripts/final_numbers.py). Do not edit by hand.",
         "% Each macro's source file and key is in results/final/numbers.json."]
    for name, e in macros.items():
        L.append(f"\\newcommand{{\\{name}}}{{{e['value']}}}")
    return "\n".join(L) + "\n"


def check(macros):
    """Names letters only and unique by construction (dict); values free of TeX-active characters."""
    bad = [n for n in macros if not re.fullmatch(r"[A-Za-z]+", n)]
    bad += [n for n, e in macros.items() if re.search(r"[%{}\\#&_$^~]", e["value"])]
    return bad


def barred_words(text):
    return [w for w in BARRED if w in text]


def merge(*groups):
    out = {}
    for g in groups:
        clash = set(out) & set(g)
        if clash:
            raise SystemExit(f"macro names used twice: {sorted(clash)}")
        out.update(g)
    return out


# ---------------------------------------------------------------- the final tables' cells (project decision, 2026-11-13)

TABLES_JSON = ROOT / "results" / "final" / "tables" / "tables.json"
TABLES_SPEC = ROOT / "scripts" / "final_numbers_tables.py"


def load_tables_spec(path=TABLES_SPEC):
    spec = importlib.util.spec_from_file_location("final_numbers_tables", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def tables_macros(tables, spec=None):
    """Every printed cell of the final table set (`scripts/final_numbers_tables.py`), as the table prints it."""
    spec = spec or load_tables_spec()
    entry = lambda value, key: {"value": value, "source": spec.SRC, "key": key, "ledger": None, "rule": "source"}
    return spec.table_macros(tables, macro_name, entry)


# ---------------------------------------------------------------- task reports' own tables (project decision, 2026-11-13)

REPORTS_SPEC = ROOT / "scripts" / "final_numbers_preliminary.py"


def reports_macros(spec=None, root=ROOT):
    """Every listed column of the task reports' tables (`scripts/final_numbers_preliminary.py`), as each report prints
    it; preliminary outputs carry a `rule_note` saying they are not under the decision rule."""
    spec = spec or load_tables_spec(REPORTS_SPEC)

    def entry(value, source, key, note):
        e = {"value": value, "source": source, "key": key, "ledger": None, "rule": "source"}
        if note:
            e["rule_note"] = note
        return e
    return spec.report_macros(lambda p: (root / p).read_text(encoding="utf-8"), macro_name, entry)


L_SPEC = ROOT / "scripts" / "final_numbers_conflicts.py"


def l_macros(path=L_SPEC):
    """L9's three labellings and the FL release's pair tables (`scripts/final_numbers_conflicts.py`), built with this
    module's own formatter and names."""
    import types
    spec = importlib.util.spec_from_file_location("final_numbers_conflicts", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.l_macros(types.SimpleNamespace(fmt=fmt, macro_name=macro_name, put=put, RQ2_MODEL=RQ2_MODEL))


X_SPEC = ROOT / "scripts" / "final_numbers_extensions.py"


def x_macros(path=X_SPEC):
    """X1-X3 and L11 (`scripts/final_numbers_extensions.py`), built with this module's own formatter and names."""
    import types
    spec = importlib.util.spec_from_file_location("final_numbers_extensions", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.x_macros(types.SimpleNamespace(fmt=fmt, macro_name=macro_name, put=put))


def main(tex_path=TEX, out=OUT):
    with open(LEDGER, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    ledger, skipped = ledger_macros(rows)
    load = lambda p: json.loads(p.read_text(encoding="utf-8"))
    a_spec = load_spec()
    a = a_macros(a_spec.SPEC)
    rq2 = rq2_macros(load(RQ2_JSON))
    h = h_macros(load(H_JSON))
    tab = tables_macros(load(TABLES_JSON))
    rep = reports_macros()
    lm = l_macros()
    xm = x_macros()
    macros = merge(ledger, c1_macros(load(C1_JSON)), c2_macros(load(C2_JSON)), pr_macros(load(PR_JSON)), h, a, rq2,
                   tab, rep, lm, xm)
    macros = brier_rule(macros, load(BRIER_RULE_JSON))
    bad = check(macros)
    if bad:
        raise SystemExit(f"bad macros: {bad}")
    text = tex(macros)
    record = {"macros": macros, "ledger_without_macro": skipped, "a_without_source": a_spec.NO_SOURCE,
              "counts": {"ledger": len(ledger), "a": len(a), "rq2": len(rq2), "h": len(h), "tables": len(tab),
                         "reports": len(rep), "l": len(lm), "x": len(xm), "total": len(macros)}}
    words_found = barred_words(text + json.dumps(record, ensure_ascii=False))
    if words_found:
        raise SystemExit(f"barred words: {words_found}")
    tex_path.write_text(text, encoding="utf-8")
    out.mkdir(parents=True, exist_ok=True)
    (out / "numbers.json").write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return record


if __name__ == "__main__":
    r = main()
    print(r["counts"], "without a macro:", r["ledger_without_macro"])
