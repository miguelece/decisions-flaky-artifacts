"""Report-table macros for `scripts/final_numbers.py` (project decision, 2026-11-13: "Add the missing macros", part 2, "Both,
labelled").

Package v1's remaining gaps are numbers that task reports print in their own tables but no final table shows: A3's
pair tests, A9's pooled and IDoFT columns, A6, A17's rule tables, MCC and prevalence, PR's tables, C1's k/3, Holm p
and TOST interval, A23, A28 step 2, C2's counts, A14's noise tables and Jev's repeat. RQ3a's and RQ3b's preliminary
outputs (T7 `results/prevalence/prevalence.md`, T8 `results/idoft_transfer/transfer.md`) are included as they stand, never put
under the decision rule; each of their macros says so in its record (`rule_note`).

Every cell of a listed column is read as the report prints it. A cell is split into items on " / " (or on ", " for a
list of percentages); each item must match ITEM exactly, so every digit a listed column prints lands in a macro:
    point [lo, hi] (SD x) (share%) (paren) a/b †n    -> Name, Lo, Hi, SD, Share, Paren, Above/Below, Dropped
with "±" for SD, a leading "±" or a trailing "%" or "$" dropped from the value, and trailing unit words allowed.
Bold, italics and the ⚑ flag are ignored; a column listed as None is not read. Names: "Rep" + report + table + row
labels + column + item + part, letters only; the script stops on an unknown table layout or a name used twice.
"""
import re

NUM = r"[+-]?\d+(?:,\d{3})*(?:\.\d+)?"
ITEM = re.compile(
    rf"^(?:±)?(?P<point>{NUM})%?"
    rf"(?: ± (?P<sd>{NUM}))?"
    rf"(?: \[(?P<lo>{NUM}), (?P<hi>{NUM})\])?"
    rf"(?: \(SD (?P<sd2>{NUM})\))?"
    rf"(?: \((?P<share>{NUM})%\))?"
    rf"(?: \((?P<paren>{NUM})(?: ± (?P<parensd>{NUM}))?\))?"
    r"(?: (?P<above>\d+)/(?P<below>\d+)(?: of 3)?)?"
    r"(?: †(?P<dropped>\d+))?"
    r"(?: [A-Za-z][A-Za-z-]*)?$")
INTERVAL = re.compile(rf"^\[(?P<lo>{NUM}), (?P<hi>{NUM})\]$")
RATIO = re.compile(r"^(?P<above>\d+)/(?P<below>\d+)$")
PART = (("", "point"), ("SD", "sd"), ("Lo", "lo"), ("Hi", "hi"), ("SD", "sd2"), ("Share", "share"),
        ("Paren", "paren"), ("ParenSD", "parensd"), ("Above", "above"), ("Below", "below"), ("Dropped", "dropped"))

LABEL = {  # whole labels and label parts -> name parts; anything else is spelled by macro_name
    "CodeBERT CE": "CodeBERT", "CodeBERT CE (seed 42)": "CodeBERT", "FlakyLens focal": "FlakyLens",
    "FlakyLens (CodeBERT, focal)": "FlakyLens", "RLCD Laya-512": "LayaRLCD", "Laya-512 RLCD": "LayaRLCD",
    "CE-only Laya-512": "LayaCE", "Laya-512 CE-only": "LayaCE", "Kev-4B": "Kev", "Kev-4B (binary head)": "KevBinary",
    "Kev-4B (six-way head)": "KevSixWay", "Clef": "Clef", "Clef (six-way P(flaky))": "Clef",
    "Clef-flash": "ClefFlash", "Clef-flash (six-way P(flaky))": "ClefFlash", "Jev": "Jev",
    "Jev (six-way P(flaky))": "Jev", "Length-only": "Length", "Length + surface features": "Surface",
    "random ranking": "Random", "random review": "Random", "random flagging": "Random",
    "CodeBERT CE, balanced (E5)": "CodeBERTBalanced", "Kev-4B, balanced (E5)": "KevBalanced",
    "codebert_ce (in-domain)": "CodeBERT", "laya512_rlcd_advnone (in-domain)": "LayaRLCD",
    "laya512_ce (in-domain)": "LayaCE", "kev4b (in-domain)": "Kev", "length (T3)": "Length",
    "length+boundary (T3)": "Surface", "length+boundary": "Surface", "raw": "Raw", "bcts": "BCTS", "BCTS": "BCTS", "Raw": "Raw", "Platt": "Platt",
    "TS": "TS", "Platt/BCTS": "PlattBCTS", "Platt/BCTS + EM": "PlattBCTSEM", "—": "",
    "flakebench": "FlakeBench", "idoft": "Idoft", "reproflake": "ReproFlake", "FlakeBench": "FlakeBench",
    "IDoFT": "Idoft", "ReproFlake": "ReproFlake",
    # A14's statistic column restates its key, which already names the row
    "FlakeBench detection AUPRC (fold-averaged)": "", "IDoFT detection AUPRC (fold-averaged)": "",
    "Macro-F1 (FlakeBench flaky-only; ReproFlake four-way and ID/OD/TD)": "", "Brier skill (Platt)": "",
    "Top-1 accuracy (share)": "", "Flaky per 100 reviewed (top 1/5/10%)": ""}
SHARES = ["ThreeFour", "Ten", "TwentyFive", "Fifty", "SeventyFive"]
PREV = ["OneFive", "Three", "FourSix", "Ten", "Fifty", "EightyFive"]
PRELIMINARY = "Preliminary output, not under the decision rule (A13/A15/A14/Holm and A17's Brier reference not applied)"


def col(name, items=None, ratio=("Above", "Below")):
    return {"name": name, "items": items, "ratio": ratio}


K = col("K", items=["Above", "Below"])
PAIRS = [col("Diff"), K, col("P"), col("PHolm"), None]
PAIRS_V = [col("Values", items=["Left", "Right"]), col("Diff"), K, col("PHolm"), None]
A9 = [col("Pooled"), col("PooledMinusLength"), col("PooledMinusSurface"), col("Fold"), col("FoldMinusLength"),
      col("FoldMinusSurface")]
RULE = [col("Published"), col("Rule"), col("RuleInterval", items=["Published", "TwoLevel"]), K, None]
PR_BUDGET = [col("PerHundred"), col("Recall"), col("FalseAlarms"), col("RelabelledPerHundred"),
             col("RelabelledRecall"), col("RelabelledFalseAlarms")]
A28 = [col("NotVisible"), col("Visible"), col("Diff"), col("K", ratio=("Agree", "Seeds")), col("HolmP"), None]
# A28's k is "k/3 seeds agreeing" (root_cause.md, line 3), not above / below as in A3, A9, A17 and C1
C2_COUNTS = [col("Labelled"), col("Tagged"), col("Both"), None, None, col("LabelShare"), None]
C2_CUES = [col("Tests"), col("Sleep"), col("Clock"), col("Hash"), col("Static"), col("Threads"), col("Network"),
           col("Nothing")]
X8 = [None, col("RawAuprc"), col("BrierSkill", items=["Raw", "TS", "Platt", "KnownPrior", "PlattEM"]),
      col("Gap", items=["Raw", "KnownPrior", "PlattEM"]), col("EmPrior")]
X8_REF = [None, col("RawAuprc"), col("BrierSkillPlatt")]

# report -> (stem, {table index: (table stem, number of label columns, first header cell, columns)}, notes, rule note)
REPORTS = {
    "results/top_pairs/top_pairs.md": ("AThree", {
        0: ("FBMacroRaw", 1, "Pair", PAIRS), 1: ("FBMacroBCTS", 1, "Pair", PAIRS),
        2: ("FBTopOneRaw", 1, "Pair", PAIRS), 3: ("FBTopOneBCTS", 1, "Pair", PAIRS),
        4: ("RFIDODTDRaw", 1, "Pair", PAIRS), 5: ("RFIDODTDBCTS", 1, "Pair", PAIRS),
        6: ("RFFourWayRaw", 1, "Pair", PAIRS), 7: ("RFFourWayBCTS", 1, "Pair", PAIRS),
        8: ("FBAuprcRaw", 1, "Pair", PAIRS), 9: ("FBAuprcBCTS", 1, "Pair", PAIRS),
        10: ("GroupFBMacroRaw", 1, "Pair", PAIRS_V), 11: ("GroupFBMacroBCTS", 1, "Pair", PAIRS_V),
        12: ("GroupRFIDODTDRaw", 1, "Pair", PAIRS_V), 13: ("GroupRFIDODTDBCTS", 1, "Pair", PAIRS_V),
        14: ("GroupRFFourWayRaw", 1, "Pair", PAIRS_V), 15: ("GroupRFFourWayBCTS", 1, "Pair", PAIRS_V)}, (), None),
    "results/fold_detection/fold_detection.md": ("ANine", {
        0: ("FlakeBench", 1, "Model", A9), 1: ("Idoft", 1, "Model", A9),
        2: ("IdoftNonFlaky", 1, "Model", [col("Pooled"), col("Fold")])}, (), None),
    "results/decision_shares/decision_shares.md": ("ASix", {
        0: ("BreakEven", 1, "Model", [col(s) for s in SHARES]),
        1: ("SavingTen", 1, "Model", [col(s) for s in SHARES]),
        2: ("SavingFifty", 1, "Model", [col(s) for s in SHARES]),
        3: ("Rates", 1, "Model", [col(b, items=["Tpr", "Fpr"]) for b in ("TopOne", "TopFive", "TopTen")]),
        4: ("Precision", 1, "Model", [col(s) for s in SHARES])}, (), None),
    "results/metric_definitions/metric_definitions.md": ("ASeventeen", {
        1: ("ReproFlake", 2, "Cell", RULE),
        2: ("ContextReproFlake", 2, "Cell", RULE, ("Effect", "Arm", r"/ test_only$")),
        3: ("ContextIdoft", 2, "Cell", RULE, ("Effect", "Arm", r"/ test_only$")), 4: ("Transfer", 2, "Cell", RULE),
        5: ("Differences", 1, "Difference", [col("Point"), col("Ninety"), None]),
        6: ("Mcc", 2, "Dataset", [col("ThresholdFoldMean"), col("ThresholdPooled"), col("TopFivePooled"),
                                   col("TopFivePerFold")]),
        7: ("Prevalence", 2, "Model", [col(s, items=["Rule", "Training"]) for s in PREV]
            + [col("RobustAt", items=["First", "Second", "Third", "Fourth", "Fifth", "Sixth"]), None])}, (), None),
    "results/practicality/practicality.md": ("PR", {
        0: ("Cost", 4, "Model", [col("TrainingGpuHours"), col("Scoring"), col("Hosted")]),
        1: ("TopOne", 2, "Model", PR_BUDGET), 2: ("TopFive", 2, "Model", PR_BUDGET),
        3: ("TopTen", 2, "Model", PR_BUDGET),
        4: ("IdoftNonFlaky", 2, "Model", [col("PerHundred"), col("Recall"), col("FlaggedPerFound")]),
        5: ("CoverageFlakeBench", 2, "Model", [col("AtHalf"), col("AtOne"), col("AtTwo")]),
        6: ("CoverageIdoft", 2, "Model", [col("AtFive"), col("AtTen")])}, (), None),
    "results/combined_baseline/combined_baseline.md": ("COne", {
        0: ("Primary", 1, "Model", [None, None, None, K, col("HolmP"), None, None, col("Tost"), None]),
        1: ("Relabelled", 1, "Model", [None, None, None, K, col("HolmP"), None, None, col("Tost"), None])},
        (), None),
    "results/equivalence/equivalence.md": ("ATwentyThree", {
        i: (stem, 1, "Comparison", [col("Diff"), col("Ninety"), col("NinetyFive"), col("Sesoi"), None])
        for i, stem in enumerate(("EOne", "ETwo", "EThree", "ESixFlakeBench", "EFive", "ESixReproFlake", "EFour"))},
        (), None),
    "results/root_cause/root_cause.md": ("ATwentyEight", {
        0: ("Regex", 1, "IDoFT category group", [col("NothingVisible"), col("CueVisible")]),
        1: ("PoolRegexMean", 1, "Model", A28), 2: ("PoolRegexRecall", 1, "Model", A28),
        3: ("PoolCategoryMean", 1, "Model", A28), 4: ("PoolCategoryRecall", 1, "Model", A28),
        5: ("FixRegexMean", 1, "Model", A28), 6: ("FixRegexRecall", 1, "Model", A28),
        7: ("FixCategoryMean", 1, "Model", A28), 8: ("FixCategoryRecall", 1, "Model", A28),
        9: ("IDGroup", 1, "Model", [col("MeanPlatt"), col("Recall")])}, (), None),
    "results/cue_validation/cue_validation.md": ("CTwo", {
        0: ("Primary", 2, "FlakeBench label", C2_COUNTS),
        1: ("PrimaryNothing", 1, "FlakeBench label", [col("Tests"), col("Share")]),
        2: ("PrimaryCues", 1, "FlakeBench label", C2_CUES),
        3: ("All", 2, "FlakeBench label", C2_COUNTS),
        4: ("AllNothing", 1, "FlakeBench label", [col("Tests"), col("Share")]),
        5: ("AllCues", 1, "FlakeBench label", C2_CUES)}, (), None),
    "results/rerun_noise/rerun_noise.md": ("AFourteen", {
        0: ("Proposed", 2, "SESOI key", [col("Start"), col("Pairs"), col("LargestD"), col("Sigma"),
                                         col("BandMeans"), col("BandSingle"), col("JevLargest"), col("Proposed")]),
        1: ("ByDataset", 2, "SESOI key", [col("Pairs"), col("LargestD"), col("Sigma"), col("BandMeans"),
                                          col("Proposed")]),
        4: ("JevRepeat", 3, "Table", [col("RunOne"), col("RunTwo"), col("D")])}, (), None),
    "results/prevalence/prevalence.md": ("RQThreeA", {
        0: ("EceAll", 2, "Model", [col(s) for s in PREV]),
        1: ("EceFlakyOnly", 2, "Model", [col(s) for s in PREV]),
        2: ("BrierSkill", 2, "Model", [col(s) for s in PREV]),
        3: ("Gap", 2, "Model", [col(s) for s in PREV]),
        4: ("EmPrior", 1, "Model", [col(s) for s in PREV]),
        5: ("Robust", 2, "Model", [col("EceAll", ratio=("Robust", "Seeds")),
                                   col("EceFlakyOnly", ratio=("Robust", "Seeds"))])}, (), PRELIMINARY),
    "results/idoft_transfer/transfer.md": ("RQThreeB", {
        0: ("Primary", 1, "Model", X8), 1: ("PrimaryReference", 1, "Reference", X8_REF),
        2: ("AllTests", 1, "Model", X8), 3: ("AllTestsReference", 1, "Reference", X8_REF),
        4: ("NoIdentical", 1, "Model", X8), 5: ("NoIdenticalReference", 1, "Reference", X8_REF)},
        (r" \(CI > 0: (?:0/)*0 of \d\)",), PRELIMINARY),   # every per-part seed count with CI above zero is 0
}


# Rows left out on purpose: Brier skill values these reports print on the pooled share. W step 5 put every cited
# binary Brier skill under A17's rule (`scripts/final_brier_rule.py`); the rescored values are their own macros, and these
# report copies would put the superseded reference back into numbers.tex (tests/test_final_brier_rule.py guards it).
SKIP_ROWS = {("results/rerun_noise/rerun_noise.md", 4): r"Brier skill",           # Jev's repeat, Brier skill rows
             ("results/equivalence/equivalence.md", 6): r"Brier skill"}           # E4, the context Brier skill rows


def tables_in(text):
    """[(header cells, [row cells])] for every Markdown table, in order."""
    lines, out, i = text.splitlines(), [], 0
    while i < len(lines):
        if lines[i].startswith("|") and i + 1 < len(lines) and re.match(r"^\|[-| :]+\|$", lines[i + 1]):
            rows, j = [], i + 2
            while j < len(lines) and lines[j].startswith("|"):
                rows.append(cells(lines[j]))
                j += 1
            out.append((cells(lines[i]), rows))
            i = j
        else:
            i += 1
    return out


def cells(line):
    return [c.strip() for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]


def clean(text):
    return text.replace("**", "").replace("⚑", "").replace("`", "").strip().strip("*").strip()


def label_parts(text, macro_name):
    t = clean(text)
    if t in LABEL:
        return LABEL[t]
    t = re.sub(r"\s+−\s+", " Minus ", t)
    pieces = [p.strip() for p in re.split(r" / |, ", t)]
    out = []
    for p in pieces:
        sub = [s.strip() for s in p.split(" Minus ")]
        out.append("Minus".join(LABEL[s] if s in LABEL else macro_name(inline(s)) for s in sub))
    return "".join(out)


def inline(s):
    """Known model names inside a longer label replaced by their name parts (longest first)."""
    for k in sorted((k for k in LABEL if len(k) > 4 and re.search(r"[A-Z]", k)), key=len, reverse=True):
        s = s.replace(k, " " + LABEL[k] + " ")
    return re.sub(r"\d{3,}", lambda m: " ".join(m.group(0)), s)      # "100" -> "1 0 0", spelled digit by digit


def items_of(cell):
    if " / " in cell:
        return cell.split(" / ")
    if re.fullmatch(rf"{NUM}%(?:, {NUM}%)+", cell):
        return cell.split(", ")
    return [cell]


def cell_macros(put, name, key, cell, spec, notes):
    """Macros for one cell of a listed column; stops unless every item matches the grammar."""
    for pattern in notes:
        cell = re.sub(pattern, "", cell)
    cell = clean(cell).replace("$", "")
    if not re.search(r"\d", cell):
        if cell == "none":
            put(name, "none", key)
        return
    items = items_of(cell)
    names = spec["items"]
    if len(items) > 1 and (names is None or len(items) > len(names)):
        raise SystemExit(f"reports: {len(items)} items in {cell!r} but names {names}")
    for k, item in enumerate(items):
        iname = name + (names[k] if names else "")
        ikey = f"{key}/item{k}"
        if item == "none":
            put(iname, "none", ikey)
            continue
        m = INTERVAL.match(item) or RATIO.match(item) or ITEM.match(item)
        if not m:
            raise SystemExit(f"reports: item outside the grammar: {item!r} in {cell!r}")
        g = m.groupdict()
        for suffix, group in PART:
            if g.get(group) is None:
                continue
            if group in ("above", "below"):
                suffix = spec["ratio"][0 if group == "above" else 1]
            put(iname + suffix, g[group], f"{ikey}/{group}")


def report_macros(read, macro_name, entry):
    """{name: entry} for every listed column of every listed table. read(path) gives a report's text;
    entry(value, source, key, rule_note) builds an entry."""
    out = {}
    for path, (stem, tables, notes, rule_note) in REPORTS.items():
        found = tables_in(read(path))

        def put(name, value, key):
            if name in out:
                raise SystemExit(f"reports: macro name used twice: {name}")
            out[name] = entry(value, path, key, rule_note)

        for t, (tstem, nlab, first, cols, *split) in tables.items():
            if t >= len(found):
                raise SystemExit(f"reports: {path} has no table {t}")
            header, rows = found[t]
            if clean(header[0]) != first or len(header) != nlab + len(cols):
                raise SystemExit(f"reports: {path} table {t} header changed: {header}")
            block = ""
            if split:                                              # two blocks with repeated labels
                block, second, starts = split[0]
                if not any(re.search(starts, r[0]) for r in rows):
                    raise SystemExit(f"reports: {path} table {t} has no row starting block {second}")
            skip = SKIP_ROWS.get((path, t))
            if skip and not any(re.search(skip, " ".join(r[:nlab])) for r in rows):
                raise SystemExit(f"reports: {path} table {t} has no row to skip for {skip!r}")
            for i, row in enumerate(rows):
                if len(row) != len(header):
                    raise SystemExit(f"reports: {path} table {t} row {i} has {len(row)} cells")
                if skip and re.search(skip, " ".join(row[:nlab])):
                    continue
                if split and re.search(split[0][2], row[0]):
                    block = split[0][1]
                label = block + "".join(label_parts(c, macro_name) for c in row[:nlab])
                for j, spec in enumerate(cols):
                    if spec is None:
                        continue
                    cell_macros(put, macro_name("Rep", stem, tstem, label, spec["name"]),
                                f"table{t}/row{i}/col{nlab + j}", row[nlab + j], spec, notes)
    return out
