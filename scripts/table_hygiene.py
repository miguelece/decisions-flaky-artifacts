"""Write-up A31: table hygiene: captions, funnels, perfect cells, bin counts (the working notes).

Scope (project decision, 2026-11-11): P2's package and the shared outputs in `results/final/`; `src/eval/metrics.py::bin_counts`
is the helper W uses for every ECE it cites.

  (a) captions  every table caption in `results/report_package/` (Markdown: the section's prose and block captions; LaTeX:
                `\\caption` and the block rows) must name the unit, the split, the denominator, the calibration and
                the interval type (or say there is none). Checked on P2 as committed before A31 and as now.
  (b) funnel    every dataset from what it lists to what is scored, by label (FlakeBench, IDoFT: F2) or category
                (ReproFlake: preliminary T1/T2; FlakyFix: A33's rows). Per step: what is removed against what stays,
                Fisher's exact test (binary label), a chi-square on the categories with a Monte Carlo p-value from
                random removals of the same size (single-label categories), or Fisher per category with Holm
                (FlakyFix, whose rows carry several categories).
  (c) cells     every Markdown table cell under `results/final/` that is per class, per category or per fold and
                reads exactly 0 or 1 (0 or 100 per 100), or has an interval bound there, and every metric cell with
                an interval of zero width, with its n where the table or its source gives one.
  (d) ECE bins  every ECE value in P2's package (G3, `results/figures/figures.json`) and in `results/final/` (A26) with
                its number of bins and the minimum and median n per bin; an ECE with a bin under MIN_BIN is marked.
                Each ECE is recomputed from the saved predictions and must equal the saved value to 1e-9.

Every count the script reads is checked against the outputs that published it, and it stops otherwise.
    python scripts/table_hygiene.py      # -> results/table_hygiene/a31.{json,md}
"""
import csv
import importlib.util
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import chi2 as chi2_dist
from scipy.stats import fisher_exact

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.eval.metrics import MIN_BIN, N_BINS, bin_counts, bin_ids, classwise_ece, count_summary, ece

OUT = ROOT / "results" / "table_hygiene"
P2 = ROOT / "results" / "report_package"
CHECK_TOL = 1e-9
ALPHA = 0.05
MC_DRAWS = 10_000
MC_SEED = 20261013
BEFORE = "570a368"                     # P2 as committed before A31
ELEMENTS = ("unit", "split", "denominator", "calibration", "interval")
# Words the shared outputs never carry (the working notes confidentiality rules; each A task's saved-report test).
BARRED = ("issue", "T4", "A22")


def _module(name):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _json(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


# ---------------------------------------------------------------- (a) captions

PATTERNS = {
    "unit": r"\b(one|each) (prediction per |removed )?(target )?test\b|\bper (target )?test\b|\bper 100 tests reviewed\b"
            r"|\bper (project|fold)\b",
    "split": r"\bfour (test )?folds\b|\bfold-averaged\b|\bbefore folds are drawn\b|\bwhole dataset\b",
    "denominator": r"\b\d{1,3}(,\d{3})*\s+(flaky |non-flaky |target )?tests\b",
    "calibration": r"\b(raw|Platt|BCTS)\b|\bno calibration\b",
    "interval": r"\b95% [\w -]*interval\b|\bSD\b|\bno interval\b",
}


def caption_elements(text):
    """{element: named?} for one caption."""
    return {e: bool(re.search(PATTERNS[e], text, re.I)) for e in ELEMENTS}


def md_captions(text):
    """[(title, caption)] per `## ` section of a Markdown table file: the section's prose and block captions, every
    line that is not a table row."""
    out, title, lines = [], None, []
    for line in text.splitlines() + ["## "]:
        if line.startswith("## "):
            if title is not None:
                out.append((title, " ".join(l.strip("* ") for l in lines if l.strip())))
            title, lines = line[3:].strip(), []
        elif title is not None and not line.startswith("|"):
            lines.append(line)
    return out


UNTEX = [(r"\textbackslash{}", "\\"), (r"$\pm$", "±"), (r"$\to$", "→"), (r"$^\dagger$", "†"), (r"$^*$", "*"),
         (r"\&", "&"), (r"\%", "%"), (r"\_", "_"), (r"\#", "#"), ("---", "—")]


def untex(s):
    for a, b in UNTEX:
        s = s.replace(a, b)
    return s


def _braced(text, start):
    """The content of the brace group opening at `text[start]`, and the index after it."""
    depth, i = 0, start
    while True:
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return text[start + 1:i], i + 1
        i += 1


def tex_caption(text):
    """(title, caption) of a P2 LaTeX table: `\\caption`'s long form plus the italic block rows."""
    i = text.index(r"\caption") + len(r"\caption")
    short = None
    if text[i] == "[":
        j = text.index("]", i)
        short, i = text[i + 1:j], j + 1
    long_, _ = _braced(text, i)
    blocks = [_braced(text, m.end() - 1)[0] for m in re.finditer(r"\\textit\{", text)]
    title = untex(short if short is not None else long_)
    return title, untex(" ".join([long_] + blocks))


def check_captions(md_text, tex_texts):
    """Per table and format: the elements named and those missing."""
    rows = []
    for title, cap in md_captions(md_text):
        rows.append({"table": title, "format": "Markdown", **_verdict(cap)})
    for name, t in sorted(tex_texts.items()):
        title, cap = tex_caption(t)
        rows.append({"table": title, "format": f"LaTeX ({name})", **_verdict(cap)})
    return rows


def _verdict(cap):
    found = caption_elements(cap)
    return {"named": [e for e in ELEMENTS if found[e]], "missing": [e for e in ELEMENTS if not found[e]]}


def _git_show(commit, rel):
    return subprocess.run(["git", "show", f"{commit}:{rel}"], cwd=ROOT, capture_output=True, text=True,
                          check=True, encoding="utf-8").stdout


def p2_files(commit=None):
    """P2's tables.md and tex files, from the tree or from `commit`."""
    if commit is None:
        md = (P2 / "tables.md").read_text(encoding="utf-8")
        tex = {p.name: p.read_text(encoding="utf-8") for p in sorted((P2 / "tex").glob("*.tex"))}
        return md, tex
    names = subprocess.run(["git", "ls-tree", "--name-only", f"{commit}:results/report_package/tex"], cwd=ROOT,
                           capture_output=True, text=True, check=True).stdout.split()
    return (_git_show(commit, "results/report_package/tables.md"),
            {n: _git_show(commit, f"results/report_package/tex/{n}") for n in names if n.endswith(".tex")})


# ---------------------------------------------------------------- (b) funnel: tests

def chi2_stat(total, removed):
    """Pearson's chi-square of removed against kept over the categories (rows with no test left out)."""
    total, removed = np.asarray(total, float), np.asarray(removed, float)
    keep = total > 0
    total, removed = total[keep], removed[..., keep]
    N, R = total.sum(), removed.sum(axis=-1, keepdims=True)
    exp_r, exp_k = total * R / N, total * (N - R) / N
    kept = total - removed
    with np.errstate(divide="ignore", invalid="ignore"):
        a = np.where(exp_r > 0, (removed - exp_r) ** 2 / exp_r, 0.0)
        b = np.where(exp_k > 0, (kept - exp_k) ** 2 / exp_k, 0.0)
    return (a + b).sum(axis=-1)


def removal_test(total, removed, draws=MC_DRAWS, seed=MC_SEED):
    """Is what a step removes spread over the categories like what it gets? Chi-square with its asymptotic p and a
    Monte Carlo p (the same number of tests removed at random, without replacement); Fisher's exact test when there
    are two categories."""
    total, removed = np.asarray(total, int), np.asarray(removed, int)
    R = int(removed.sum())
    if R == 0 or R == total.sum():
        return {"test": "none (nothing removed)" if R == 0 else "none (everything removed)"}
    stat = float(chi2_stat(total, removed))
    df = int((total > 0).sum()) - 1
    rng = np.random.default_rng(seed)
    sims = chi2_stat(total, rng.multivariate_hypergeometric(total, R, size=draws))
    out = {"test": "chi-square", "chi2": stat, "df": df, "p_asymptotic": float(chi2_dist.sf(stat, df)),
           "p_mc": float((1 + np.sum(sims >= stat - 1e-9)) / (1 + draws)), "draws": draws, "seed": seed}
    if len(total) == 2:
        _, p = fisher_exact([[removed[0], total[0] - removed[0]], [removed[1], total[1] - removed[1]]])
        out.update({"test": "Fisher", "p": float(p)})
    else:
        out["p"] = out["p_mc"]
    return out


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, running = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(ps) - rank) * ps[i]))
        adj[i] = running
    return adj


def multilabel_test(rows_in, removed_mask):
    """Rows that carry several categories: Fisher per category, removed against kept, Holm over the categories."""
    rem = [r for r, m in zip(rows_in, removed_mask) if m]
    kept = [r for r, m in zip(rows_in, removed_mask) if not m]
    cats = sorted({c for r in rows_in for c in r})
    per = []
    for c in cats:
        a, b = sum(c in r for r in rem), sum(c in r for r in kept)
        _, p = fisher_exact([[a, len(rem) - a], [b, len(kept) - b]])
        per.append({"category": c, "removed": a, "kept": b, "removed_share": a / len(rem) if rem else None,
                    "kept_share": b / len(kept) if kept else None, "p": float(p)})
    for r, q in zip(per, holm([r["p"] for r in per])):
        r["p_holm"] = q
    return {"test": "Fisher per category, Holm", "per_category": per, "p": min(r["p_holm"] for r in per),
            "below_alpha": [r["category"] for r in per if r["p_holm"] < ALPHA]}


def step(dataset, name, cats, total, removed, test, unit="tests"):
    total, removed = [int(x) for x in total], [int(x) for x in removed]
    return {"dataset": dataset, "step": name, "unit": unit, "categories": list(cats), "in": total,
            "removed": removed, "kept": [t - r for t, r in zip(total, removed)], "test": test}


def binary_funnel(dataset, f2, n_flaky_kept):
    """F2's reasons in order, by label (flaky, non-flaky)."""
    d = f2[dataset]
    flaky = n_flaky_kept + d["table"]["total"]["flaky"]
    cur = [flaky, d["records"] - flaky]
    out = []
    for reason, r in d["table"].items():
        if reason == "total":
            continue
        rem = [r["flaky"], r["non_flaky"]]
        out.append(step(dataset, reason, ("flaky", "non-flaky"), cur, rem, removal_test(cur, rem)))
        cur = [c - x for c, x in zip(cur, rem)]
    return out


def check_binary(dataset, steps, f2, f6):
    d, bad = f2[dataset], []
    kept = steps[-1]["kept"]
    if sum(steps[0]["in"]) != d["records"] or sum(kept) != d["kept"] or sum(kept) != f6["detection"][dataset]["n"]:
        bad.append((dataset, "records/kept", sum(steps[0]["in"]), sum(kept)))
    if kept[0] != f6["detection"][dataset]["n_flaky"]:
        bad.append((dataset, "flaky kept", kept[0], f6["detection"][dataset]["n_flaky"]))
    labels = Counter((r["reason"], r["label_binary"]) for r in d["rows"])
    for s in steps:
        if [labels[s["step"], 1], labels[s["step"], 0]] != s["removed"]:
            bad.append((dataset, s["step"], s["removed"], [labels[s["step"], 1], labels[s["step"], 0]]))
    return bad


RF_STEPS = (("in_csv", "listed with a category"), ("class_file_found", "test class file found"),
            ("extracted", "test method text found"), ("model_input_ok", "model input built"))


def reproflake_funnel(x1, dupes):
    per = {r["category"]: r for r in x1["per_category"]}
    cats = list(per)
    unclassified = sum(x1["excluded"].values())
    listed = x1["total"]["in_csv"] + unclassified
    out = [step("reproflake", "rows without a category (Unclassified)", ("any",), [listed], [unclassified],
                {"test": "none (no category to compare)"})]
    cur = [per[c]["in_csv"] for c in cats]
    for key, name in RF_STEPS[1:]:
        nxt = [per[c][key] for c in cats]
        rem = [a - b for a, b in zip(cur, nxt)]
        out.append(step("reproflake", name, cats, cur, rem, removal_test(cur, rem)))
        cur = nxt
    kept = [dupes["kept_by_category"].get(c, 0) for c in cats]
    rem = [a - b for a, b in zip(cur, kept)]
    out.append(step("reproflake", "duplicate model input (the same rule as F2)", cats, cur, rem, removal_test(cur, rem)))
    return out


def check_reproflake(steps, x1, dupes, f4):
    bad = []
    if sum(steps[0]["in"]) != 1115:
        bad.append(("reproflake", "rows listed", sum(steps[0]["in"]), 1115))
    if sum(steps[1]["in"]) != x1["total"]["in_csv"] or sum(steps[-1]["in"]) != dupes["tests"]:
        bad.append(("reproflake", "steps", sum(steps[1]["in"]), sum(steps[-1]["in"])))
    kept = dict(zip(steps[-1]["categories"], steps[-1]["kept"]))
    facts = {c: f4["datasets"]["ReproFlake"]["facts"][c]["n"] for c in f4["datasets"]["ReproFlake"]["facts"]}
    if kept != facts or sum(kept.values()) != dupes["kept"] or dupes["dropped"] != sum(steps[-1]["removed"]):
        bad.append(("reproflake", "kept by category", kept, facts))
    return bad


def flakyfix_rows():
    """A33's rows (E9's rule per FlakyFix row) and their classes; A33's own checks against E9 must pass."""
    A33 = _module("flakyfix_labels")
    E9 = A33._module("fix_categories")
    import pandas as pd
    from src.data.datasets import load_idoft
    from src.data.folds import project_key
    ff = pd.read_csv(E9.LABELS)
    flaky = defaultdict(list)
    for r in load_idoft():
        if r["label_binary"] == 1:
            flaky[(r["class_name"], r["method_name"])].append((project_key(r["project"]), r["test_id"]))
    rows = A33.classify(ff, flaky, E9.snapshot_projects(), E9.categories)
    with open(A33.E9_OUT / "mapping.csv", encoding="utf-8", newline="") as f:
        mapping_ids = {r["test_id"] for r in csv.DictReader(f)}
    groups = [A33.group_of(r, mapping_ids) for r in rows]
    e9 = json.loads((A33.E9_OUT / "e9.json").read_text(encoding="utf-8"))
    bad = A33.check_e9(rows, groups, e9, mapping_ids)
    return rows, groups, mapping_ids, bad


def flakyfix_funnel(rows, groups, mapping_ids):
    cats = [r[2] for r in rows]
    has_row = [g != "no IDoFT flaky row" for g in groups]
    s1 = step("flakyfix", "no IDoFT flaky row with the same class and method", ("rows",), [len(rows)],
              [len(rows) - sum(has_row)], multilabel_test(cats, [not h for h in has_row]), unit="rows")
    cats2 = [c for c, h in zip(cats, has_row) if h]
    g2 = [g for g, h in zip(groups, has_row) if h]
    s2 = step("flakyfix", "matches only IDoFT rows outside the scored set", ("rows",), [len(cats2)],
              [sum(g != "scored" for g in g2)], multilabel_test(cats2, [g != "scored" for g in g2]), unit="rows")
    s2["kept_tests"] = len(mapping_ids)          # a row whose test is listed at two versions maps to both
    return [s1, s2]


def check_flakyfix(steps, groups, a33, bad_e9):
    bad = list(bad_e9)
    if dict(Counter(groups)) != a33["groups"]:
        bad.append(("flakyfix", "groups", dict(Counter(groups)), a33["groups"]))
    if steps[-1]["kept_tests"] != a33["scored_tests"] or steps[0]["in"] != [a33["rows"]]:
        bad.append(("flakyfix", "rows/tests", steps[0]["in"], steps[-1]["kept_tests"]))
    return bad


# ---------------------------------------------------------------- (c) cells

NUM = r"[-+−]?\d+(?:,\d{3})*(?:\.\d+)?%?"
CELL = re.compile(rf"^\s*(?P<pt>{NUM})(?:\s*\[(?P<lo>{NUM}),\s*(?P<hi>{NUM})\])?")
EXCLUDE_HEADER = re.compile(r"(^|[\s(/])(n|p|k/3|ranks?|holm|fisher|counts?|tests|rows|seeds?|folds?|changed|"
                            r"dropped|projects?|lines|tokens|clip|draws|resamples)($|[\s)/:,])", re.I)
PER_HEADING = re.compile(r"per[- ](category|class|fold)|\bby ([\w-]+ )?(category|class|fold)\b", re.I)
FOLD = re.compile(r"^fold\s*\d$", re.I)


def _plain(s):
    return re.sub(r"\s*†\d+|[`*†]", "", s).strip()


def md_tables(text):
    """[(heading, block, header, rows)] for every Markdown table; `block` is the last bold line before it."""
    out, heading, block, header, rows = [], "", "", None, []
    for line in text.splitlines() + [""]:
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if header is None:
                header = cells
            elif not set(line.strip()) <= set("|-: "):
                rows.append(cells)
            continue
        if header is not None:
            out.append((heading, block, header, rows))
            header, rows = None, []
        if line.startswith("#"):
            heading, block = line.lstrip("#").strip(), ""
        elif re.match(r"^\*\*[^*]+\*\*", line.strip()):
            block = line.strip()
    return out


def _value(s):
    return float(s.replace(",", "").replace("%", "").replace("−", "-"))


def _ends(header, s):
    """The values a 'perfect' cell takes on this column's scale: 0 and 1, or 0 and 100 for shares in % and per 100."""
    return (0.0, 100.0) if s.endswith("%") or re.search(r"per 100", header, re.I) else (0.0, 1.0)


def flag_cell(header, cell, context):
    """Kinds of flag for one cell: 'zero-width interval' (any metric cell), 'exactly 0 or 1' and 'bound at 0 or 1'
    (per class, category or fold, unsigned values)."""
    m = CELL.match(cell)
    if not m or EXCLUDE_HEADER.search(header):
        return []
    pt, lo, hi = m.group("pt"), m.group("lo"), m.group("hi")
    metric = "." in pt or pt.endswith("%")
    if not metric:
        return []
    kinds = []
    if lo is not None and _value(lo) == _value(hi):
        kinds.append("zero-width interval")
    signed = pt[0] in "+-−"
    if context and not signed:
        ends = _ends(header, pt)
        if _value(pt) in ends:
            kinds.append("exactly 0 or 1")
        elif lo is not None and any(_value(x) in ends for x in (lo, hi)):
            kinds.append("bound at 0 or 1")
    return kinds


N_WHAT = {"FlakeBench": "FlakeBench tests labelled {}", "ReproFlake": "ReproFlake tests labelled {}",
          "FlakyFix": "FlakyFix rows labelled {} among those E9 scored"}


class Context:
    """Category names per dataset and their n, test-fold sizes, and P2's review-budget sizes, for the n of a cell."""

    def __init__(self, f4, f6, a33_found_scored, folds):
        fb, rf = f4["datasets"]["FlakeBench"], f4["datasets"]["ReproFlake"]
        self.n = {"FlakeBench": {c: v["n"] for c, v in fb["facts"].items()},
                  "ReproFlake": {c: v["n"] for c, v in rf["facts"].items()},
                  "FlakyFix": dict(a33_found_scored)}
        self.n["FlakeBench"]["non-flaky"] = fb["n"] - fb["n_flaky"]
        self.folds = folds                                # {dataset: {fold: n}}
        self.reviewed = {}
        for ds, name in (("flakebench", "FlakeBench"), ("idoft", "IDoFT")):
            m = next(iter(f6["detection"][ds]["models"].values()))
            for k, v in m.items():
                if k.endswith("|reviewed"):
                    self.reviewed[name, k.split("|")[0]] = float(v["point"] if isinstance(v, dict) else v)
        self.words = {w.lower() for d in self.n.values() for w in d}

    def is_class(self, s):
        return _plain(s).lower() in self.words or bool(FOLD.match(_plain(s)))

    def dataset(self, *texts):
        for t in texts:
            for d in ("FlakyFix", "ReproFlake", "FlakeBench", "IDoFT"):
                if d.lower() in t.lower():
                    return d
        return None

    def n_of(self, path, heading, block, header, row, col):
        """(n, where it came from) for the cell at `row[col]`, or (None, reason)."""
        for h, c in zip(header, row):
            m = re.fullmatch(r"([\d,]+)(?:\s*\(([\d,]+)\))?", c.strip())
            if re.fullmatch(r"n( tests| \(.*\))?|tests", _plain(h), re.I) and m:
                second = m.group(2) and re.search(r"twin|pair", header[col], re.I)
                v = m.group(2) if second else m.group(1)
                return int(v.replace(",", "")), f"the row's '{h}' column" + (", second number" if second else "")
        col_name = re.escape(_plain(header[col]))
        for t in (block, heading):
            m = re.search(rf"\b{col_name} \(([\d,]+)\)", t)
            if m:
                return int(m.group(1).replace(",", "")), "the table's heading"
        for t in (block, heading):
            m = re.search(r"\bper ([\d,]+) (failures|tests)\b", t)
            if m:
                return int(m.group(1).replace(",", "")), f"the table's unit (per {m.group(1)} {m.group(2)})"
        ds = self.dataset(block, heading, path)
        for name in (_plain(header[col]), _plain(row[0])):
            for d in ([ds] if ds in self.n else []) + [d for d in self.n if d != ds]:
                if name in self.n[d]:
                    return int(self.n[d][name]), N_WHAT[d].format(name)
            m = FOLD.match(name)
            if m and ds and ds.lower() in self.folds:
                return int(self.folds[ds.lower()][int(name[-1])]), f"{ds} test fold {name[-1]}"
        m = re.match(r"(Top|Bottom) (\d+)%", header[col])
        if m and ds in ("FlakeBench", "IDoFT"):
            key = f"{m.group(1).lower()}{m.group(2)}"
            v = self.reviewed.get((ds, key)) or self.reviewed.get((ds, f"top{m.group(2)}"))
            if v is not None:
                return round(v), f"{ds} tests reviewed at {m.group(1).lower()} {m.group(2)}%"
        return None, "not in the table or its source"


def scan_cells(paths, ctx):
    flags = []
    for p in paths:
        rel = str(p.relative_to(ROOT))
        for heading, block, header, rows in md_tables(p.read_text(encoding="utf-8")):
            per_table = bool(PER_HEADING.search(heading) or PER_HEADING.search(block))
            for row in rows:
                row_cls = ctx.is_class(row[0])
                for j, (h, c) in enumerate(zip(header, row)):
                    if j == 0:
                        continue
                    kinds = flag_cell(h, c, per_table or row_cls or ctx.is_class(h))
                    if kinds:
                        n, src = ctx.n_of(rel, heading, block, header, row, j)
                        flags.append({"file": rel, "table": block.strip("*") or heading, "row": _plain(row[0]),
                                      "column": h, "cell": c, "kinds": kinds, "n": n, "n_from": src})
    return flags


def shared_markdown():
    return sorted(p for p in (ROOT / "results" / "final").rglob("*.md") if OUT not in p.parents)


# ---------------------------------------------------------------- (d) ECE bins

def g3_rows(G, saved):
    """G3's ECE values (P2's reliability figure), recomputed from the saved predictions, with their bins."""
    rows, bad = [], []
    for panel, models in G.g3_sources().items():
        for model, seeds in models.items():
            for seed, d in seeds.items():
                for method in ("raw", "calibrated"):
                    score, target = (np.asarray(x, float) for x in d[method])
                    s = saved[panel][model][seed][method]
                    e = ece(score, target)
                    merged = G.merge_small(G.reliability_table(score, target))
                    if abs(e - s["ece"]) > CHECK_TOL or [b["bins"] for b in merged] != [b["bins"] for b in s["bins"]] \
                            or [b["n"] for b in merged] != [b["n"] for b in s["bins"]]:
                        bad.append(("G3", panel, model, seed, method, e, s["ece"]))
                    rows.append({"source": "G3 (P2 figure reliability.pdf)", "task": panel, "model": model,
                                 "run": seed, "method": method if method == "raw" else d["calibration"].lower(),
                                 "ece_kind": "equal-width", "ece": e, **bin_counts(score)})
    return rows, bad


def block_whole_ids(score, n_bins=N_BINS):
    """A26's equal-mass bins with each tie block kept whole (`jev_resolution.py::ece_block_whole`)."""
    s = np.asarray(score, float)
    b = bin_ids(s, n_bins, "mass")
    first = {}
    for i in np.argsort(s, kind="mergesort"):
        first.setdefault(s[i], b[i])
    return np.array([first[v] for v in s])


def a26_rows(A26, saved):
    """A26's ECE values at every clip (b) and the tie variants at the published clip (c), with their bins."""
    inp = A26.Inputs()
    rows, bad = [], []
    for clip in A26.CLIPS:
        key = f"{clip:g}"
        inp.set_clip(clip)
        for ds in A26.DETECTION:
            _, info = A26.detection_rows(inp, ds)
            for m in ("raw", "platt"):
                p, y = info["p"][m], info["y"]
                for scheme in ("width", "mass"):
                    e, s = ece(p, y, N_BINS, scheme), saved["b_sweep"][key]["rows"]["detection"][ds][m][f"ece_{scheme}"]
                    if abs(e - s) > CHECK_TOL:
                        bad.append(("A26 (b)", key, ds, m, scheme, e, s))
                    rows.append({"source": "A26 (b)", "task": f"{ds} detection, Jev P(flaky)", "model": "Jev",
                                 "run": f"clip {key}", "method": m, "ece_kind": f"equal-{scheme}", "ece": e,
                                 **bin_counts(p, N_BINS, scheme)})
                if key == saved["published_clip"]:
                    c = saved["c_resolution"][f"{ds}/{m}"]["ece"]
                    for name, e, counts in (
                            ("equal-mass, as computed", ece(p, y, N_BINS, "mass"), bin_counts(p, N_BINS, "mass")),
                            ("equal-mass, tie blocks whole", A26.ece_block_whole(p, y),
                             count_summary(np.bincount(block_whole_ids(p), minlength=N_BINS))),
                            ("equal-width", ece(p, y, N_BINS, "width"), bin_counts(p, N_BINS, "width"))):
                        ck = {"equal-mass, as computed": "as_computed", "equal-mass, tie blocks whole": "blocks_whole",
                              "equal-width": "width"}[name]
                        if abs(e - c[ck]) > CHECK_TOL:
                            bad.append(("A26 (c)", ds, m, name, e, c[ck]))
                        rows.append({"source": "A26 (c)", "task": f"{ds} detection, Jev P(flaky)", "model": "Jev",
                                     "run": f"clip {key}", "method": m, "ece_kind": name, "ece": e, **counts})
        rf = A26.reproflake_fourway(inp, "jev")
        for m in ("raw", "bcts"):
            P, y = np.asarray(rf[m], float), np.asarray(inp.data.y)
            e, s = classwise_ece(P, y), saved["b_sweep"][key]["rows"]["reproflake"][m]["ece_classwise"]
            if abs(e - s) > CHECK_TOL:
                bad.append(("A26 (b)", key, "reproflake", m, e, s))
            rows.append({"source": "A26 (b)", "task": "ReproFlake four-way, Jev", "model": "Jev", "run": f"clip {key}",
                         "method": m, "ece_kind": "class-wise, equal-width (4 classes)", "ece": e, **bin_counts(P)})
    return rows, bad


# ---------------------------------------------------------------- run

def main(out=OUT):
    from src.data.folds import load_folds
    f2, f4, f6 = _json("results/dedup_drops/drops.json"), _json("results/per_category/per_category.json"), _json("results/usefulness/usefulness.json")
    x1, dupes, a33 = _json("results/reproflake/tests/summary.json"), _json("results/reproflake/checks/dupes.json"), _json("results/flakyfix_labels/flakyfix_labels.json")

    # (a)
    md_now, tex_now = p2_files()
    captions = {"before": check_captions(*p2_files(BEFORE)), "now": check_captions(md_now, tex_now)}

    # (b)
    funnel, bad = [], []
    for ds in ("flakebench", "idoft"):
        s = binary_funnel(ds, f2, f6["detection"][ds]["n_flaky"])
        bad += check_binary(ds, s, f2, f6)
        funnel += s
    s = reproflake_funnel(x1, dupes)
    bad += check_reproflake(s, x1, dupes, f4)
    funnel += s
    rows, groups, mapping_ids, bad_e9 = flakyfix_rows()
    s = flakyfix_funnel(rows, groups, mapping_ids)
    bad += check_flakyfix(s, groups, a33, bad_e9)
    funnel += s
    if bad:
        raise SystemExit(f"A31: the funnel does not reproduce the published counts: {bad}")

    # (c)
    folds = {ds: dict(Counter(load_folds(ds)["fold_of"].values())) for ds in ("flakebench", "idoft", "reproflake")}
    ctx = Context(f4, f6, a33["labels_found_scored"], folds)
    cells = scan_cells(shared_markdown(), ctx)
    barred = [c for c in cells if any(w in json.dumps(c) for w in BARRED)]
    if barred:              # the saved report may not name them; stop and ask instead of writing them out
        raise SystemExit(f"A31: {len(barred)} flagged cells carry a word the shared outputs bar: {barred[:3]}")

    # (d)
    ece_rows, bad1 = g3_rows(_module("figures"), _json("results/figures/figures.json")["reliability"])
    more, bad2 = a26_rows(_module("jev_resolution"), _json("results/jev_resolution/jev_resolution.json"))
    if bad1 or bad2:
        raise SystemExit(f"A31: saved ECE values not reproduced: {(bad1 + bad2)[:10]}")
    ece_rows += more
    for r in ece_rows:
        r["flag"] = r["small_bins"] > 0

    result = {"scope": "P2's package and results/final (project decision, 2026-11-11); W applies src/eval/metrics.py::bin_counts",
              "captions": captions, "elements": list(ELEMENTS), "patterns": PATTERNS, "before_commit": BEFORE,
              "funnel": funnel, "alpha": ALPHA, "mc_draws": MC_DRAWS, "mc_seed": MC_SEED,
              "cells": cells, "cells_scanned_files": len(shared_markdown()),
              "ece": ece_rows, "min_bin": MIN_BIN, "n_bins": N_BINS, "check_tol": CHECK_TOL}
    out.mkdir(parents=True, exist_ok=True)
    (out / "table_hygiene.json").write_text(json.dumps(result, indent=1, default=_default) + "\n", encoding="utf-8")
    (out / "table_hygiene.md").write_text(render(result), encoding="utf-8")
    return result


def _default(o):
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        return float(o)
    raise TypeError(type(o))


# ---------------------------------------------------------------- report

def _p(x):
    return "—" if x is None else ("< 0.001" if x < 0.001 else f"{x:.3f}")


def _counts(s, which):
    vals = s[which]
    if s["categories"] in (["rows"], ["any"]):
        return f"{vals[0]:,}"
    return ", ".join(f"{c} {v:,}" for c, v in zip(s["categories"], vals))


def _test_cell(t):
    if t["test"].startswith("none"):
        return t["test"]
    if t["test"] == "Fisher":
        return f"Fisher p {_p(t['p'])}"
    if t["test"] == "chi-square":
        return f"χ² {t['chi2']:.1f}, df {t['df']}, Monte Carlo p {_p(t['p_mc'])} (asymptotic {_p(t['p_asymptotic'])})"
    sig = t["below_alpha"]
    return f"Fisher per category, Holm: smallest p {_p(t['p'])}; " + (
        "below 0.05: " + ", ".join(f"`{c}`" for c in sig) if sig else "none below 0.05")


DS_NAME = {"flakebench": "FlakeBench", "idoft": "IDoFT (binary subset)", "reproflake": "ReproFlake",
           "flakyfix": "FlakyFix"}


def render(r):
    L = ["# A31: table hygiene: captions, funnels, perfect cells, bin counts", "",
         "`python scripts/table_hygiene.py`. Scope (project decision, 2026-11-11): P2's package and the shared outputs in "
         "`results/final/`; W uses `src/eval/metrics.py::bin_counts` for every ECE it cites. Every count below is "
         "checked against the output that published it, and every ECE is recomputed from the saved predictions and "
         f"matches its saved value to {r['check_tol']:g}.", ""]
    # (a)
    now, before = r["captions"]["now"], r["captions"]["before"]
    fails = lambda rows: sum(bool(x["missing"]) for x in rows)
    L += ["## (a) Captions", "",
          "Every table caption in `results/report_package/` must name the unit (per test, project or fold; per 100 "
          "reviewed), the split (four test folds, pooled or fold-averaged; seed mean), the denominator (n tests), the "
          "calibration (raw, Platt or BCTS) and the interval type, or say that there is none. Markdown: the "
          "section's prose and block captions. LaTeX: `\\caption` and the block rows.", "",
          f"**Before A31 (`{r['before_commit']}`):** {fails(before)} of {len(before)} captions miss an element. "
          f"**Now:** {fails(now)} of {len(now)}. A31 rewrote the notes in `scripts/report_package.py` and put them into "
          "the LaTeX captions (the short form, for a list of tables, is the title); no table cell changed.", "",
          "| Table | Format | Missing before | Missing now |", "|---|---|---|---|"]
    prior = {(x["table"], x["format"]): x for x in before}
    for x in now:
        b = prior.get((x["table"], x["format"]))
        L.append(f"| {x['table']} | {x['format']} | {', '.join(b['missing']) if b else 'not present'} | "
                 f"{', '.join(x['missing']) or 'none'} |")
    L += ["", "Figures' captions are the authors' prose in the report; P2's README names what each figure shows.", ""]
    # (b)
    L += ["## (b) From what each dataset lists to what is scored", "",
          "Per step, what it removes against what it keeps, by label (FlakeBench, IDoFT) or category (ReproFlake, "
          "FlakyFix). Two labels: Fisher's exact test. Categories: chi-square, with a Monte Carlo p from "
          f"{r['mc_draws']:,} random removals of the same size (seed {r['mc_seed']}), since several cells are small. "
          "FlakyFix rows can carry several categories, so each category gets Fisher's test and Holm runs over the "
          "categories (A33's method).", "",
          "| Dataset | Step | In | Removed | Kept | Removed vs kept, against the label |", "|---|---|---|---|---|---|"]
    for s in r["funnel"]:
        kept = _counts(s, "kept") + (f" ({s['kept_tests']:,} scored tests)" if "kept_tests" in s else "")
        L.append(f"| {DS_NAME[s['dataset']]} | {s['step']} | {_counts(s, 'in')} | {_counts(s, 'removed')} | {kept} | "
                 f"{_test_cell(s['test'])} |")
    L += ["", "FlakeBench and IDoFT: F2's reasons, each removed test under the first reason that removes it; the first "
          "column is (flaky, non-flaky). ReproFlake: preliminary T1 and T2 (`results/reproflake/tests/summary.json`, "
          "`results/reproflake/checks/dupes.json`). FlakyFix: rows of `IdoFT_dataset_filtered.csv` classed with E9's rule (A33); "
          "its per-category shares are in the JSON.", ""]
    ff = [s for s in r["funnel"] if s["dataset"] == "flakyfix" and s["test"].get("per_category")]
    for s in ff:
        L += [f"**FlakyFix, {s['step']}:** rows removed {s['removed'][0]}, kept {s['kept'][0]}.", "",
              "| Category | Removed (n, share) | Kept (n, share) | Fisher p | Holm p |", "|---|---|---|---|---|"]
        for c in sorted(s["test"]["per_category"], key=lambda c: -(c["removed"] + c["kept"])):
            L.append(f"| `{c['category']}` | {c['removed']} ({c['removed_share']:.1%}) | {c['kept']} "
                     f"({c['kept_share']:.1%}) | {_p(c['p'])} | {_p(c['p_holm'])} |")
        L.append("")
    # (c)
    cells = r["cells"]
    kinds = Counter(k for c in cells for k in c["kinds"])
    no_n = sum(c["n"] is None for c in cells)
    L += ["## (c) Cells at exactly 0 or 1, and zero-width intervals", "",
          f"Scanned: every Markdown table in the {r['cells_scanned_files']} Markdown files under `results/final/`. "
          "Flagged: a metric cell (a decimal or a share, not a count, rank, p-value or k/3) that is per class, per "
          "category or per fold and reads exactly 0 or 1 (0 or 100 per 100), or has an interval bound there; and "
          "any metric cell whose interval has zero width. Signed cells are differences: only a zero-width interval "
          "flags them.", "",
          f"**{len(cells)} cells flagged:** " + ", ".join(f"{k} {v}" for k, v in sorted(kinds.items()))
          + f". n found for {len(cells) - no_n}; {no_n} have no n in the table or its source.", "",
          "| File | Table | Row | Column | Cell | Flag | n (from) |", "|---|---|---|---|---|---|---|"]
    for c in cells:
        n = f"{c['n']:,} ({c['n_from']})" if c["n"] is not None else c["n_from"]
        L.append(f"| `{c['file'].replace('results/final/', '')}` | {c['table']} | {c['row']} | {c['column']} | "
                 f"{c['cell']} | {', '.join(c['kinds'])} | {n} |")
    # (d)
    e = r["ece"]
    L += ["", "## (d) ECE with its bins", "",
          f"{len(e)} ECE values: G3 in P2's reliability figure, and A26's. {r['n_bins']} bins; an ECE with a non-empty "
          f"bin under {r['min_bin']} predictions is marked ⚑. Class-wise ECE counts every class's bins. "
          f"**{sum(x['flag'] for x in e)} of {len(e)} marked.**", "",
          "| Source | Task | Run | Method | ECE kind | ECE | Bins | Min n | Median n | Bins under 10 |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for x in e:
        L.append(f"| {x['source']} | {x['task']} | {x['model']} {x['run']} | {x['method']} | {x['ece_kind']} | "
                 f"{x['ece']:.3f}{' ⚑' if x['flag'] else ''} | {x['bins']} | {x['min_n']} | {x['median_n']:g} | "
                 f"{x['small_bins']} |")
    L.append("")
    return "\n".join(L)


if __name__ == "__main__":
    main()
