"""Write-up W (step 2): the A-task headline figures `scripts/final_numbers.py` turns into macros.

Project decision 2026-11-11: "Full list" (the figures each A task's log entry states as its results, as proposed in W step 2),
"Compute in final_numbers" (counts, sums, minima and maxima over named keys) and "List them, no macro" (figures with
no JSON source). Data only; `final_numbers.py` reads `SPEC` and `NO_SOURCE`.

Each entry names its task, the macro's name after "A<task>", the saved JSON file, the key, and the format (see
`final_numbers.fmt`): "3" decimals, "+3" signed, "%1" times 100, "d" an integer, "<3" an upper bound. A key is a
"/"-joined string, or a list when one of its segments contains "/". A key that runs through a list position carries a
`pin`: the row's own id fields, checked before the value is read. An aggregate names its `rule` and the number of
values `n` its pattern must reach.

Left out on purpose (W step 2 rules): a figure already in N1's ledger, C1, C2 or PR (where the ledger holds only the
point, only the interval ends are added); a value already taken from another task (one source per value); A1 (shared
material only), A19, A32 and A34 (no numeric headline); A4/A6 figures superseded by N2 are read as the JSON holds
them (N2's values).
"""

SPEC = []
D = ""


def v(task, name, file, key, fmt, pin=None):
    SPEC.append({"task": task, "name": name, "file": D + file, "key": key, "fmt": fmt, "pin": pin})


def iv(task, name, file, base, fmt, ends=("point", "lo", "hi"), pin=None):
    """An interval: the point, Lo and Hi, each read at base + "/" + its end (ends may be "ci95/0" and the like)."""
    for suffix, end in zip(("", "Lo", "Hi"), ends):
        key = base + [end] if isinstance(base, list) else f"{base}/{end}"
        v(task, name + suffix, file, key, fmt, pin)


def agg(task, name, file, rule, key, n, fmt):
    SPEC.append({"task": task, "name": name, "file": D + file, "key": key, "fmt": fmt, "rule": rule, "n": n,
                 "pin": None})


# ---------------------------------------------------------------- A2: ReproFlake ranking on ID/OD/TD macro-F1
F = "results/reproflake_idodtd/reproflake_idodtd.json"
for m, nm in (("Kev-4B", "Kev"), ("Jev", "Jev"), ("Clef", "Clef"), ("Clef-flash", "ClefFlash")):
    v("A2", f"{nm}RawIdodtd", F, f"margins/raw/{m}/idodtd/value/point", "3")
    v("A2", f"{nm}BctsIdodtd", F, f"margins/bcts/{m}/idodtd/value/point", "3")
iv("A2", "KevMinusJevBcts", F, "pairs/bcts/Jev/idodtd/diff", "+3")
v("A2", "KevMinusJevBctsSeedsAhead", F, "pairs/bcts/Jev/idodtd/k_ahead", "d")
v("A2", "KevMinusJevBctsSeedsBehind", F, "pairs/bcts/Jev/idodtd/k_behind", "d")
v("A2", "IdodtdDrawnFloor", F, "floors/idodtd_drawn", "3")
agg("A2", "RawShareLostLo", F, "min", "margins/raw/*/idodtd/share_lost/point", 7, "2")   # 7 with FL (FL release)
agg("A2", "RawShareLostHi", F, "max", "margins/raw/*/idodtd/share_lost/point", 7, "2")
iv("A2", "KevBctsShareLost", F, "margins/bcts/Kev-4B/idodtd/share_lost", "2")
iv("A2", "JevBctsShareLost", F, "margins/bcts/Jev/idodtd/share_lost", "2")
v("A2", "JevBctsNioFoldOneF", F, "nio_per_fold/Jev/bcts/1/f1", "3")
v("A2", "JevBctsNioFoldOnePredicted", F, "nio_per_fold/Jev/bcts/1/predicted", "d")

# ---------------------------------------------------------------- A3: paired tests among the top models (rerun)
F = "results/top_pairs/top_pairs.json"
T = "tables/fb_det_auprc/bcts/"
v("A3", "KevBctsAuprc", F, T + "0/a_value", "3", {T + "0/a": "Kev-4B"})
v("A3", "JevBctsAuprc", F, T + "0/b_value", "3", {T + "0/b": "Jev"})
v("A3", "ClefBctsAuprc", F, T + "1/b_value", "3", {T + "1/b": "Clef"})
v("A3", "ClefFlashBctsAuprc", F, T + "2/b_value", "3", {T + "2/b": "Clef-flash"})
pin = {T + "0/a": "Kev-4B", T + "0/b": "Jev"}
iv("A3", "KevMinusJevBcts", F, T + "0/diff", "+3", pin=pin)
v("A3", "KevMinusJevBctsSeedsAhead", F, T + "0/k_ahead", "d", pin)
v("A3", "KevMinusJevBctsHolm", F, T + "0/p_holm", "3", pin)
v("A3", "KevMinusClefFlashBcts", F, T + "2/diff/point", "+3", {T + "2/a": "Kev-4B", T + "2/b": "Clef-flash"})
v("A3", "KevMinusJevRaw", F, "tables/fb_det_auprc/raw/0/diff/point", "+3",
  {"tables/fb_det_auprc/raw/0/a": "Kev-4B", "tables/fb_det_auprc/raw/0/b": "Jev"})
v("A3", "ClefFlashBehindMacroFOneLo", F, "tables/fb_macro_f1/bcts/5/diff/point", "+2",
  {"tables/fb_macro_f1/bcts/5/a": "Clef", "tables/fb_macro_f1/bcts/5/b": "Clef-flash"})
v("A3", "ClefFlashBehindMacroFOneHi", F, "tables/fb_macro_f1/bcts/2/diff/point", "+2",
  {"tables/fb_macro_f1/bcts/2/a": "Kev-4B", "tables/fb_macro_f1/bcts/2/b": "Clef-flash"})
v("A3", "ClefFlashBehindTopOneLo", F, "tables/fb_top1/bcts/5/diff/point", "+2",
  {"tables/fb_top1/bcts/5/a": "Clef", "tables/fb_top1/bcts/5/b": "Clef-flash"})
v("A3", "ClefFlashBehindTopOneHi", F, "tables/fb_top1/bcts/4/diff/point", "+2",
  {"tables/fb_top1/bcts/4/a": "Jev", "tables/fb_top1/bcts/4/b": "Clef-flash"})
G = "groups/tables/fb_macro_f1/"
v("A3", "GroupPairs", F, G + "raw/verdict/top_minus_laya/pairs", "d")
v("A3", "GroupRawAhead", F, G + "raw/verdict/top_minus_laya/ahead_holm", "d")
v("A3", "GroupBctsAhead", F, G + "bcts/verdict/top_minus_laya/ahead_holm", "d")
iv("A3", "ClefFlashMinusRlcdBcts", F, G + "bcts/rows/6/diff", "+3",
   pin={G + "bcts/rows/6/a": "Clef-flash", G + "bcts/rows/6/b": "RLCD Laya-512"})

# ---------------------------------------------------------------- A4: one Clef detection score (N2's values)
F = "results/clef_score/clef_score.json"
iv("A4", "ClefFoldAuprc", F, "values/fold_auprc", "3")
v("A4", "ClefPooledAuprc", F, "values/pooled_auprc/point", "3")
v("A4", "ClefTopOnePerHundred", F, "values/top1_per_100/point", "1")
v("A4", "ClefTopFivePerHundred", F, "values/top5_per_100/point", "1")
v("A4", "ClefTopTenPerHundred", F, "values/top10_per_100/point", "1")
v("A4", "ClefAurcRaw", F, "values/decisions_aurc/raw", "4")
v("A4", "ClefAurcPlatt", F, "values/decisions_aurc/platt", "4")

# ---------------------------------------------------------------- A5: corrections to the first preliminary analysis
F = "results/detection_corrected/detection.json"
v("A5", "KevMinusRlcdSeedFortyTwo", F, "kev_minus_rlcd/42/point", "+3")
iv("A5", "KevMinusRlcdSeedFortyThree", F, "kev_minus_rlcd/43", "+3")
v("A5", "KevMinusRlcdSeedFortyFour", F, "kev_minus_rlcd/44/point", "+3")
iv("A5", "RlcdMinusSurface", F, "flakebench/RLCD Laya-512/minus Length + surface features/diff", "+3")

# ---------------------------------------------------------------- A6: decision value at realistic failure shares
F = "results/decision_shares/decision_shares.json"
KB, CL, CF, JV, LO = ("Kev-4B (binary head)", "Clef (six-way P(flaky))", "Clef-flash (six-way P(flaky))",
                      "Jev (six-way P(flaky))", "Length-only")
SHARES = (("0.034", "AtThreePointFour"), ("0.1", "AtTen"), ("0.25", "AtTwentyFive"), ("0.5", "AtFifty"),
          ("0.75", "AtSeventyFive"))
for s, nm in SHARES[2:]:
    v("A6", f"KevBreakEven{nm}", F, f"cost/{s}/{KB}/break_even", "0")
for m, nm in ((CL, "Clef"), (CF, "ClefFlash"), (JV, "Jev"), (LO, "Length")):
    v("A6", f"{nm}BreakEvenAtSeventyFive", F, f"cost/0.75/{m}/break_even", "0")
for m, nm in ((KB, "Kev"), (CL, "Clef"), (JV, "Jev"), (CF, "ClefFlash")):
    iv("A6", f"{nm}SavingTenTimes", F, f"cost/0.75/{m}/10x/saving", "+1")
v("A6", "LengthSavingTenTimes", F, f"cost/0.75/{LO}/10x/saving/point", "+1")
iv("A6", "KevTopFiveFpr", F, f"budgets/{KB}/top5/fpr", "3")
agg("A6", "TopFiveFprLo", F, "min", "budgets/*/top5/fpr/point", 11, "3")   # 11 with FL (FL release)
agg("A6", "TopFiveFprHi", F, "max", "budgets/*/top5/fpr/point", 11, "3")
for s, nm in SHARES:
    v("A6", f"KevPrecision{nm}", F, f"budgets/{KB}/top5/precision/{s}/point", "%0")
    v("A6", f"LengthPrecision{nm}", F, f"budgets/{LO}/top5/precision/{s}/point", "%0")
v("A6", "TopHundredNonFlakyLo", F, "top100_kev4b_binary_nonflaky/mean/lo", "d")
v("A6", "TopHundredNonFlakyHi", F, "top100_kev4b_binary_nonflaky/mean/hi", "d")

# ---------------------------------------------------------------- A7: Kev-4B's six-way head against the baselines
F = "results/sixway_head/sixway_head.json"
B = "results/Kev-4B (six-way head)/Length + surface features/"
iv("A7", "SixWayMinusSurfaceFold", F, B + "auprc_fold/diff", "+3")
v("A7", "SixWayMinusSurfaceFoldSeedsAhead", F, B + "auprc_fold/k_ahead", "d")
iv("A7", "SixWayMinusSurfacePooled", F, B + "auprc_pooled/diff", "+3")
iv("A7", "SixWayMinusSurfaceTopFive", F, B + "top5_per_100/diff", "+1")
iv("A7", "SixWayMinusSurfaceTopTen", F, B + "top10_per_100/diff", "+1")
v("A7", "SixWayMinusSurfaceTopOne", F, B + "top1_per_100/diff/point", "+1")
iv("A7", "SixWayMinusLengthFold", F, "results/Kev-4B (six-way head)/Length-only/auprc_fold/diff", "+3")

# ---------------------------------------------------------------- A8: seed verdicts for F6's budget differences
F = "results/budget_seeds/budget_seeds.json"
iv("A8", "ClefMinusSurfaceTopFive", F, f"differences/{CL}/Length + surface features/top5_per_100/diff", "+1")
iv("A8", "JevMinusSurfaceTopFive", F, f"differences/{JV}/Length + surface features/top5_per_100/diff", "+1")
iv("A8", "JevMinusSurfaceTopTen", F, f"differences/{JV}/Length + surface features/top10_per_100/diff", "+1")
for m in ("Clef", "Jev"):
    for arm, nm in (("raw", "Raw"), ("bcts", "Bcts")):
        for end, sfx in (("lo", "Lo"), ("hi", "Hi")):
            v("A8", f"{m}FirstGuess{nm}{sfx}", F, f"top1_categorization/{m}/{arm}/{end}", "%0")

# ---------------------------------------------------------------- A9: detection AUPRC, pooled beside fold-averaged
F = "results/fold_detection/fold_detection.json"
M = "flakebench/models/"
v("A9", "LengthFoldAuprc", F, M + "Length-only/values/auprc_fold/point", "3")
v("A9", "KevMinusLengthFoldLo", F, M + "Kev-4B (binary head)/minus Length-only/auprc_fold/diff/lo", "+3")
v("A9", "KevMinusLengthFoldHi", F, M + "Kev-4B (binary head)/minus Length-only/auprc_fold/diff/hi", "+3")
v("A9", "CodeBERTFoldAuprc", F, M + "CodeBERT CE/values/auprc_fold/point", "3")
iv("A9", "CodeBERTMinusLengthFold", F, M + "CodeBERT CE/minus Length-only/auprc_fold/diff", "+3")
v("A9", "CodeBERTMinusLengthFoldSeedsAhead", F, M + "CodeBERT CE/minus Length-only/auprc_fold/k_ahead", "d")
v("A9", "CodeBERTMinusLengthPooled", F, M + "CodeBERT CE/minus Length-only/auprc_pooled/diff/point", "+3")
v("A9", "KevIdoftNonFlakyAuprc", F, "idoft/models/Kev-4B/values/nf_auprc_fold/point", "3")
v("A9", "RandomIdoftNonFlakyAuprc", F, "idoft/random/nf_auprc_fold", "3")
agg("A9", "VerdictsChanged", F, "count", [("flakebench", "idoft"), "models", "*", "*", "verdict_changes"], 34, "d")   # 34 with FL

# ---------------------------------------------------------------- A10: one floor rule on both datasets
F = "results/one_floor/one_floor.json"
v("A10", "FlakeBenchMajorityFloor", F, "floors/FlakeBench flaky-only macro-F1/majority", "3")
v("A10", "IdodtdMajorityFloor", F, ["floors", "ReproFlake ID/OD/TD macro-F1", "majority"], "3")
v("A10", "MappedFlakeBenchMajorityFloor", F, ["floors", "FlakeBench, category transfer's mapped ID/OD/TD", "majority"], "3")
for m, nm in (("Kev-4B", "Kev"), ("Clef", "Clef"), ("Clef-flash", "ClefFlash"), ("Jev", "Jev")):
    v("A10", f"{nm}MappedRawShareLost", F, f"mapped/raw/{m}/share_lost", "2")
v("A10", "KevMappedBctsShareLost", F, "mapped/bcts/Kev-4B/share_lost", "2")
HOSTED = ("Clef", "Clef-flash", "Jev")
agg("A10", "HostedMappedBctsShareLostLo", F, "min", ["mapped", "bcts", HOSTED, "share_lost"], 3, "2")
agg("A10", "HostedMappedBctsShareLostHi", F, "max", ["mapped", "bcts", HOSTED, "share_lost"], 3, "2")

# ---------------------------------------------------------------- A11: E9 at IDoFT's base rate
F = "results/fix_category_twins/fix_category_twins.json"
K = "models/Kev-4B/rows/"
iv("A11", "KevMatchedTpr", F, K + "(all FlakyFix-matched)/tpr", "%0")
iv("A11", "KevTwinFpr", F, K + "(all FlakyFix-matched)/twin_fpr", "%0")
v("A11", "KevNonFlakyFpr", F, K + "(all IDoFT non-flaky)/fpr/point", "%0")
OTHERS = ("FlakyLens focal", "CE-only Laya-512", "RLCD Laya-512")
for rule, sfx in (("min", "Lo"), ("max", "Hi")):
    agg("A11", f"OthersTwinFpr{sfx}", F, rule, ["models", OTHERS, "rows", "(all FlakyFix-matched)", "twin_fpr",
                                                "point"], 3, "%0")
    agg("A11", f"OthersNonFlakyFpr{sfx}", F, rule, ["models", OTHERS, "rows", "(all IDoFT non-flaky)", "fpr",
                                                    "point"], 3, "%0")
iv("A11", "ChangeConditionTwinFpr", F, K + "change_condition/twin_fpr", "2")
iv("A11", "ChangeConditionGap", F, K + "change_condition/pair_gap", "+2")
iv("A11", "ChangeAssertionTwinFpr", F, K + "change_assertion/twin_fpr", "2")
v("A11", "ChangeAssertionGap", F, K + "change_assertion/pair_gap/point", "+2")
iv("A11", "KevMatchedMinusRest", F, "models/Kev-4B/flakyfix_minus_rest", "+2")
v("A11", "Twins", F, "groups/(all FlakyFix-matched)/n_twins", "d")

# ---------------------------------------------------------------- A12: category transfer without the overlap
F = "results/transfer_overlap/transfer_overlap.json"
for arm, nm in (("overlap", "NoOverlap"), ("shared_repositories", "NoSharedRepos")):
    S = f"arms/{arm}/flakebench_to_reproflake/models/Kev-4B/summary/raw/"
    v("A12", f"{nm}Transfer", F, S + "transfer/macro_f1/mean", "3")
    v("A12", f"{nm}MinusFloor", F, S + "transfer_minus_floor/point_mean", "+3")
    v("A12", f"{nm}MinusInDataset", F, S + "transfer_minus_in_dataset/point_mean", "+3")
v("A12", "NoSharedReposMajorityFloor", F, "arms/shared_repositories/flakebench_to_reproflake/floors/majority", "3")
for arm, nm in (("all", "All"), ("overlap", "NoOverlap"), ("shared_repositories", "NoSharedRepos")):
    v("A12", f"{nm}BctsMinusFloor", F,
      f"arms/{arm}/flakebench_to_reproflake/models/Kev-4B/summary/bcts/transfer_minus_floor/point_mean", "+3")
    v("A12", f"{nm}BackMinusFloor", F,
      f"arms/{arm}/reproflake_to_flakebench/models/Kev-4B/summary/raw/transfer_minus_floor/point_mean", "+3")
v("A12", "OverlapReproFlakeTests", F, "counts/overlap/reproflake/tests", "d")
v("A12", "OverlapReproFlakeOD", F, "counts/overlap/reproflake/by_category/OD", "d")
v("A12", "OverlapReproFlakeID", F, "counts/overlap/reproflake/by_category/ID", "d")
v("A12", "OverlapFlakeBenchTests", F, "counts/overlap/flakebench/tests", "d")
v("A12", "SharedReposReproFlakeTests", F, "counts/shared_repositories/reproflake/tests", "d")
v("A12", "SharedReposFlakeBenchTests", F, "counts/shared_repositories/flakebench/tests", "d")
agg("A12", "SharedRepos", F, "len", "counts/shared_repositories/repositories", 1, "d")

# ---------------------------------------------------------------- A13: intervals with seeds
F = "results/two_level/two_level.json"
agg("A13", "Verdicts", F, "sum", "summary/*/verdicts", 5, "d")
agg("A13", "Changed", F, "sum", "summary/*/changed", 5, "d")
v("A13", "WidthRatioAEight", F, "summary/budget_seeds/median_width_ratio", "2")
v("A13", "WidthRatioT", F, "summary/category_transfer/median_width_ratio", "2")
iv("A13", "JevContextBrierSkill", F, "changed/5", "+3", ends=("point", "new/lo", "new/hi"),
   pin={"changed/5/label": "Context idoft, Jev context minus test only, brier_skill, Platt"})

# ---------------------------------------------------------------- A14: rerun noise and the smallest meaningful difference
F = "results/rerun_noise/rerun_noise.json"
for key, nm in (("fb_auprc | flakebench", "FlakeBenchAuprc"), ("idoft_auprc | idoft", "IdoftAuprc"),
                ("macro_f1 | flakebench", "FlakeBenchMacroF"), ("macro_f1 | reproflake", "ReproFlakeMacroF"),
                ("topk | flakebench", "FlakeBenchTopOne"), ("topk | reproflake", "ReproFlakeTopOne")):
    v("A14", f"Threshold{nm}", F, f"per_table/{key}/proposed", "2")
v("A14", "ThresholdBrierSkill", F, "keys/brier_skill/proposed", "2")
v("A14", "ThresholdPerHundred", F, "keys/per_100/proposed", "d")
v("A14", "JevRepeatIdoftAuprc", F, "keys/idoft_auprc/jev/max_abs", "3")
v("A14", "JevRepeatBrierSkill", F, "keys/brier_skill/jev/max_abs", "3")
v("A14", "JevRepeatMacroF", F, "keys/macro_f1/jev/max_abs", "3")

# ---------------------------------------------------------------- A15: borderline intervals at 10,000 resamples
F = "results/borderline/borderline.json"
agg("A15", "Borderline", F, "sum", "summary/*/borderline", 5, "d")
agg("A15", "NotStable", F, "sum", "summary/*/not_stable", 5, "d")
agg("A15", "NotStableNotBorderline", F, "sum", "summary/*/not_stable_not_borderline", 5, "d")
for part, nm in (("margins", "SOne"), ("sensitivities", "STwo"), ("budget_seeds", "AEight"), ("context", "FSeven"),
                 ("category_transfer", "T")):
    v("A15", f"NotStable{nm}", F, f"summary/{part}/not_stable", "d")
v("A15", "MonteCarloSe", F, "median_mcse_borderline", "4")
agg("A15", "MovesPublishedRule", F, "count_ne:published:at_10000", "not_stable/*/stability/old", 33, "d")   # 33 not stable with FL
agg("A15", "MovesTwoLevelRule", F, "count_ne:published:at_10000", "not_stable/*/stability/new", 33, "d")

# ---------------------------------------------------------------- A16: FlakeBench categorization baselines
F = "results/category_baselines/category_baselines.json"
CI = ("point", "ci95/0", "ci95/1")
for b, nm in (("length", "Length"), ("length_surface", "Surface")):
    iv("A16", f"{nm}MacroF", F, f"tables/{b}/f4/macro_f1", "3")
    iv("A16", f"{nm}TopOne", F, f"tables/{b}/f6/top1", "3")
    iv("A16", f"{nm}MacroFOverFloor", F, f"differences/{b}|floor|macro_f1", "+3", ends=CI)
    iv("A16", f"KevMinus{nm}MacroF", F, f"differences/Kev-4B|raw|{b}|macro_f1", "+3", ends=CI)
    v("A16", f"KevMinus{nm}TopOne", F, f"differences/Kev-4B|raw|{b}|top1/point", "+3")
    iv("A16", f"KevBctsMinus{nm}TopOne", F, f"differences/Kev-4B|bcts|{b}|top1", "+3", ends=CI)
    v("A16", f"KevBctsMinus{nm}TopOneSeedsAhead", F, f"differences/Kev-4B|bcts|{b}|top1/k_ahead", "d")
agg("A16", "TrainFlakyPerFoldLo", F, "min", "train_flaky_per_fold/*", 4, "d")
agg("A16", "TrainFlakyPerFoldHi", F, "max", "train_flaky_per_fold/*", 4, "d")

# ---------------------------------------------------------------- A17: metric definitions checked in code
F = "results/metric_definitions/brier.json"
for i, m, nm in ((31, "Jev", "Jev"), (19, "Kev-4B", "Kev"), (23, "Clef", "Clef"), (27, "Clef-flash", "ClefFlash"),
                 (3, "CodeBERT CE", "CodeBERT"), (7, "FlakyLens focal", "FlakyLens"), (11, "RLCD Laya-512", "Rlcd"),
                 (15, "CE-only Laya-512", "CeOnly")):
    v("A17", f"{nm}BctsBrierSkill", F, f"rows/{i}/point", "+3",
      {f"rows/{i}/key": ["reproflake_scores", "reproflake", m, "bcts", "rule", "level"]})
v("A17", "LengthBrierSkill", F, "rows/33/point", "+3",
  {"rows/33/key": ["reproflake_scores", "reproflake", "Length-only", "raw", "rule", "level"]})
for end, sfx in (("lo", "Lo"), ("hi", "Hi")):
    v("A17", f"KevBctsBrierSkillProject{sfx}", F, f"rows/19/old/{end}", "+3",
      {"rows/19/key": ["reproflake_scores", "reproflake", "Kev-4B", "bcts", "rule", "level"]})
v("A17", "SignFlips", "results/metric_definitions/metric_definitions.json", "brier/sign_flips", "d")
pin = {"differences/1/base": ["context", "reproflake", "Kev-4B", "bcts", "context"]}
iv("A17", "KevContextBrierSkill", F, "differences/1", "+3", ends=("rule_point", "rule_ci90_old/0", "rule_ci90_old/1"),
   pin=pin)
v("A17", "JevContextBrierSkill", F, "differences/3/rule_point", "+3",
  {"differences/3/base": ["context", "reproflake", "Jev", "bcts", "context"]})
iv("A17", "JevSentenceBrierSkill", F, "differences/13", "+3",
   ends=("rule_point", "rule_ci90_old/0", "rule_ci90_old/1"),
   pin={"differences/13/base": ["context", "reproflake", "Jev", "raw", "sentence"]})
agg("A17", "VerdictMoves", "results/metric_definitions/metric_definitions.json", "len", "brier/verdict_changes", 1, "d")
agg("A17", "PrevalenceRobust", "results/metric_definitions/metric_definitions.json", "count", "prevalence/*/robust", 30, "d")
agg("A17", "PrevalenceRows", "results/metric_definitions/metric_definitions.json", "len", "prevalence", 1, "d")
F = "results/metric_definitions/mcc.json"
FB = "datasets/flakebench/models/"
for m, nm in (("Kev-4B (six-way head)", "KevSixWay"), ("Kev-4B (binary head)", "KevBinary"),
              ("Jev (six-way P(flaky))", "Jev"), ("Length-only", "Length")):
    v("A17", f"{nm}Mcc", F, f"{FB}{m}/summary/threshold_fold_mean/mean", "3")
v("A17", "KevBinaryMccTopFive", F, FB + "Kev-4B (binary head)/summary/budget_pooled/mean", "3")
v("A17", "LengthMccTopFive", F, FB + "Length-only/summary/budget_pooled/mean", "3")
v("A17", "KevIdoftMcc", F, "datasets/idoft/models/Kev-4B/summary/threshold_fold_mean/mean", "3")
for rule, sfx in (("min", "Lo"), ("max", "Hi")):
    agg("A17", f"HostedIdoftMcc{sfx}", F, rule,
        ["datasets", "idoft", "models", HOSTED, "summary", "threshold_fold_mean", "mean"], 3, "3")

# ---------------------------------------------------------------- A18: risk-coverage references
F = "results/risk_coverage/risk_coverage.json"
S = "flakebench/summary/"
v("A18", "KevRawCoverage", F, S + "Kev-4B/raw/coverage_at_0.01/mean", "3")
v("A18", "KevRawCoverageSd", F, S + "Kev-4B/raw/coverage_at_0.01/sd", "3")
v("A18", "KevPlattCoverage", F, S + "Kev-4B/platt/coverage_at_0.01/mean", "3")
v("A18", "KevPlattCoverageSd", F, S + "Kev-4B/platt/coverage_at_0.01/sd", "3")
v("A18", "JevPlattCoverage", F, S + "Jev/platt/coverage_at_0.01/mean", "3")
v("A18", "CodeBERTRawCoverage", F, S + "CodeBERT CE/raw/coverage_at_0.01/mean", "3")
v("A18", "LengthCoverage", F, "flakebench/length_only/coverage_at_0.01", "3")
for r, nm in (("0.05", "Five"), ("0.1", "Ten")):
    v("A18", f"KevIdoftCoverage{nm}", F, f"idoft/summary/Kev-4B/raw/coverage_at_{r}/mean", "3")
    v("A18", f"LengthIdoftCoverage{nm}", F, f"idoft/length_only/coverage_at_{r}", "3")
v("A18", "IdoftMajorityError", F, "idoft/majority_error", "3")

# ---------------------------------------------------------------- A20: near-duplicates across folds
F = "results/near_duplicates/near_duplicates.json"
v("A20", "Threshold", F, "threshold", "1")
A = "datasets/flakebench/across/"
v("A20", "FlakeBenchPairs", F, A + "pairs", "d")
v("A20", "FlakeBenchTests", F, A + "tests", "d")
v("A20", "FlakeBenchNonFlakyPairs", F, A + "non_flaky_non_flaky", "d")
v("A20", "FlakeBenchFlakyPairs", F, A + "flaky_flaky", "d")
v("A20", "FlakeBenchHubTokens", F, A + "hubs/0/tokens", "d")
for d, nm in (("idoft", "Idoft"), ("reproflake", "ReproFlake"), ("flakebench", "FlakeBench")):
    if d != "flakebench":
        v("A20", f"{nm}Pairs", F, f"datasets/{d}/across/pairs", "d")
    v("A20", f"{nm}PairsLooser", F, f"datasets/{d}/across_context/0.8/pairs", "d")
    agg("A20", f"{nm}PairsWithinFold", F, "sum",
        ["datasets", d, "pairs", "0.9", ("1-1", "2-2", "3-3", "4-4")], 4, "d")

# ---------------------------------------------------------------- A21: choices made after seeing results
F = "results/posthoc_choices/posthoc_choices.json"
agg("A21", "Rows", F, "len", "rows", 1, "d")
for k, nm in (("test", "TestFold"), ("unlabelled", "Unlabelled"), ("validation", "Validation"),
              ("structure", "Structure"), ("none", "NoResults")):
    v("A21", nm, F, f"summary/{k}", "d")

# ---------------------------------------------------------------- A23: equivalence tests (rerun with A14's thresholds)
F = "results/equivalence/equivalence.json"
for k, nm in (("equivalent", "Equivalent"), ("different", "Different"), ("inconclusive", "Inconclusive")):
    v("A23", nm, F, f"counts/{k}", "d")
agg("A23", "Comparisons", F, "len", "rows", 1, "d")
CI = ("point", "ci95/0", "ci95/1")
iv("A23", "RlcdMinusSurface", F, "rows/4", "+3", ends=CI,      # rows moved by FL's two rows (FL release)
   pin={"rows/4/id": "surface_auprc", "rows/4/what": "RLCD Laya-512 − Length + surface features, FlakeBench"})
iv("A23", "JevContextBrierSkill", F, "rows/43", "+3", ends=CI,
   pin={"rows/43/id": "context", "rows/43/what": "Jev: with context − test only, IDoFT Brier skill (platt)"})
for i, m, nm in ((40, "Kev-4B", "Kev"), (41, "Jev", "Jev")):
    for j, sfx in ((0, "Lo"), (1, "Hi")):
        v("A23", f"{nm}ContextIdoftAuprc{sfx}", F, f"rows/{i}/ci90/{j}", "+3",
          {f"rows/{i}/id": "context", f"rows/{i}/what": f"{m}: with context − test only, IDoFT AUPRC (raw)"})
agg("A23", "FlakeBenchBound", F, "maxabs",
    ["rows", {"id": ("hosted_top1", "top_models"), "sesoi_key": ("fb_macro_f1", "fb_topk")}, "ci90", "*"], 20, "3")
v("A23", "ReproFlakeBound", F, "rows/25/ci90/1", "+3",
  {"rows/25/id": "top_models", "rows/25/sesoi_key": "rf_macro_f1", "rows/25/what": "Kev-4B − Jev, raw"})

# ---------------------------------------------------------------- A24: information and cost per arm
F = "results/information_cost/information_cost.json"


def row24(i, model, dataset, task, arm="test only"):
    return {f"{i}/model": model, f"{i}/dataset": dataset, f"{i}/task": task, f"{i}/arm": arm}


v("A24", "BudgetSmall", F, "0/budget_tokens", "d", row24(0, "CodeBERT CE", "FlakeBench", "detection"))
v("A24", "BudgetKev", F, "3/budget_tokens", "d", row24(3, "Kev-4B", "FlakeBench", "detection"))
for i, model, task, nm in ((0, "CodeBERT CE", "detection", "CodeBERT"), (1, "RLCD Laya-512", "detection", "Laya"),
                           (5, "RLCD Laya-512", "six-way", "LayaSixWay")):
    for k, sfx in (("all", ""), ("flaky", "Flaky")):
        v("A24", f"{nm}Truncated{sfx}", F, f"{i}/truncated/{k}", "%1", row24(i, model, "FlakeBench", task))
TRAINED = ("CodeBERT CE", "FlakyLens focal", "RLCD Laya-512", "CE-only Laya-512")
for d, task, nm in (("IDoFT", "detection", "Idoft"), ("ReproFlake", "four-way", "ReproFlake")):
    for rule, sfx in (("min", "Lo"), ("max", "Hi")):
        agg("A24", f"{nm}Truncated{sfx}", F, rule,
            [{"dataset": d, "task": task, "arm": "test only", "model": TRAINED}, "truncated", "all"], 4, "%0")
v("A24", "KevGpuHours", F, "7/train_gpu_hours_per_run", "2", row24(7, "Kev-4B", "FlakeBench", "six-way"))
v("A24", "KevContextGpuHours", F, "13/train_gpu_hours_per_run", "2",
  row24(13, "Kev-4B", "IDoFT", "detection", "context"))

# ---------------------------------------------------------------- A25: label-noise sensitivity
F = "results/label_noise/label_noise.json"
KB25 = "Kev-4B (binary head)"
for k, nm in (("idoft_flaky", "IdoftFlaky"), ("both_label", "BothLabels"), ("reproflake", "ReproFlake")):
    v("A25", f"Set{nm}", F, f"set_sizes/{k}", "d")
v("A25", "SetUnion", F, "union", "d")
v("A25", "K", F, "k_top100", "1")
v("A25", "FalseAlarms", F, f"false_alarm_counts/{KB25} | top 100/mean/false_alarms", "d")
for arm, nm in (("without", "Without"), ("relabelled", "Relabelled")):
    v("A25", f"Auprc{nm}", F, f"values/{KB25} | {arm}/auprc_fold/point", "3")
    v("A25", f"Recall{nm}", F, f"values/{KB25} | {arm}/top5_recall/point", "3")
for arm, nm in (("all", "All"), ("without", "Without"), ("relabelled", "Relabelled")):
    v("A25", f"BrierSkill{nm}", F, f"brier_skill_platt/{KB25} | {arm}", "3")
    v("A25", f"KevMinusLength{nm}SeedsAhead", F,
      f"differences/{KB25} | Length-only | auprc_fold | {arm}/k_ahead", "d")
v("A25", "KevMinusLengthWithout", F, f"differences/{KB25} | Length-only | auprc_fold | without/diff/point", "+3")
iv("A25", "KevMinusLengthRelabelled", F, f"differences/{KB25} | Length-only | auprc_fold | relabelled/diff", "+3")
v("A25", "SixWayMinusLengthRelabelled", F,
  "differences/Kev-4B (six-way head) | Length-only | auprc_fold | relabelled/diff/point", "+3")
agg("A25", "VerdictChanges", F, "len", "verdict_changes", 1, "d")

# ---------------------------------------------------------------- A26: Jev's clip, ties and bins
F = "results/jev_resolution/jev_resolution.json"
CLIPS = (("1e-06", "Millionth"), ("0.001", "Thousandth"), ("0.005", "FiveThousandths"), ("0.01", "Hundredth"))
for c, nm in CLIPS:
    R = f"b_sweep/{c}/rows/"
    v("A26", f"BrierSkill{nm}", F, R + "detection/flakebench/platt/brier_skill", "+3")
    if c != "0.005":                                  # the 0.005 values are D78-15 and D6-6
        v("A26", f"FlakyOnlyBcts{nm}", F, R + "flakebench/bcts/flaky_only_macro_f1", "3")
        v("A26", f"FourWayBcts{nm}", F, R + "reproflake/bcts/macro_f1", "3")
    v("A26", f"IdodtdBctsRank{nm}", F, ["b_sweep", c, "verdicts", "a2_ranks", "bcts/idodtd", "jev"], "d")
pin = {"c1/1e-06/primary/3/model": "Jev"}
iv("A26", "COneJevMillionth", F, "c1/1e-06/primary/3/diff", "+3", pin=pin)
v("A26", "COneJevMillionthHolm", F, "c1/1e-06/primary/3/p_holm", "3", pin)
v("A26", "AtZero", F, ["c_resolution", "flakebench/raw", "at_0"], "d")
v("A26", "Scored", F, ["c_resolution", "flakebench/raw", "n"], "d")
v("A26", "AtZeroShare", F, ["c_resolution", "flakebench/raw", "largest_block_share"], "%1")
for k, nm in (("expected", "Expected"), ("ties_miss", "TiesMiss"), ("ties_hit", "TiesHit"),
              ("column_order", "ColumnOrder")):
    v("A26", f"JevTopTwo{nm}", F, ["d_tie_rules", "FlakeBench/jev/raw", "top2", k], "3")
v("A26", "ClefTopTwoExpected", F, ["d_tie_rules", "FlakeBench/clef/raw", "top2", "expected"], "3")

# ---------------------------------------------------------------- A27: project concentration
F = "results/concentration/concentration.json"
v("A27", "FlakeBenchTopFive", F, "flakebench/lists/flaky tests/top_share", "%1")
v("A27", "FlakeBenchLargest", F, "flakebench/lists/flaky tests/rows/0/share", "%1",
  {"flakebench/lists/flaky tests/rows/0/project": "wildfly_wildfly"})
v("A27", "IdoftTopFive", F, "idoft/lists/flaky tests/top_share", "%1")
v("A27", "IdoftLargest", F, "idoft/lists/flaky tests/rows/0/share", "%1",
  {"idoft/lists/flaky tests/rows/0/project": "dubbo"})
v("A27", "IdoftFlaky", F, "idoft/n_flaky", "d")
for d, nm in (("flakebench", "FlakeBench"), ("idoft", "Idoft")):
    v("A27", f"{nm}KevHits", F, f"{d}/lists/Kev-4B top-5% hits/top_share", "%1")
    v("A27", f"{nm}JevHits", F, f"{d}/lists/Jev top-5% hits/top_share", "%1")
agg("A27", "FlakeBenchDropOne", F, "maxabs", "flakebench/drop_one/*/projects/*/change", 10, "3")
agg("A27", "IdoftDropOne", F, "maxabs", "idoft/drop_one/*/projects/*/change", 10, "3")
v("A27", "CategorizationKevTopFive", F, "categorization/lists/Kev-4B correct top-1/top_share", "%1")
agg("A27", "CategorizationDropOne", F, "maxabs",          # "moves flaky-only macro-F1 by at most"
    ["categorization", "drop_one", ("Kev-4B macro_f1", "Jev macro_f1"), "projects", "*", "change"], 6, "3")
v("A27", "KevMacroFWithoutWildfly", F, "categorization/drop_one/Kev-4B macro_f1/projects/wildfly_wildfly/change", "+3")
v("A27", "KevTopOneWithoutWildfly", F, "categorization/drop_one/Kev-4B top1/projects/wildfly_wildfly/change", "+3")
v("A27", "ENineTests", F, "e9/n", "d")
v("A27", "ENineTopFive", F, "e9/lists/tests/top_share", "%1")
v("A27", "ENineLargest", F, "e9/lists/tests/rows/0/share", "%1", {"e9/lists/tests/rows/0/project": "junit-quickcheck"})
v("A27", "ENineResetVariable", F, "e9/categories/reset_variable/share", "%1")
v("A27", "ENineHandleExceptions", F, "e9/categories/handle_exceptions/share", "%1")
agg("A27", "ENineDropOne", F, "maxabs", "e9/drop_one/share detected/projects/*/change", 3, "3")  # Kev-4B's share

# ---------------------------------------------------------------- A28: RQ6 by IDoFT category (step 2)
F = "results/root_cause/root_cause.json"
v("A28", "Eligible", F, "pool/eligible", "d")
v("A28", "Categorised", F, "categorised", "d")
v("A28", "SingleCategory", F, "single_category", "d")
for k, nm in (("in another test", "AnotherTest"), ("in the test itself", "TestItself"),
              ("ID (undetermined)", "Undetermined"), ("(left out)", "LeftOut")):
    v("A28", f"Group{nm}", F, f"groups/{k}", "d")
iv("A28", "Agreement", F, "agreement/agreement", "3")
iv("A28", "Kappa", F, "agreement/kappa", "+3")
iv("A28", "FlakyFixKappa", F, "agreement_flakyfix/kappa", "+3")
P = "tables/pool_category/metrics/"
iv("A28", "CeOnlyPlattSplit", F, P + "platt/CE-only Laya-512/difference", "+3")
iv("A28", "ClefFlashPlattSplit", F, P + "platt/Clef-flash/difference", "+3")
iv("A28", "JevRecallSplit", F, P + "recall/Jev/difference", "+3")
iv("A28", "ClefRecallSplit", F, P + "recall/Clef/difference", "+3")

# ---------------------------------------------------------------- A29: hosted answer accounting
F = "results/hosted_accounting/hosted_accounting.json"
for k, nm in (("requests", "Requests"), ("answered", "Answered"), ("failed", "Failed"), ("retried", "Retried"),
              ("posts", "Posts"), ("sum_off", "SumOff")):
    v("A29", nm, F, f"totals/{k}", "d")
v("A29", "JevAuprcSaved", F, "renormalized_jev_detection/as saved/raw", "4")
v("A29", "JevAuprcRenormalized", F, "renormalized_jev_detection/renormalized/raw", "4")
v("A29", "ChangedRows", F, "renormalized_jev_detection/changed_rows", "d")
agg("A29", "VersionControls", F, "sum", ["rows", {"scored": False}, "requests"], 4, "d")

# ---------------------------------------------------------------- A30: a fresh model per fold
F = "results/fresh_runs/fresh_runs.json"
v("A30", "FoldSeeds", F, "n_fold_seeds", "d")
v("A30", "Sets", F, "n_sets", "d")
for k in ("CodeBERT", "Laya", "Kev"):
    v("A30", f"{k}FoldSeeds", F, f"by_family/{k}", "d")

# ---------------------------------------------------------------- A31: table hygiene
F = "results/table_hygiene/table_hygiene.json"


def step31(i, dataset, name):
    return {f"funnel/{i}/dataset": dataset, f"funnel/{i}/step": name}


v("A31", "FlakeBenchExactP", F, "funnel/1/test/p", "3", step31(1, "flakebench", "exact raw duplicate"))
v("A31", "IdoftExactP", F, "funnel/4/test/p", "3", step31(4, "idoft", "exact raw duplicate"))
v("A31", "MethodTextP", F, "funnel/8/test/p", "3", step31(8, "reproflake", "test method text found"))
v("A31", "ReproFlakeDuplicateP", F, "funnel/10/test/p", "<3",
  step31(10, "reproflake", "duplicate model input (the same rule as F2)"))
C11 = "funnel/11/test/per_category/"
pin = {**step31(11, "flakyfix", "no IDoFT flaky row with the same class and method"),
       C11 + "10/category": "reset_variable"}
v("A31", "NoRowResetVariableRemoved", F, C11 + "10/removed", "d", pin)
v("A31", "NoRowResetVariableKept", F, C11 + "10/kept", "d", pin)
v("A31", "NoRowResetVariableHolm", F, C11 + "10/p_holm", "<3", pin)
pin = {**step31(11, "flakyfix", "no IDoFT flaky row with the same class and method"), C11 + "7/category": "misc"}
v("A31", "NoRowMiscRemovedShare", F, C11 + "7/removed_share", "%1", pin)
v("A31", "NoRowMiscKeptShare", F, C11 + "7/kept_share", "%1", pin)
v("A31", "NoRowMiscHolm", F, C11 + "7/p_holm", "3", pin)
C12 = "funnel/12/test/per_category/"
pin = {**step31(12, "flakyfix", "matches only IDoFT rows outside the scored set"),
       C12 + "10/category": "reset_variable"}
v("A31", "OutsideResetVariableRemoved", F, C12 + "10/removed", "d", pin)
v("A31", "OutsideResetVariableRemovedShare", F, C12 + "10/removed_share", "%1", pin)
v("A31", "OutsideResetVariableKeptShare", F, C12 + "10/kept_share", "%1", pin)
v("A31", "OutsideResetVariableHolm", F, C12 + "10/p_holm", "<3", pin)
agg("A31", "FlaggedCells", F, "len", "cells", 1, "d")
v("A31", "FilesScanned", F, "cells_scanned_files", "d")
agg("A31", "SmallBinEce", F, "count", "ece/*/flag", 68, "d")
agg("A31", "Ece", F, "len", "ece", 1, "d")
agg("A31", "CaptionsMissingBefore", F, "count", "captions/before/*/missing", 16, "d")
agg("A31", "CaptionsMissingNow", F, "count", "captions/now/*/missing", 16, "d")

# ---------------------------------------------------------------- A33: FlakyFix's labels and the category mix
F = "results/flakyfix_labels/flakyfix_labels.json"
v("A33", "Rows", F, "rows", "d")
for k, nm in (("scored", "Scored"), ("outside the scored set", "Outside"), ("no IDoFT flaky row", "NoRow")):
    v("A33", f"Group{nm}", F, f"groups/{k}", "d")
v("A33", "ProjectMatches", F, "match/project", "d")
for i, cat, nm in ((0, "change_assertion", "ChangeAssertion"), (1, "change_condition", "ChangeCondition"),
                   (4, "handle_exceptions", "HandleExceptions")):
    pin = {f"table/{i}/category": cat}
    v("A33", f"{nm}Scored", F, f"table/{i}/scored_share", "%1", pin)
    v("A33", f"{nm}Rest", F, f"table/{i}/rest_share", "%1", pin)
    if cat != "change_assertion":
        v("A33", f"{nm}P", F, f"table/{i}/p", "3", pin)


# ---------------------------------------------------------------- L5: the cost model with a cost per false negative
# Follow-up (the project decisions of 2026-11-24; the final-report plan's P3: "extend the break-even table with
# d = 0/1/5, cite the values as macros"). d = 0 is A6's, so only d = 1 and 5: Kev-4B, Jev and Clef, the break-even
# ratio at the 50% and 75% shares (at 25% and below the label pays at no ratio, so there is no value; say it in
# words, as A6 does), and the rule's saving per 1,000 failures with its interval at the 75% share, r = 10 and 50.
# Break-even takes one decimal, not A6's none: L5's values run 1.0 to 4.1. Macros are \LFive...
L5F = "results/label_conflicts/false_negative_cost.json"


def lv(name, key, fmt):
    SPEC.append({"task": "L5", "name": name, "file": L5F, "key": key, "fmt": fmt, "pin": None})


for m, nm in ((KB, "Kev"), (JV, "Jev"), (CL, "Clef")):
    for d in (1, 5):
        for s, snm in (("0.5", "AtFifty"), ("0.75", "AtSeventyFive")):
            lv(f"{nm}BreakEven{snm}D{d}", f"cells/{s}/{m}/d{d}/break_even", "1")
        for r in (10, 50):
            for suffix, end in zip(("", "Lo", "Hi"), ("point", "lo", "hi")):
                lv(f"{nm}SavingAtSeventyFiveR{r}D{d}{suffix}", f"cells/0.75/{m}/d{d}/r{r}/saving/{end}", "+1")


# ---------------------------------------------------------------- figures with no JSON source (no macro)
NO_SOURCE = [
    {"task": "A3", "figure": "nine pairs fall below their new threshold", "why": "the old thresholds are not saved"},
    {"task": "A5", "figure": "32 items: 24 changed, 3 qualified, 5 unchanged", "where": "results/detection_corrected/checked.csv"},
    {"task": "A5", "figure": "Clef calibrated Brier skill 0.025 (after N2)", "where": "results/detection_corrected/corrections.csv"},
    {"task": "A5", "figure": "signed gap +0.20 to +0.43", "where": "results/detection_corrected/corrections.csv"},
    {"task": "A12", "figure": "OD F1 0.518, 0.426, 0.039 across the three arms", "where": "results/transfer_overlap/transfer_overlap.md"},
    {"task": "A17", "figure": "the reference ratios of the first A17 stop", "why": "a git-ignored probe only"},
    {"task": "A24", "figure": "hosted cost per 1,000 tests and Kev-4B scoring GPU-seconds",
     "why": "stored as text, not numbers"},
    {"task": "A26", "figure": "up to 0.09 macro-F1 across the clips", "why": "a difference worked out in the log"},
    {"task": "A31", "figure": "IDoFT exact-duplicate shares 25.6% vs 15.2%", "why": "worked out in the log"},
    {"task": "A33", "figure": "125 unmatched rows (102 + 23)", "why": "a sum worked out in the log"},
    {"task": "A33", "figure": "kappa 0.65, 98.5% agreement, 100 hand-labelled rows", "why": "from the FlakyFix paper"},
]
