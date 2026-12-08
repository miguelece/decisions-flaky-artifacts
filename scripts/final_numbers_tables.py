"""Final-table macros for `scripts/final_numbers.py` (project decision, 2026-11-13: "Add the missing macros").

Package v1 (the working notes) found that most cells of the final table set had no macro, so report prose
could not cite them. This module gives every printed cell of `results/final/tables/tables.json` (written by
`scripts/final_tables.py`) its macros, copied as the table prints them:

    point [lo, hi]             -> Name, NameLo, NameHi
    ... (SD x)  or  point ± x  -> NameSD
    ... a/b of 3               -> NameAbove, NameBelow (seeds whose own interval is above / below zero)
    ... (a/3)  or  (a / b)     -> NameAbove (and NameBelow): the k/3 of the rows without shared repositories
    ... †n                     -> NameDropped (resamples dropped because no NIO test was drawn)
    verdict columns            -> NameVerdict: "ahead", "behind" or "level" (no word printed)

Marks (†, ‡, §) and parenthetical notes are not numbers and get no macro; they stay with the table, which every
claim that uses a cell must follow. A cell must match the grammar exactly, and the parts must rebuild the printed
text character for character, or the script stops. Names: "Tab" + table + row labels + column + part, letters only.
"""
import re

SRC = "results/final/tables/tables.json"
MODEL = {
    "CodeBERT CE": "CodeBERT", "CodeBERT CE (seed 42)": "CodeBERT", "FlakyLens focal": "FlakyLens",
    "RLCD Laya-512": "LayaRLCD", "CE-only Laya-512": "LayaCE", "Kev-4B": "Kev", "Kev-4B (binary head)": "KevBinary",
    "Kev-4B (six-way head)": "KevSixWay", "Clef": "Clef", "Clef (six-way P(flaky))": "Clef",
    "Clef-flash": "ClefFlash", "Clef-flash (six-way P(flaky))": "ClefFlash", "Jev": "Jev",
    "Jev (six-way P(flaky))": "Jev", "Length-only": "Length", "Length + surface features": "Surface",
    "random review": "Random", "chance / floor": "Chance",
    "most common training category (two most common)": "MostCommon"}
METHOD = {"raw": "Raw", "BCTS": "BCTS", "BCTS (flagged)": "BCTS", "Platt": "Platt", "—": ""}
DATASET = {"FlakeBench": "FlakeBench", "IDoFT (binary subset)": "Idoft", "IDoFT": "Idoft", "ReproFlake": "ReproFlake"}
METRIC = {"ID/OD/TD macro-F1": "IDODTD", "Four-way macro-F1 (flagged)": "FourWay", "AUPRC": "Auprc",
          "Brier skill (each fold's own shares)": "BrierSkill", "Brier skill (each fold's own share)": "BrierSkill"}
REASON = {"empty after model_input": "Empty", "exact raw duplicate": "RawDuplicate",
          "duplicate only after model_input": "InputDuplicate"}
DIRECTION = {"FlakeBench → ReproFlake": "FromFlakeBench", "ReproFlake → FlakeBench": "FromReproFlake",
             "FlakeBench → ReproFlake (without shared repositories)": "FromFlakeBenchUnshared",
             "ReproFlake → FlakeBench (without shared repositories)": "FromReproFlakeUnshared"}
BASELINE = {"Length-only": "Length", "Length + surface features": "Surface"}
# Each table: its macro stem, the column names of its value cells, and which of them carry a verdict.
COLUMNS = {
    "categories-flakebench": ("CatFlakeBench", ["AsyncWait", "Concurrency", "Time", "Unordered", "OrderDependency",
                                                "MacroF"], ()),
    "categories-reproflake": ("CatReproFlake", ["ID", "OD", "NIO", "TD", "IDODTD", "FourWay"], ()),
    "usefulness-detection": ("Detect", ["Auprc", "TopOne", "TopFive", "TopFiveRecall", "TopTen"], ()),
    "usefulness-idoft-nonflaky": ("IdoftNonFlaky", ["BottomFive", "BottomFiveRecall"], ()),
    "usefulness-categorization": ("TopK", ["TopOne", "TopTwo"], ()),
    "baselines": ("Base", ["Auprc", "TopOne", "TopFive", "TopTen"], ("Auprc", "TopOne", "TopFive", "TopTen")),
    "context": ("Context", ["TestOnly", "WithContext", "Diff", "RunTwo"], ("Diff",)),
    "transfer": ("Transfer", ["Transfer", "InDataset", "OverFloor", "OverInDataset"], ("OverFloor", "OverInDataset")),
}
# Two-block tables: rows up to and including the reference row belong to the first dataset.
BLOCKS = {"usefulness-detection": (("FlakeBench", "random review"), ("Idoft", "random review")),
          "usefulness-categorization": (("FlakeBench", "most common training category (two most common)"),
                                        ("ReproFlake", "most common training category (two most common)"))}

NUM = r"[+-]?\d+(?:,\d{3})*(?:\.\d+)?"
CELL = re.compile(
    rf"^(?P<point>{NUM})"
    rf"(?: ± (?P<pm>{NUM}))?"
    rf"(?: \[(?P<lo>{NUM}), (?P<hi>{NUM})\])?"
    rf"(?: \(SD (?P<sd>{NUM})\))?"
    r"(?: (?P<above>\d)/(?P<below>\d) of 3)?"
    r"(?: \((?P<k3>\d)/3\))?"
    r"(?: \((?P<ka>\d) / (?P<kb>\d)\))?"
    r"(?: (?P<verdict>ahead|behind))?"
    r"(?: †(?P<dropped>\d+))?"
    r"(?P<marks>(?: [†‡§])*)"
    r"(?: \((?P<note>[^()]*)\))?$")
EMPTY = re.compile(r"^—(?: \([^()]*\))?$")


def lookup(table, k, what):
    if k not in table:
        raise SystemExit(f"tables: no macro name for {what} {k!r}")
    return table[k]


def parse(cell):
    """The cell's groups, or None for an empty cell ("—"). Stops unless the grammar matches and rebuilds the text."""
    if EMPTY.match(cell):
        return None
    m = CELL.match(cell)
    if not m:
        raise SystemExit(f"tables: cell outside the grammar: {cell!r}")
    g = m.groupdict()
    if compose(g) != cell:
        raise SystemExit(f"tables: cell does not rebuild: {cell!r} -> {compose(g)!r}")
    return g


def compose(g):
    s = g["point"]
    if g["pm"] is not None:
        s += f" ± {g['pm']}"
    if g["lo"] is not None:
        s += f" [{g['lo']}, {g['hi']}]"
    if g["sd"] is not None:
        s += f" (SD {g['sd']})"
    if g["above"] is not None:
        s += f" {g['above']}/{g['below']} of 3"
    if g["k3"] is not None:
        s += f" ({g['k3']}/3)"
    if g["ka"] is not None:
        s += f" ({g['ka']} / {g['kb']})"
    if g["verdict"] is not None:
        s += f" {g['verdict']}"
    if g["dropped"] is not None:
        s += f" †{g['dropped']}"
    s += g["marks"] or ""
    if g["note"] is not None:
        s += f" ({g['note']})"
    return s


def cell_macros(put, name, key, cell, verdict):
    """Macros for one printed cell; put(name, value, key)."""
    g = parse(cell)
    if g is None:
        return
    parts = [("", "point"), ("Lo", "lo"), ("Hi", "hi"), ("SD", "pm"), ("SD", "sd"), ("Above", "above"),
             ("Below", "below"), ("Above", "k3"), ("Above", "ka"), ("Below", "kb"), ("Dropped", "dropped")]
    for suffix, group in parts:
        if g[group] is not None:
            put(name + suffix, g[group], f"{key}/{group}")
    if verdict:
        if g["lo"] is None and g["k3"] is None and g["ka"] is None:
            raise SystemExit(f"tables: verdict cell without an interval or k/3: {cell!r}")
        if g["lo"] is not None:
            put(name + "Verdict", g["verdict"] or "level", f"{key}/verdict")


def blocks(table, rows):
    """(dataset name or None, row) per row."""
    if table not in BLOCKS:
        return [(None, r) for r in rows]
    (first, end), (second, end2) = BLOCKS[table]
    cut = [i for i, r in enumerate(rows) if r[0] == end]
    if len(cut) != 2 or cut[1] != len(rows) - 1:
        raise SystemExit(f"tables: {table} is not two blocks ending in {end!r}")
    return [(first if i <= cut[0] else second, r) for i, r in enumerate(rows)]


def table_macros(tables, macro_name, fmt_entry):
    """{name: entry} for every printed cell. macro_name builds letters-only names; fmt_entry(value, key) an entry."""
    out = {}

    def put(name, value, key):
        if name in out:
            raise SystemExit(f"tables: macro name used twice: {name}")
        out[name] = fmt_entry(value, key)

    rows = tables["rows"]
    unknown = set(rows) - set(COLUMNS) - {"drops"}
    if unknown:
        raise SystemExit(f"tables: no columns for {sorted(unknown)}")
    for i, r in enumerate(rows["drops"]):                         # [dataset, reason, flaky, non-flaky, total]
        ds = lookup(DATASET, r[0], "dataset")
        m = re.fullmatch(r"total \(([\d,]+) → ([\d,]+)\)", r[1])
        if m:
            reason = "Total"
            put(macro_name("TabDrops", ds, "Listed"), m.group(1), f"rows/drops/{i}/1/listed")
            put(macro_name("TabDrops", ds, "Kept"), m.group(2), f"rows/drops/{i}/1/kept")
        else:
            reason = lookup(REASON, r[1], "reason")
        for j, label in ((2, "Flaky"), (3, "NonFlaky"), (4, "All")):
            put(macro_name("TabDrops", ds, reason, label), f"{r[j]:,}", f"rows/drops/{i}/{j}")
    for table, (stem, cols, verdicts) in COLUMNS.items():
        for i, (block, r) in enumerate(blocks(table, rows[table])):
            if table == "context":
                label, cells = [lookup(DATASET, r[0], "dataset"), lookup(MODEL, r[1], "model"),
                                lookup(METRIC, r[2], "metric")], r[4:]
            elif table == "transfer":
                label, cells = [lookup(DIRECTION, r[0], "direction"), lookup(MODEL, r[1], "model"),
                                lookup(METHOD, r[2], "method")], r[3:]
            elif table == "baselines":
                label, cells = [lookup(MODEL, r[0], "model"), lookup(BASELINE, r[1], "baseline")], r[2:]
            elif table in ("categories-flakebench", "categories-reproflake", "usefulness-categorization"):
                label, cells = [block or "", lookup(MODEL, r[0], "model"), lookup(METHOD, r[1], "method")], r[2:]
            else:
                label, cells = [block or "", lookup(MODEL, r[0], "model")], r[1:]
            if len(cells) != len(cols):
                raise SystemExit(f"tables: {table} row {i} has {len(cells)} value cells, not {len(cols)}")
            offset = len(r) - len(cells)
            for j, (col, cell) in enumerate(zip(cols, cells)):
                cell_macros(put, macro_name("Tab", stem, *label, col), f"rows/{table}/{i}/{offset + j}", str(cell),
                            col in verdicts)
    mc = tables.get("monte_carlo")                                 # the Monte Carlo note's figures, as the note prints
    if mc is not None:
        for name, key, f in (("SeThousand", "se_1000", ".3f"), ("SeTenThousand", "se_10000", ".3f"),
                             ("Settled", "settled", ".3f"), ("BorderlineCells", "borderline_cells", ",d"),
                             ("Bounds", "bounds", ",d"), ("Replicates", "replicates", "d")):
            put(macro_name("TabMonteCarlo", name), format(mc[key], f), f"monte_carlo/{key}")
    return out
