# A26: Jev's resolution: clip, ties and bins

Jev returns probabilities rounded to 0.01, 0.00 and 1.00 included. The calibrators read log-probabilities, so a 0.00 needs a floor (the clip). Jev's clip is 0.005, because a rounded 0.00 means below 0.005; Clef's and Clef-flash's is 1e-6. CPU only, on saved answers; nothing re-queried or retrained.

## (a) Which clip each saved Jev number used

Every change to Jev's clip line in a scorer, from git:

| Scorer | Commit | Date | Jev clip before | after |
|---|---|---|---|---|
| `scripts/hosted_zeroshot_score.py` | `fbe6c38` | 2026-10-15 | — | 0.005 |
| `scripts/reproflake_scores.py` | `35d289b` | 2026-10-26 | — | 1e-06 |
| `scripts/reproflake_scores.py` | `2274814` | 2026-10-26 | 1e-06 | 0.005 |
| `scripts/category_transfer_score.py` | `6ec6a01` | 2026-10-29 | — | 0.005 |

Each saved artifact with a Jev calibrated number, the commit that last wrote it, and Jev's clip in each scorer it reads at that commit:

| Artifact | Written by | Commit | Date | Jev clip read |
|---|---|---|---|---|
| Preliminary E13 (X6) (`results/hosted_zeroshot/zeroshot.json`) | `scripts/hosted_zeroshot_score.py` | `0b4dc97` | 2026-11-12 | `hosted_zeroshot_score.py` 0.005 |
| Preliminary T2 (six-way vs binary P(flaky)) (`results/hosted_score/hosted_score.json`) | `scripts/hosted_score.py` | `311bdbf` | 2026-10-15 | `hosted_zeroshot_score.py` 0.005 |
| Preliminary T3 (category metrics) (`results/category_metrics/category_metrics.json`) | `scripts/category_metrics.py` | `10ca75c` | 2026-10-15 | `hosted_zeroshot_score.py` 0.005 |
| Preliminary T7 (prevalence) (`results/prevalence/prevalence.json`) | `scripts/prevalence.py` | `8243158` | 2026-11-02 | `hosted_zeroshot_score.py` 0.005 |
| Preliminary T9 (decisions) (`results/decisions/decisions.json`) | `scripts/decisions.py` | `8243158` | 2026-11-02 | `hosted_zeroshot_score.py` 0.005 |
| Preliminary T7 (ReproFlake, E17) (`results/reproflake/scores/scores.json`) | `scripts/reproflake_scores.py` | `d5c5212` | 2026-10-26 | `reproflake_scores.py` 0.005 |
| F4 (per category) (`results/per_category/per_category.json`) | `scripts/per_category.py` | `bd8afb5` | 2026-10-26 | `hosted_zeroshot_score.py` 0.005; `reproflake_scores.py` 0.005 |
| F6 (usefulness) (`results/usefulness/usefulness.json`) | `scripts/usefulness.py` | `6a4ae0d` | 2026-11-02 | `hosted_zeroshot_score.py` 0.005; `reproflake_scores.py` 0.005 |
| S (statistics) (`results/statistics/statistics.json`) | `scripts/writeup_statistics.py` | `d784f2a` | 2026-10-30 | `hosted_zeroshot_score.py` 0.005; `reproflake_scores.py` 0.005 |
| F7 (IDoFT) (`results/context/score_idoft.json`) | `scripts/context_score.py` | `2d6f9a9` | 2026-10-28 | `hosted_zeroshot_score.py` 0.005; `reproflake_scores.py` 0.005 |
| F7 (ReproFlake) (`results/context/score_reproflake.json`) | `scripts/context_score.py` | `1c39ac5` | 2026-10-28 | `hosted_zeroshot_score.py` 0.005; `reproflake_scores.py` 0.005 |
| G (figures) (`results/figures/figures.json`) | `scripts/figures.py` | `8243158` | 2026-11-02 | `reproflake_scores.py` 0.005 |
| T (transfer) (`results/category_transfer/transfer.json`) | `scripts/category_transfer_score.py` | `6607d81` | 2026-10-30 | `category_transfer_score.py` 0.005 |
| A2 (ReproFlake ID/OD/TD) (`results/reproflake_idodtd/reproflake_idodtd.json`) | `scripts/reproflake_idodtd.py` | `82115c7` | 2026-11-02 | `hosted_zeroshot_score.py` 0.005; `reproflake_scores.py` 0.005 |
| A13 (two-level intervals) (`results/two_level/two_level.json`) | `scripts/two_level.py` | `4d652f5` | 2026-11-03 | `hosted_zeroshot_score.py` 0.005; `reproflake_scores.py` 0.005; `category_transfer_score.py` 0.005 |
| A18 (risk-coverage) (`results/risk_coverage/risk_coverage.json`) | `scripts/risk_coverage.py` | `7e96ff2` | 2026-11-10 | `hosted_zeroshot_score.py` 0.005 |
| J (Jev repeat) (`results/jev_repeat/repeat.json`) | `scripts/jev_repeat.py` | `96e8216` | 2026-11-02 | `hosted_zeroshot_score.py` 0.005 |
| C1 (combined model) (`results/combined_baseline/combined_baseline.json`) | `scripts/combined_baseline.py` | `ac8d4ee` | 2026-11-10 | `hosted_zeroshot_score.py` 0.005 |

## (b) Clip sensitivity of Jev's Platt and BCTS rows

Every other model keeps its published value. At the published clip (0.005) every Jev value below reproduces its saved source to 1e-09 (A18, A9, S1, A2, T7, F6), checked before any other clip is reported.

### Detection, Platt (N2's input; FlakeBench six-way P(flaky), IDoFT binary)

| Dataset | Metric | clip 1e-06 | clip 0.001 | clip 0.005 | clip 0.01 |
|---|---|---|---|---|---|
| FlakeBench | auprc_pooled | 0.126 | 0.125 | 0.126 | 0.125 |
| FlakeBench | auprc_fold | 0.137 | 0.137 | 0.137 | 0.137 |
| FlakeBench | brier | 0.034 | 0.032 | 0.032 | 0.032 |
| FlakeBench | brier_skill | -0.036 | 0.005 | 0.023 | 0.030 |
| FlakeBench | ece_width | 0.012 | 0.013 | 0.013 | 0.012 |
| FlakeBench | ece_mass | 0.009 | 0.012 | 0.011 | 0.013 |
| FlakeBench | aurc | 0.010 | 0.010 | 0.010 | 0.012 |
| FlakeBench | coverage_at_0.005 | 0.338 | 0.351 | 0.347 | 0.285 |
| FlakeBench | coverage_at_0.01 | 0.648 | 0.629 | 0.628 | 0.630 |
| FlakeBench | coverage_at_0.02 | 0.890 | 0.880 | 0.881 | 0.880 |
| IDoFT | auprc_pooled | 0.880 | 0.880 | 0.880 | 0.880 |
| IDoFT | auprc_fold | 0.889 | 0.889 | 0.889 | 0.889 |
| IDoFT | brier | 0.137 | 0.137 | 0.137 | 0.137 |
| IDoFT | brier_skill | -0.056 | -0.056 | -0.056 | -0.056 |
| IDoFT | ece_width | 0.059 | 0.059 | 0.059 | 0.059 |
| IDoFT | ece_mass | 0.064 | 0.064 | 0.064 | 0.064 |
| IDoFT | aurc | 0.120 | 0.120 | 0.120 | 0.120 |
| IDoFT | coverage_at_0.05 | 0.034 | 0.034 | 0.034 | 0.034 |
| IDoFT | coverage_at_0.1 | 0.170 | 0.170 | 0.170 | 0.170 |

Raw P(flaky) on FlakeBench and IDoFT is the answer as returned and does not depend on the clip.

### Categorization, FlakeBench six-way (BCTS fix-absent; the preliminary default fit beside it)

| Method | Metric | clip 1e-06 | clip 0.001 | clip 0.005 | clip 0.01 |
|---|---|---|---|---|---|
| bcts | flaky_only_macro_f1 | 0.578 | 0.602 | 0.576 | 0.513 |
| bcts | top1 | 0.601 | 0.638 | 0.612 | 0.536 |
| bcts | top2 | 0.830 | 0.833 | 0.815 | 0.797 |
| bcts_default | flaky_only_macro_f1 | 0.523 | 0.549 | 0.531 | 0.523 |
| bcts_default | top1 | 0.565 | 0.591 | 0.576 | 0.569 |
| bcts_default | top2 | 0.750 | 0.743 | 0.717 | 0.696 |

FlakeBench raw is the answer as returned (clip-free).

### Categorization, ReproFlake four-way (raw = softmax of the clipped log-probabilities; BCTS fix-absent)

| Method | Metric | clip 1e-06 | clip 0.001 | clip 0.005 | clip 0.01 |
|---|---|---|---|---|---|
| raw | macro_f1 | 0.374 | 0.374 | 0.374 | 0.374 |
| raw | a2_idodtd | 0.526 | 0.526 | 0.526 | 0.526 |
| raw | accuracy | 0.603 | 0.603 | 0.603 | 0.603 |
| raw | brier_multiclass | 0.510 | 0.510 | 0.510 | 0.509 |
| raw | brier_skill | 0.003 | 0.003 | 0.004 | 0.005 |
| raw | ece_classwise | 0.116 | 0.117 | 0.117 | 0.118 |
| raw | top1 | 0.603 | 0.603 | 0.603 | 0.603 |
| raw | top2 | 0.803 | 0.803 | 0.803 | 0.803 |
| raw | NIO AUPRC | 0.317 | 0.318 | 0.317 | 0.318 |
| bcts | macro_f1 | 0.505 | 0.537 | 0.540 | 0.520 |
| bcts | a2_idodtd | 0.541 | 0.582 | 0.578 | 0.558 |
| bcts | accuracy | 0.766 | 0.744 | 0.732 | 0.717 |
| bcts | brier_multiclass | 0.378 | 0.388 | 0.395 | 0.399 |
| bcts | brier_skill | 0.262 | 0.242 | 0.228 | 0.221 |
| bcts | ece_classwise | 0.078 | 0.076 | 0.081 | 0.082 |
| bcts | top1 | 0.766 | 0.744 | 0.733 | 0.717 |
| bcts | top2 | 0.909 | 0.904 | 0.877 | 0.872 |
| bcts | NIO AUPRC | 0.592 | 0.613 | 0.609 | 0.604 |

### Verdicts

| Verdict | clip 1e-06 | clip 0.001 | clip 0.005 | clip 0.01 |
|---|---|---|---|---|
| A2 Jev rank, raw/four_way | 4 | 4 | 4 | 4 |
| A2 Jev rank, raw/idodtd | 4 | 4 | 4 | 4 |
| A2 Jev rank, bcts/four_way | 1 | 1 | 1 | 1 |
| A2 Jev rank, bcts/idodtd | 3 | 1 | 2 | 2 |
| S1 Jev rank, FlakeBench raw | 2 | 2 | 2 | 2 |
| S1 Jev rank, FlakeBench bcts | 1 | 1 | 2 | 3 |
| Kev-4B minus Jev, raw four_way | +0.020 [-0.039, +0.115] 0/3 ahead, 0/3 behind | +0.020 [-0.039, +0.115] 0/3 ahead, 0/3 behind | +0.020 [-0.039, +0.115] 0/3 ahead, 0/3 behind | +0.020 [-0.039, +0.115] 0/3 ahead, 0/3 behind |
| Kev-4B minus Jev, raw idodtd | +0.021 [-0.067, +0.121] 0/3 ahead, 0/3 behind | +0.021 [-0.067, +0.121] 0/3 ahead, 0/3 behind | +0.021 [-0.067, +0.121] 0/3 ahead, 0/3 behind | +0.021 [-0.067, +0.121] 0/3 ahead, 0/3 behind |
| Kev-4B minus Jev, bcts four_way | -0.088 [-0.182, +0.131] 0/3 ahead, 0/3 behind | -0.120 [-0.169, +0.094] 0/3 ahead, 0/3 behind | -0.123 [-0.166, +0.085] 0/3 ahead, 0/3 behind | -0.102 [-0.142, +0.100] 0/3 ahead, 0/3 behind |
| Kev-4B minus Jev, bcts idodtd | +0.038 [-0.078, +0.123] 0/3 ahead, 0/3 behind | -0.003 [-0.060, +0.077] 0/3 ahead, 0/3 behind | +0.000 [-0.044, +0.091] 0/3 ahead, 0/3 behind | +0.021 [-0.028, +0.106] 0/3 ahead, 0/3 behind |
| F6 FlakeBench/raw/top1: Jev / Clef | 0.696 / 0.714 | 0.696 / 0.714 | 0.696 / 0.714 | 0.696 / 0.714 |
| F6 FlakeBench/raw/top2: Jev / Clef | 0.868 / 0.877 | 0.868 / 0.877 | 0.868 / 0.877 | 0.868 / 0.877 |
| F6 FlakeBench/bcts/top1: Jev / Clef | 0.601 / 0.562 | 0.638 / 0.562 | 0.612 / 0.562 | 0.536 / 0.562 |
| F6 FlakeBench/bcts/top2: Jev / Clef | 0.830 / 0.764 | 0.833 / 0.764 | 0.815 / 0.764 | 0.797 / 0.764 |
| F6 ReproFlake/raw/top1: Jev / Clef | 0.603 / 0.594 | 0.603 / 0.594 | 0.603 / 0.594 | 0.603 / 0.594 |
| F6 ReproFlake/raw/top2: Jev / Clef | 0.803 / 0.808 | 0.803 / 0.808 | 0.803 / 0.808 | 0.803 / 0.808 |
| F6 ReproFlake/bcts/top1: Jev / Clef | 0.766 / 0.710 | 0.744 / 0.710 | 0.733 / 0.710 | 0.717 / 0.710 |
| F6 ReproFlake/bcts/top2: Jev / Clef | 0.909 / 0.942 | 0.904 / 0.942 | 0.877 / 0.942 | 0.872 / 0.942 |
| A18 flakebench Platt coverage at 0.01 error: Jev (rank of 7) | 0.648 (1) | 0.629 (1) | 0.628 (1) | 0.630 (1) |
| A18 idoft Platt coverage at 0.05 error: Jev (rank of 8) | 0.034 (6) | 0.034 (6) | 0.034 (6) | 0.034 (6) |
| Jev Platt Brier skill (each fold's own share) above 0, flakebench | no (-0.036) | yes (+0.005) | yes (+0.023) | yes (+0.030) |
| Jev Platt Brier skill (each fold's own share) above 0, idoft | no (-0.056) | no (-0.056) | no (-0.056) | no (-0.056) |

A3's BCTS pairs with Jev (Holm within each table; every other model at its saved value) and A23's BCTS equivalence rows (90% interval against the threshold):

| Table | Pair | clip 1e-06 | clip 0.001 | clip 0.005 | clip 0.01 |
|---|---|---|---|---|---|
| A3 fb_macro_f1 | Kev-4B − Jev | -0.001, no difference shown | -0.025, no difference shown | +0.001, no difference shown | +0.064, no difference shown |
| A3 fb_macro_f1 | Jev − Clef | +0.025, no difference shown | +0.049, no difference shown | +0.023, no difference shown | -0.040, no difference shown |
| A3 fb_macro_f1 | Jev − Clef-flash | +0.164, Jev ahead | +0.188, Jev ahead | +0.163, Jev ahead | +0.100, Jev ahead before Holm only |
| A3 fb_top1 | Kev-4B − Jev | -0.007, no difference shown | -0.043, no difference shown | -0.018, no difference shown | +0.058, no difference shown |
| A3 fb_top1 | Jev − Clef | +0.040, no difference shown | +0.076, no difference shown | +0.051, no difference shown | -0.025, no difference shown |
| A3 fb_top1 | Jev − Clef-flash | +0.156, Jev ahead | +0.192, Jev ahead | +0.167, Jev ahead | +0.091, no difference shown |
| A3 rf_idodtd | Kev-4B − Jev | +0.038, no difference shown | -0.003, no difference shown | +0.000, no difference shown | +0.021, no difference shown |
| A3 rf_idodtd | Jev − Clef | -0.009, no difference shown | +0.033, no difference shown | +0.029, no difference shown | +0.009, no difference shown |
| A3 rf_idodtd | Jev − Clef-flash | +0.010, no difference shown | +0.051, no difference shown | +0.048, no difference shown | +0.027, no difference shown |
| A3 rf_four_way | Kev-4B − Jev | -0.088, no difference shown | -0.120, no difference shown | -0.123, no difference shown | -0.102, no difference shown |
| A3 rf_four_way | Jev − Clef | +0.103, no difference shown | +0.135, no difference shown | +0.138, no difference shown | +0.117, no difference shown |
| A3 rf_four_way | Jev − Clef-flash | +0.053, no difference shown | +0.085, no difference shown | +0.088, Jev ahead before Holm only | +0.068, Jev ahead before Holm only |
| A3 fb_det_auprc | Kev-4B − Jev | +0.059, Kev-4B ahead | +0.053, Kev-4B ahead | +0.048, Kev-4B ahead | +0.041, Kev-4B ahead before Holm only |
| A3 fb_det_auprc | Jev − Clef | -0.016, no difference shown | -0.010, no difference shown | -0.006, no difference shown | +0.002, no difference shown |
| A3 fb_det_auprc | Jev − Clef-flash | +0.020, no difference shown | +0.027, no difference shown | +0.031, Jev ahead before Holm only | +0.038, Jev ahead before Holm only |
| A23 top_models | Kev-4B − Jev, BCTS, FlakeBench | [-0.045, +0.072] ±0.12, equivalent | [-0.077, +0.065] ±0.12, equivalent | [-0.049, +0.078] ±0.12, equivalent | [+0.000, +0.158] ±0.12, inconclusive |
| A23 top_models | Kev-4B − Clef, BCTS, FlakeBench | [-0.025, +0.097] ±0.12, equivalent | [-0.025, +0.097] ±0.12, equivalent | [-0.025, +0.097] ±0.12, equivalent | [-0.025, +0.097] ±0.12, equivalent |
| A23 top_models | Jev − Clef, BCTS, FlakeBench | [-0.022, +0.080] ±0.12, equivalent | [-0.023, +0.123] ±0.12, inconclusive | [-0.041, +0.091] ±0.12, equivalent | [-0.115, +0.038] ±0.12, equivalent |
| A23 hosted_top1 | Kev-4B − Clef, BCTS, FlakeBench | [-0.032, +0.105] ±0.11, equivalent | [-0.032, +0.105] ±0.11, equivalent | [-0.032, +0.105] ±0.11, equivalent | [-0.032, +0.105] ±0.11, equivalent |
| A23 hosted_top1 | Kev-4B − Jev, BCTS, FlakeBench | [-0.068, +0.068] ±0.11, equivalent | [-0.141, +0.069] ±0.11, inconclusive | [-0.102, +0.082] ±0.11, equivalent | [-0.050, +0.196] ±0.11, inconclusive |
| A23 top_models | Kev-4B − Jev, BCTS, ReproFlake | [-0.059, +0.110] ±0.05, inconclusive | [-0.051, +0.060] ±0.05, inconclusive | [-0.040, +0.070] ±0.05, inconclusive | [-0.022, +0.090] ±0.05, inconclusive |
| A23 top_models | Kev-4B − Clef, BCTS, ReproFlake | [-0.047, +0.091] ±0.05, inconclusive | [-0.047, +0.091] ±0.05, inconclusive | [-0.047, +0.091] ±0.05, inconclusive | [-0.047, +0.091] ±0.05, inconclusive |
| A23 top_models | Jev − Clef, BCTS, ReproFlake | [-0.045, +0.041] ±0.05, equivalent | [-0.040, +0.079] ±0.05, inconclusive | [-0.065, +0.087] ±0.05, inconclusive | [-0.090, +0.076] ±0.05, inconclusive |

C1 (combined model minus the refitted surface-feature regression, fold-averaged AUPRC; the published 1,000 project draws, Holm over the six rows). Jev's row, and any other row whose verdict moves through Holm:

| Arm | Row | clip 1e-06 | clip 0.001 | clip 0.005 | clip 0.01 |
|---|---|---|---|---|---|
| primary | Jev | +0.028 [+0.006, +0.076], Holm 0.072, level, inconclusive | +0.050 [+0.021, +0.098], Holm 0.030, gain | +0.055 [+0.022, +0.104], Holm 0.030, gain | +0.055 [+0.023, +0.105], Holm 0.024, gain |
| relabelled | Jev | +0.021 [+0.005, +0.063], Holm 0.060, level, inconclusive | +0.039 [+0.015, +0.084], Holm 0.012, gain | +0.041 [+0.018, +0.089], Holm 0.012, gain | +0.047 [+0.019, +0.091], Holm 0.012, gain |

**Verdicts that move with the clip:** a2_ranks bcts/idodtd at clip 1e-06 (2 → 3); s1_ranks bcts at clip 1e-06 (2 → 1); Platt Brier skill above 0, flakebench at clip 1e-06 (True → False); A3 rf_four_way Jev − Clef-flash at clip 1e-06 (Jev ahead before Holm only → no difference shown); A3 fb_det_auprc Jev − Clef-flash at clip 1e-06 (Jev ahead before Holm only → no difference shown); A23 top_models Jev − Clef, BCTS, ReproFlake at clip 1e-06 (inconclusive → equivalent); C1 primary Jev at clip 1e-06 (gain → level, inconclusive); C1 relabelled Jev at clip 1e-06 (gain → level, inconclusive); a2_ranks bcts/idodtd at clip 0.001 (2 → 1); s1_ranks bcts at clip 0.001 (2 → 1); A3 rf_four_way Jev − Clef-flash at clip 0.001 (Jev ahead before Holm only → no difference shown); A3 fb_det_auprc Jev − Clef-flash at clip 0.001 (Jev ahead before Holm only → no difference shown); A23 top_models Jev − Clef, BCTS, FlakeBench at clip 0.001 (equivalent → inconclusive); A23 hosted_top1 Kev-4B − Jev, BCTS, FlakeBench at clip 0.001 (equivalent → inconclusive); s1_ranks bcts at clip 0.01 (2 → 3); F6 FlakeBench/bcts/top1 Jev vs Clef at clip 0.01 (Jev → Clef); A3 fb_macro_f1 Jev − Clef-flash at clip 0.01 (Jev ahead → Jev ahead before Holm only); A3 fb_top1 Jev − Clef-flash at clip 0.01 (Jev ahead → no difference shown); A3 fb_det_auprc Kev-4B − Jev at clip 0.01 (Kev-4B ahead → Kev-4B ahead before Holm only); A23 top_models Kev-4B − Jev, BCTS, FlakeBench at clip 0.01 (equivalent → inconclusive); A23 hosted_top1 Kev-4B − Jev, BCTS, FlakeBench at clip 0.01 (equivalent → inconclusive).

## (c) Ties and equal-mass bins (published clip)

| Score | Tests | Distinct values | Largest tie block (value, share) | At 0.00 | At 1.00 | Mass-bin edges inside a block | Tests in split blocks |
|---|---|---|---|---|---|---|---|
| flakebench/raw | 8210 | 113 | 0.0000, 18.4% | 1509 | 108 | 14 of 14 | 3447 |
| flakebench/platt | 8210 | 421 | 0.0017, 5.5% | 0 | 0 | 13 of 14 | 1440 |
| idoft/raw | 3693 | 82 | 0.0800, 3.9% | 0 | 0 | 13 of 14 | 1121 |
| idoft/platt | 3693 | 307 | 0.6345, 1.7% | 0 | 0 | 12 of 14 | 328 |

Option probabilities as returned (every option of every evaluated test):

| Answers | Tests | Option values | Distinct | At 0.00 | At 1.00 |
|---|---|---|---|---|---|
| flakebench_binary | 8210 | 16420 | 124 | 0 | 0 |
| flakebench_sixway | 8210 | 49260 | 119 | 27731 | 1559 |
| idoft_binary | 3693 | 7386 | 122 | 0 | 0 |
| reproflake_fourway | 941 | 3764 | 111 | 622 | 58 |

Flaky-class ECE, 15 equal-mass bins: as computed (a stable sort, so test-id order places tied tests), over 1000 random orders within ties (seed 20261111), and with each tie block kept in one bin; equal-width beside it.

| Score | As computed | Random orders (min to max) | Blocks whole | Equal-width |
|---|---|---|---|---|
| flakebench/raw | 0.198 | 0.197 to 0.198 | 0.198 | 0.197 |
| flakebench/platt | 0.011 | 0.011 to 0.011 | 0.011 | 0.013 |
| idoft/raw | 0.580 | 0.580 to 0.580 | 0.580 | 0.580 |
| idoft/platt | 0.064 | 0.062 to 0.066 | 0.065 | 0.059 |

## (d) Top-k under three tie rules (published clip)

Published rule: a true category tied with others at the cut gets its expected share (F6, `scripts/usefulness.py::topk_stats`). Beside it: ties counted as hits, as misses, and broken by category order (what a plain argsort gives).

| Dataset / model / method | Top-1 expected | hit | miss | column order | Top-2 expected | hit | miss | column order | Flaky tests straddling top-2 |
|---|---|---|---|---|---|---|---|---|---|
| FlakeBench/jev/raw | 0.696 | 0.699 | 0.696 | 0.696 | 0.868 | 0.891 | 0.859 | 0.880 | 3.3% |
| FlakeBench/jev/bcts | 0.612 | 0.612 | 0.612 | 0.612 | 0.815 | 0.815 | 0.815 | 0.815 | 0.0% |
| ReproFlake/jev/raw | 0.603 | 0.603 | 0.603 | 0.603 | 0.803 | 0.818 | 0.791 | 0.811 | 2.8% |
| ReproFlake/jev/bcts | 0.733 | 0.733 | 0.732 | 0.732 | 0.877 | 0.879 | 0.876 | 0.879 | 0.3% |
| FlakeBench/clef/raw | 0.714 | 0.714 | 0.714 | 0.714 | 0.877 | 0.877 | 0.877 | 0.877 | 0.0% |
| FlakeBench/clef/bcts | 0.562 | 0.562 | 0.562 | 0.562 | 0.764 | 0.764 | 0.764 | 0.764 | 0.0% |
| ReproFlake/clef/raw | 0.594 | 0.594 | 0.594 | 0.594 | 0.808 | 0.808 | 0.808 | 0.808 | 0.0% |
| ReproFlake/clef/bcts | 0.710 | 0.710 | 0.710 | 0.710 | 0.942 | 0.942 | 0.942 | 0.942 | 0.0% |
