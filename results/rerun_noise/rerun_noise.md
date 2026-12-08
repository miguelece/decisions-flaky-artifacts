# Rerun noise per metric and a smallest meaningful difference

`python scripts/rerun_noise.py`. Rerun noise: how much a statistic moves when the same configuration runs again with the same seed, data and folds (GPU training is not bit-reproducible). Each pair is an original run and its same-seed retrain; d = rerun − original. σ = RMS(d) / √2 is one run's noise SD. A difference between two models' three-seed means carries noise SD σ·√(2/3); between two single runs (a per-seed verdict), σ·√2. Proposed threshold: the larger of the starting point set in advance and 1.96·σ·√(2/3), rounded up to its step.

Not measured here: Kev-4B (rescored, never retrained; a rescore moves at most 1.2e-4), Clef and Clef-flash (identical answers on repeated requests), and the hosted models on FlakeBench.

## Proposed thresholds (for approval)

| SESOI key | Statistic | Starting point | Pairs | Largest \|d\| | σ (one run) | Noise band, 3-seed means | Noise band, single runs | Jev: largest \|d\| (pairs) | Proposed |
|---|---|---|---|---|---|---|---|---|---|
| fb_auprc | FlakeBench detection AUPRC (fold-averaged) | 0.02 | 12 | 0.041 | 0.015 | 0.023 | 0.041 | — | **0.03** |
| idoft_auprc | IDoFT detection AUPRC (fold-averaged) | 0.01 | 3 | 0.016 | 0.007 | 0.011 | 0.019 | 0.001 (3) | **0.02** |
| macro_f1 | Macro-F1 (FlakeBench flaky-only; ReproFlake four-way and ID/OD/TD) | 0.05 | 66 | 0.282 | 0.041 | 0.066 | 0.114 | 0.014 (12) | **0.07** |
| brier_skill | Brier skill (Platt) | 0.02 | 15 | 0.098 | 0.024 | 0.038 | 0.066 | 0.003 (3) | **0.04** |
| topk | Top-1 accuracy (share) | 0.03 | 42 | 0.278 | 0.043 | 0.069 | 0.120 | — | **0.07** |
| per_100 | Flaky per 100 reviewed (top 1/5/10%) | 3 | 36 | 8.6 | 2.7 | 4.3 | 7.4 | — | **5** |

## The same by dataset (trained models)

| SESOI key | Dataset | Pairs | Largest \|d\| | σ (one run) | Noise band, 3-seed means | Proposed for this dataset |
|---|---|---|---|---|---|---|
| brier_skill | flakebench | 12 | 0.098 | 0.024 | 0.039 | 0.04 |
| brier_skill | idoft | 3 | 0.045 | 0.022 | 0.035 | 0.04 |
| fb_auprc | flakebench | 12 | 0.041 | 0.015 | 0.023 | 0.03 |
| idoft_auprc | idoft | 3 | 0.016 | 0.007 | 0.011 | 0.02 |
| macro_f1 | flakebench | 18 | 0.282 | 0.071 | 0.113 | 0.12 |
| macro_f1 | reproflake | 48 | 0.117 | 0.021 | 0.034 | 0.05 |
| per_100 | flakebench | 36 | 8.6 | 2.7 | 4.3 | 5 |
| topk | flakebench | 18 | 0.278 | 0.064 | 0.102 | 0.11 |
| topk | reproflake | 24 | 0.056 | 0.014 | 0.022 | 0.03 |

## Per statistic (trained models)

| Table | Statistic | Pairs | RMS(d) | Largest \|d\| | σ |
|---|---|---|---|---|---|
| flakebench | auprc_fold | 12 | 0.021 | 0.041 | 0.015 |
| flakebench | top1_per_100 | 12 | 5.6 | 8.6 | 4.0 |
| flakebench | top5_per_100 | 12 | 3.0 | 5.3 | 2.1 |
| flakebench | top10_per_100 | 12 | 1.4 | 2.4 | 1.0 |
| flakebench | brier_skill | 12 | 0.034 | 0.098 | 0.024 |
| flakebench | macro_f1|raw | 9 | 0.109 | 0.282 | 0.077 |
| flakebench | top1|raw | 9 | 0.108 | 0.278 | 0.077 |
| flakebench | macro_f1|bcts | 9 | 0.090 | 0.201 | 0.064 |
| flakebench | top1|bcts | 9 | 0.068 | 0.174 | 0.048 |
| idoft | auprc_fold | 3 | 0.010 | 0.016 | 0.007 |
| idoft | brier_skill | 3 | 0.031 | 0.045 | 0.022 |
| reproflake | four_way|raw | 12 | 0.027 | 0.079 | 0.019 |
| reproflake | idodtd|raw | 12 | 0.041 | 0.117 | 0.029 |
| reproflake | top1|raw | 12 | 0.020 | 0.056 | 0.014 |
| reproflake | four_way|bcts | 12 | 0.020 | 0.049 | 0.014 |
| reproflake | idodtd|bcts | 12 | 0.027 | 0.065 | 0.019 |
| reproflake | top1|bcts | 12 | 0.019 | 0.036 | 0.013 |

## Pairs

| Table | Model | Original → rerun | Seed | Statistic | Original | Rerun | d |
|---|---|---|---|---|---|---|---|
| flakebench | CodeBERT CE | `codebert_ce` → `codebert_ce_saved` | 42 | auprc_fold | 0.127 | 0.131 | +0.004 |
| flakebench | CodeBERT CE | `codebert_ce` → `codebert_ce_saved` | 42 | top1_per_100 | 25.2 | 30.1 | +4.8 |
| flakebench | CodeBERT CE | `codebert_ce` → `codebert_ce_saved` | 42 | top5_per_100 | 14.9 | 13.5 | -1.4 |
| flakebench | CodeBERT CE | `codebert_ce` → `codebert_ce_saved` | 42 | top10_per_100 | 10.8 | 11.2 | +0.4 |
| flakebench | CodeBERT CE | `codebert_ce` → `codebert_ce_saved` | 42 | brier_skill | 0.025 | 0.017 | -0.008 |
| flakebench | CodeBERT CE | `codebert_ce` → `codebert_ce_saved` | 43 | auprc_fold | 0.149 | 0.108 | -0.041 |
| flakebench | CodeBERT CE | `codebert_ce` → `codebert_ce_saved` | 43 | top1_per_100 | 14.6 | 19.5 | +4.9 |
| flakebench | CodeBERT CE | `codebert_ce` → `codebert_ce_saved` | 43 | top5_per_100 | 15.1 | 12.2 | -2.9 |
| flakebench | CodeBERT CE | `codebert_ce` → `codebert_ce_saved` | 43 | top10_per_100 | 11.2 | 9.2 | -2.0 |
| flakebench | CodeBERT CE | `codebert_ce` → `codebert_ce_saved` | 43 | brier_skill | 0.018 | 0.001 | -0.018 |
| flakebench | CodeBERT CE | `codebert_ce` → `codebert_ce_saved` | 44 | auprc_fold | 0.124 | 0.138 | +0.013 |
| flakebench | CodeBERT CE | `codebert_ce` → `codebert_ce_saved` | 44 | top1_per_100 | 29.2 | 21.9 | -7.3 |
| flakebench | CodeBERT CE | `codebert_ce` → `codebert_ce_saved` | 44 | top5_per_100 | 16.1 | 10.8 | -5.3 |
| flakebench | CodeBERT CE | `codebert_ce` → `codebert_ce_saved` | 44 | top10_per_100 | 11.4 | 10.8 | -0.6 |
| flakebench | CodeBERT CE | `codebert_ce` → `codebert_ce_saved` | 44 | brier_skill | -0.032 | -0.056 | -0.024 |
| flakebench | CodeBERT CE | `codebert_ce_sixway` → `codebert_ce_sixway_xrf` | 42 | auprc_fold | 0.131 | 0.128 | -0.002 |
| flakebench | CodeBERT CE | `codebert_ce_sixway` → `codebert_ce_sixway_xrf` | 42 | top1_per_100 | 14.6 | 9.7 | -4.9 |
| flakebench | CodeBERT CE | `codebert_ce_sixway` → `codebert_ce_sixway_xrf` | 42 | top5_per_100 | 14.9 | 13.2 | -1.7 |
| flakebench | CodeBERT CE | `codebert_ce_sixway` → `codebert_ce_sixway_xrf` | 42 | top10_per_100 | 12.2 | 11.3 | -0.9 |
| flakebench | CodeBERT CE | `codebert_ce_sixway` → `codebert_ce_sixway_xrf` | 42 | brier_skill | -0.003 | -0.009 | -0.006 |
| flakebench | CodeBERT CE | `codebert_ce_sixway` → `codebert_ce_sixway_xrf` | 42 | macro_f1|raw | 0.197 | 0.164 | -0.034 |
| flakebench | CodeBERT CE | `codebert_ce_sixway` → `codebert_ce_sixway_xrf` | 42 | top1|raw | 0.326 | 0.292 | -0.034 |
| flakebench | CodeBERT CE | `codebert_ce_sixway` → `codebert_ce_sixway_xrf` | 42 | macro_f1|bcts | 0.119 | 0.129 | +0.009 |
| flakebench | CodeBERT CE | `codebert_ce_sixway` → `codebert_ce_sixway_xrf` | 42 | top1|bcts | 0.279 | 0.286 | +0.007 |
| flakebench | CodeBERT CE | `codebert_ce_sixway` → `codebert_ce_sixway_xrf` | 43 | auprc_fold | 0.152 | 0.130 | -0.022 |
| flakebench | CodeBERT CE | `codebert_ce_sixway` → `codebert_ce_sixway_xrf` | 43 | top1_per_100 | 22.0 | 13.4 | -8.6 |
| flakebench | CodeBERT CE | `codebert_ce_sixway` → `codebert_ce_sixway_xrf` | 43 | top5_per_100 | 18.3 | 13.6 | -4.6 |
| flakebench | CodeBERT CE | `codebert_ce_sixway` → `codebert_ce_sixway_xrf` | 43 | top10_per_100 | 13.5 | 11.1 | -2.4 |
| flakebench | CodeBERT CE | `codebert_ce_sixway` → `codebert_ce_sixway_xrf` | 43 | brier_skill | 0.021 | -0.077 | -0.098 |
| flakebench | CodeBERT CE | `codebert_ce_sixway` → `codebert_ce_sixway_xrf` | 43 | macro_f1|raw | 0.232 | 0.230 | -0.002 |
| flakebench | CodeBERT CE | `codebert_ce_sixway` → `codebert_ce_sixway_xrf` | 43 | top1|raw | 0.380 | 0.371 | -0.009 |
| flakebench | CodeBERT CE | `codebert_ce_sixway` → `codebert_ce_sixway_xrf` | 43 | macro_f1|bcts | 0.126 | 0.176 | +0.051 |
| flakebench | CodeBERT CE | `codebert_ce_sixway` → `codebert_ce_sixway_xrf` | 43 | top1|bcts | 0.290 | 0.301 | +0.011 |
| flakebench | CodeBERT CE | `codebert_ce_sixway` → `codebert_ce_sixway_xrf` | 44 | auprc_fold | 0.143 | 0.150 | +0.007 |
| flakebench | CodeBERT CE | `codebert_ce_sixway` → `codebert_ce_sixway_xrf` | 44 | top1_per_100 | 16.0 | 17.1 | +1.1 |
| flakebench | CodeBERT CE | `codebert_ce_sixway` → `codebert_ce_sixway_xrf` | 44 | top5_per_100 | 17.5 | 17.5 | +0.0 |
| flakebench | CodeBERT CE | `codebert_ce_sixway` → `codebert_ce_sixway_xrf` | 44 | top10_per_100 | 12.2 | 11.9 | -0.2 |
| flakebench | CodeBERT CE | `codebert_ce_sixway` → `codebert_ce_sixway_xrf` | 44 | brier_skill | -0.022 | -0.038 | -0.016 |
| flakebench | CodeBERT CE | `codebert_ce_sixway` → `codebert_ce_sixway_xrf` | 44 | macro_f1|raw | 0.235 | 0.227 | -0.008 |
| flakebench | CodeBERT CE | `codebert_ce_sixway` → `codebert_ce_sixway_xrf` | 44 | top1|raw | 0.362 | 0.317 | -0.045 |
| flakebench | CodeBERT CE | `codebert_ce_sixway` → `codebert_ce_sixway_xrf` | 44 | macro_f1|bcts | 0.220 | 0.179 | -0.041 |
| flakebench | CodeBERT CE | `codebert_ce_sixway` → `codebert_ce_sixway_xrf` | 44 | top1|bcts | 0.344 | 0.322 | -0.022 |
| flakebench | RLCD Laya-512 | `laya512_rlcd_advnone_sixway` → `laya512_rlcd_advnone_sixway_xrf` | 42 | auprc_fold | 0.101 | 0.133 | +0.032 |
| flakebench | RLCD Laya-512 | `laya512_rlcd_advnone_sixway` → `laya512_rlcd_advnone_sixway_xrf` | 42 | top1_per_100 | 12.2 | 15.8 | +3.7 |
| flakebench | RLCD Laya-512 | `laya512_rlcd_advnone_sixway` → `laya512_rlcd_advnone_sixway_xrf` | 42 | top5_per_100 | 14.9 | 19.5 | +4.6 |
| flakebench | RLCD Laya-512 | `laya512_rlcd_advnone_sixway` → `laya512_rlcd_advnone_sixway_xrf` | 42 | top10_per_100 | 11.7 | 12.8 | +1.1 |
| flakebench | RLCD Laya-512 | `laya512_rlcd_advnone_sixway` → `laya512_rlcd_advnone_sixway_xrf` | 42 | brier_skill | -0.000 | 0.032 | +0.032 |
| flakebench | RLCD Laya-512 | `laya512_rlcd_advnone_sixway` → `laya512_rlcd_advnone_sixway_xrf` | 42 | macro_f1|raw | 0.516 | 0.480 | -0.037 |
| flakebench | RLCD Laya-512 | `laya512_rlcd_advnone_sixway` → `laya512_rlcd_advnone_sixway_xrf` | 42 | top1|raw | 0.574 | 0.542 | -0.033 |
| flakebench | RLCD Laya-512 | `laya512_rlcd_advnone_sixway` → `laya512_rlcd_advnone_sixway_xrf` | 42 | macro_f1|bcts | 0.392 | 0.381 | -0.011 |
| flakebench | RLCD Laya-512 | `laya512_rlcd_advnone_sixway` → `laya512_rlcd_advnone_sixway_xrf` | 42 | top1|bcts | 0.449 | 0.428 | -0.022 |
| flakebench | RLCD Laya-512 | `laya512_rlcd_advnone_sixway` → `laya512_rlcd_advnone_sixway_xrf` | 43 | auprc_fold | 0.116 | 0.133 | +0.018 |
| flakebench | RLCD Laya-512 | `laya512_rlcd_advnone_sixway` → `laya512_rlcd_advnone_sixway_xrf` | 43 | top1_per_100 | 23.1 | 23.3 | +0.1 |
| flakebench | RLCD Laya-512 | `laya512_rlcd_advnone_sixway` → `laya512_rlcd_advnone_sixway_xrf` | 43 | top5_per_100 | 14.4 | 18.0 | +3.7 |
| flakebench | RLCD Laya-512 | `laya512_rlcd_advnone_sixway` → `laya512_rlcd_advnone_sixway_xrf` | 43 | top10_per_100 | 11.3 | 12.9 | +1.6 |
| flakebench | RLCD Laya-512 | `laya512_rlcd_advnone_sixway` → `laya512_rlcd_advnone_sixway_xrf` | 43 | brier_skill | 0.008 | 0.031 | +0.023 |
| flakebench | RLCD Laya-512 | `laya512_rlcd_advnone_sixway` → `laya512_rlcd_advnone_sixway_xrf` | 43 | macro_f1|raw | 0.397 | 0.532 | +0.136 |
| flakebench | RLCD Laya-512 | `laya512_rlcd_advnone_sixway` → `laya512_rlcd_advnone_sixway_xrf` | 43 | top1|raw | 0.447 | 0.589 | +0.141 |
| flakebench | RLCD Laya-512 | `laya512_rlcd_advnone_sixway` → `laya512_rlcd_advnone_sixway_xrf` | 43 | macro_f1|bcts | 0.287 | 0.487 | +0.201 |
| flakebench | RLCD Laya-512 | `laya512_rlcd_advnone_sixway` → `laya512_rlcd_advnone_sixway_xrf` | 43 | top1|bcts | 0.362 | 0.536 | +0.174 |
| flakebench | RLCD Laya-512 | `laya512_rlcd_advnone_sixway` → `laya512_rlcd_advnone_sixway_xrf` | 44 | auprc_fold | 0.137 | 0.104 | -0.033 |
| flakebench | RLCD Laya-512 | `laya512_rlcd_advnone_sixway` → `laya512_rlcd_advnone_sixway_xrf` | 44 | top1_per_100 | 21.9 | 13.4 | -8.5 |
| flakebench | RLCD Laya-512 | `laya512_rlcd_advnone_sixway` → `laya512_rlcd_advnone_sixway_xrf` | 44 | top5_per_100 | 14.9 | 12.2 | -2.7 |
| flakebench | RLCD Laya-512 | `laya512_rlcd_advnone_sixway` → `laya512_rlcd_advnone_sixway_xrf` | 44 | top10_per_100 | 11.4 | 9.3 | -2.2 |
| flakebench | RLCD Laya-512 | `laya512_rlcd_advnone_sixway` → `laya512_rlcd_advnone_sixway_xrf` | 44 | brier_skill | 0.015 | 0.021 | +0.006 |
| flakebench | RLCD Laya-512 | `laya512_rlcd_advnone_sixway` → `laya512_rlcd_advnone_sixway_xrf` | 44 | macro_f1|raw | 0.320 | 0.299 | -0.021 |
| flakebench | RLCD Laya-512 | `laya512_rlcd_advnone_sixway` → `laya512_rlcd_advnone_sixway_xrf` | 44 | top1|raw | 0.373 | 0.418 | +0.045 |
| flakebench | RLCD Laya-512 | `laya512_rlcd_advnone_sixway` → `laya512_rlcd_advnone_sixway_xrf` | 44 | macro_f1|bcts | 0.302 | 0.187 | -0.115 |
| flakebench | RLCD Laya-512 | `laya512_rlcd_advnone_sixway` → `laya512_rlcd_advnone_sixway_xrf` | 44 | top1|bcts | 0.362 | 0.312 | -0.051 |
| flakebench | CE-only Laya-512 | `laya512_ce_sixway` → `laya512_ce_sixway_xrf` | 42 | auprc_fold | 0.118 | 0.129 | +0.011 |
| flakebench | CE-only Laya-512 | `laya512_ce_sixway` → `laya512_ce_sixway_xrf` | 42 | top1_per_100 | 17.1 | 15.8 | -1.2 |
| flakebench | CE-only Laya-512 | `laya512_ce_sixway` → `laya512_ce_sixway_xrf` | 42 | top5_per_100 | 17.1 | 16.1 | -1.0 |
| flakebench | CE-only Laya-512 | `laya512_ce_sixway` → `laya512_ce_sixway_xrf` | 42 | top10_per_100 | 12.5 | 13.3 | +0.7 |
| flakebench | CE-only Laya-512 | `laya512_ce_sixway` → `laya512_ce_sixway_xrf` | 42 | brier_skill | -0.007 | 0.027 | +0.034 |
| flakebench | CE-only Laya-512 | `laya512_ce_sixway` → `laya512_ce_sixway_xrf` | 42 | macro_f1|raw | 0.461 | 0.519 | +0.058 |
| flakebench | CE-only Laya-512 | `laya512_ce_sixway` → `laya512_ce_sixway_xrf` | 42 | top1|raw | 0.534 | 0.553 | +0.018 |
| flakebench | CE-only Laya-512 | `laya512_ce_sixway` → `laya512_ce_sixway_xrf` | 42 | macro_f1|bcts | 0.313 | 0.333 | +0.020 |
| flakebench | CE-only Laya-512 | `laya512_ce_sixway` → `laya512_ce_sixway_xrf` | 42 | top1|bcts | 0.395 | 0.395 | +0.000 |
| flakebench | CE-only Laya-512 | `laya512_ce_sixway` → `laya512_ce_sixway_xrf` | 43 | auprc_fold | 0.125 | 0.131 | +0.007 |
| flakebench | CE-only Laya-512 | `laya512_ce_sixway` → `laya512_ce_sixway_xrf` | 43 | top1_per_100 | 24.4 | 18.3 | -6.1 |
| flakebench | CE-only Laya-512 | `laya512_ce_sixway` → `laya512_ce_sixway_xrf` | 43 | top5_per_100 | 15.6 | 16.6 | +1.0 |
| flakebench | CE-only Laya-512 | `laya512_ce_sixway` → `laya512_ce_sixway_xrf` | 43 | top10_per_100 | 11.1 | 12.2 | +1.1 |
| flakebench | CE-only Laya-512 | `laya512_ce_sixway` → `laya512_ce_sixway_xrf` | 43 | brier_skill | 0.025 | 0.025 | +0.000 |
| flakebench | CE-only Laya-512 | `laya512_ce_sixway` → `laya512_ce_sixway_xrf` | 43 | macro_f1|raw | 0.501 | 0.550 | +0.049 |
| flakebench | CE-only Laya-512 | `laya512_ce_sixway` → `laya512_ce_sixway_xrf` | 43 | top1|raw | 0.543 | 0.584 | +0.041 |
| flakebench | CE-only Laya-512 | `laya512_ce_sixway` → `laya512_ce_sixway_xrf` | 43 | macro_f1|bcts | 0.335 | 0.366 | +0.031 |
| flakebench | CE-only Laya-512 | `laya512_ce_sixway` → `laya512_ce_sixway_xrf` | 43 | top1|bcts | 0.395 | 0.413 | +0.018 |
| flakebench | CE-only Laya-512 | `laya512_ce_sixway` → `laya512_ce_sixway_xrf` | 44 | auprc_fold | 0.117 | 0.129 | +0.012 |
| flakebench | CE-only Laya-512 | `laya512_ce_sixway` → `laya512_ce_sixway_xrf` | 44 | top1_per_100 | 32.9 | 25.7 | -7.2 |
| flakebench | CE-only Laya-512 | `laya512_ce_sixway` → `laya512_ce_sixway_xrf` | 44 | top5_per_100 | 13.6 | 15.6 | +1.9 |
| flakebench | CE-only Laya-512 | `laya512_ce_sixway` → `laya512_ce_sixway_xrf` | 44 | top10_per_100 | 10.2 | 11.1 | +0.9 |
| flakebench | CE-only Laya-512 | `laya512_ce_sixway` → `laya512_ce_sixway_xrf` | 44 | brier_skill | 0.002 | 0.023 | +0.021 |
| flakebench | CE-only Laya-512 | `laya512_ce_sixway` → `laya512_ce_sixway_xrf` | 44 | macro_f1|raw | 0.233 | 0.515 | +0.282 |
| flakebench | CE-only Laya-512 | `laya512_ce_sixway` → `laya512_ce_sixway_xrf` | 44 | top1|raw | 0.318 | 0.596 | +0.278 |
| flakebench | CE-only Laya-512 | `laya512_ce_sixway` → `laya512_ce_sixway_xrf` | 44 | macro_f1|bcts | 0.183 | 0.300 | +0.117 |
| flakebench | CE-only Laya-512 | `laya512_ce_sixway` → `laya512_ce_sixway_xrf` | 44 | top1|bcts | 0.264 | 0.351 | +0.087 |
| idoft | CodeBERT CE | `codebert_ce_idoft` → `codebert_ce_idoft_xfb` | 42 | auprc_fold | 0.937 | 0.939 | +0.002 |
| idoft | CodeBERT CE | `codebert_ce_idoft` → `codebert_ce_idoft_xfb` | 42 | brier_skill | 0.077 | 0.078 | +0.001 |
| idoft | RLCD Laya-512 | `laya512_rlcd_advnone_idoft` → `laya512_rlcd_advnone_idoft_xfb` | 42 | auprc_fold | 0.938 | 0.937 | -0.001 |
| idoft | RLCD Laya-512 | `laya512_rlcd_advnone_idoft` → `laya512_rlcd_advnone_idoft_xfb` | 42 | brier_skill | 0.112 | 0.083 | -0.029 |
| idoft | CE-only Laya-512 | `laya512_ce_idoft` → `laya512_ce_idoft_xfb` | 42 | auprc_fold | 0.924 | 0.940 | +0.016 |
| idoft | CE-only Laya-512 | `laya512_ce_idoft` → `laya512_ce_idoft_xfb` | 42 | brier_skill | 0.049 | 0.094 | +0.045 |
| reproflake | CodeBERT CE | `codebert_ce_reproflake` → `codebert_ce_reproflake_xfb` | 42 | four_way|raw | 0.214 | 0.214 | -0.000 |
| reproflake | CodeBERT CE | `codebert_ce_reproflake` → `codebert_ce_reproflake_xfb` | 42 | idodtd|raw | 0.400 | 0.426 | +0.025 |
| reproflake | CodeBERT CE | `codebert_ce_reproflake` → `codebert_ce_reproflake_xfb` | 42 | top1|raw | 0.696 | 0.690 | -0.006 |
| reproflake | CodeBERT CE | `codebert_ce_reproflake` → `codebert_ce_reproflake_xfb` | 42 | four_way|bcts | 0.236 | 0.233 | -0.003 |
| reproflake | CodeBERT CE | `codebert_ce_reproflake` → `codebert_ce_reproflake_xfb` | 42 | idodtd|bcts | 0.333 | 0.331 | -0.002 |
| reproflake | CodeBERT CE | `codebert_ce_reproflake` → `codebert_ce_reproflake_xfb` | 42 | top1|bcts | 0.666 | 0.668 | +0.002 |
| reproflake | CodeBERT CE | `codebert_ce_reproflake` → `codebert_ce_reproflake_xfb` | 43 | four_way|raw | 0.284 | 0.278 | -0.006 |
| reproflake | CodeBERT CE | `codebert_ce_reproflake` → `codebert_ce_reproflake_xfb` | 43 | idodtd|raw | 0.400 | 0.392 | -0.008 |
| reproflake | CodeBERT CE | `codebert_ce_reproflake` → `codebert_ce_reproflake_xfb` | 43 | top1|raw | 0.735 | 0.730 | -0.005 |
| reproflake | CodeBERT CE | `codebert_ce_reproflake` → `codebert_ce_reproflake_xfb` | 43 | four_way|bcts | 0.259 | 0.265 | +0.007 |
| reproflake | CodeBERT CE | `codebert_ce_reproflake` → `codebert_ce_reproflake_xfb` | 43 | idodtd|bcts | 0.367 | 0.376 | +0.009 |
| reproflake | CodeBERT CE | `codebert_ce_reproflake` → `codebert_ce_reproflake_xfb` | 43 | top1|bcts | 0.673 | 0.693 | +0.020 |
| reproflake | CodeBERT CE | `codebert_ce_reproflake` → `codebert_ce_reproflake_xfb` | 44 | four_way|raw | 0.253 | 0.259 | +0.006 |
| reproflake | CodeBERT CE | `codebert_ce_reproflake` → `codebert_ce_reproflake_xfb` | 44 | idodtd|raw | 0.351 | 0.359 | +0.008 |
| reproflake | CodeBERT CE | `codebert_ce_reproflake` → `codebert_ce_reproflake_xfb` | 44 | top1|raw | 0.708 | 0.710 | +0.002 |
| reproflake | CodeBERT CE | `codebert_ce_reproflake` → `codebert_ce_reproflake_xfb` | 44 | four_way|bcts | 0.245 | 0.252 | +0.007 |
| reproflake | CodeBERT CE | `codebert_ce_reproflake` → `codebert_ce_reproflake_xfb` | 44 | idodtd|bcts | 0.348 | 0.356 | +0.008 |
| reproflake | CodeBERT CE | `codebert_ce_reproflake` → `codebert_ce_reproflake_xfb` | 44 | top1|bcts | 0.672 | 0.676 | +0.004 |
| reproflake | FlakyLens focal | `codebert_focal_reproflake` → `codebert_focal_reproflake_xfb` | 42 | four_way|raw | 0.343 | 0.327 | -0.016 |
| reproflake | FlakyLens focal | `codebert_focal_reproflake` → `codebert_focal_reproflake_xfb` | 42 | idodtd|raw | 0.492 | 0.459 | -0.033 |
| reproflake | FlakyLens focal | `codebert_focal_reproflake` → `codebert_focal_reproflake_xfb` | 42 | top1|raw | 0.650 | 0.627 | -0.023 |
| reproflake | FlakyLens focal | `codebert_focal_reproflake` → `codebert_focal_reproflake_xfb` | 42 | four_way|bcts | 0.282 | 0.259 | -0.024 |
| reproflake | FlakyLens focal | `codebert_focal_reproflake` → `codebert_focal_reproflake_xfb` | 42 | idodtd|bcts | 0.392 | 0.365 | -0.027 |
| reproflake | FlakyLens focal | `codebert_focal_reproflake` → `codebert_focal_reproflake_xfb` | 42 | top1|bcts | 0.662 | 0.666 | +0.004 |
| reproflake | FlakyLens focal | `codebert_focal_reproflake` → `codebert_focal_reproflake_xfb` | 43 | four_way|raw | 0.272 | 0.282 | +0.011 |
| reproflake | FlakyLens focal | `codebert_focal_reproflake` → `codebert_focal_reproflake_xfb` | 43 | idodtd|raw | 0.369 | 0.384 | +0.015 |
| reproflake | FlakyLens focal | `codebert_focal_reproflake` → `codebert_focal_reproflake_xfb` | 43 | top1|raw | 0.518 | 0.574 | +0.056 |
| reproflake | FlakyLens focal | `codebert_focal_reproflake` → `codebert_focal_reproflake_xfb` | 43 | four_way|bcts | 0.299 | 0.294 | -0.005 |
| reproflake | FlakyLens focal | `codebert_focal_reproflake` → `codebert_focal_reproflake_xfb` | 43 | idodtd|bcts | 0.420 | 0.413 | -0.007 |
| reproflake | FlakyLens focal | `codebert_focal_reproflake` → `codebert_focal_reproflake_xfb` | 43 | top1|bcts | 0.705 | 0.718 | +0.014 |
| reproflake | FlakyLens focal | `codebert_focal_reproflake` → `codebert_focal_reproflake_xfb` | 44 | four_way|raw | 0.355 | 0.352 | -0.003 |
| reproflake | FlakyLens focal | `codebert_focal_reproflake` → `codebert_focal_reproflake_xfb` | 44 | idodtd|raw | 0.500 | 0.496 | -0.004 |
| reproflake | FlakyLens focal | `codebert_focal_reproflake` → `codebert_focal_reproflake_xfb` | 44 | top1|raw | 0.652 | 0.645 | -0.007 |
| reproflake | FlakyLens focal | `codebert_focal_reproflake` → `codebert_focal_reproflake_xfb` | 44 | four_way|bcts | 0.319 | 0.314 | -0.005 |
| reproflake | FlakyLens focal | `codebert_focal_reproflake` → `codebert_focal_reproflake_xfb` | 44 | idodtd|bcts | 0.445 | 0.439 | -0.006 |
| reproflake | FlakyLens focal | `codebert_focal_reproflake` → `codebert_focal_reproflake_xfb` | 44 | top1|bcts | 0.676 | 0.673 | -0.003 |
| reproflake | RLCD Laya-512 | `laya512_rlcd_advnone_reproflake` → `laya512_rlcd_advnone_reproflake_xfb` | 42 | four_way|raw | 0.312 | 0.291 | -0.021 |
| reproflake | RLCD Laya-512 | `laya512_rlcd_advnone_reproflake` → `laya512_rlcd_advnone_reproflake_xfb` | 42 | idodtd|raw | 0.418 | 0.411 | -0.007 |
| reproflake | RLCD Laya-512 | `laya512_rlcd_advnone_reproflake` → `laya512_rlcd_advnone_reproflake_xfb` | 42 | top1|raw | 0.705 | 0.715 | +0.011 |
| reproflake | RLCD Laya-512 | `laya512_rlcd_advnone_reproflake` → `laya512_rlcd_advnone_reproflake_xfb` | 42 | four_way|bcts | 0.296 | 0.300 | +0.004 |
| reproflake | RLCD Laya-512 | `laya512_rlcd_advnone_reproflake` → `laya512_rlcd_advnone_reproflake_xfb` | 42 | idodtd|bcts | 0.421 | 0.419 | -0.002 |
| reproflake | RLCD Laya-512 | `laya512_rlcd_advnone_reproflake` → `laya512_rlcd_advnone_reproflake_xfb` | 42 | top1|bcts | 0.702 | 0.705 | +0.002 |
| reproflake | RLCD Laya-512 | `laya512_rlcd_advnone_reproflake` → `laya512_rlcd_advnone_reproflake_xfb` | 43 | four_way|raw | 0.253 | 0.244 | -0.008 |
| reproflake | RLCD Laya-512 | `laya512_rlcd_advnone_reproflake` → `laya512_rlcd_advnone_reproflake_xfb` | 43 | idodtd|raw | 0.356 | 0.345 | -0.011 |
| reproflake | RLCD Laya-512 | `laya512_rlcd_advnone_reproflake` → `laya512_rlcd_advnone_reproflake_xfb` | 43 | top1|raw | 0.710 | 0.698 | -0.012 |
| reproflake | RLCD Laya-512 | `laya512_rlcd_advnone_reproflake` → `laya512_rlcd_advnone_reproflake_xfb` | 43 | four_way|bcts | 0.306 | 0.257 | -0.049 |
| reproflake | RLCD Laya-512 | `laya512_rlcd_advnone_reproflake` → `laya512_rlcd_advnone_reproflake_xfb` | 43 | idodtd|bcts | 0.428 | 0.363 | -0.065 |
| reproflake | RLCD Laya-512 | `laya512_rlcd_advnone_reproflake` → `laya512_rlcd_advnone_reproflake_xfb` | 43 | top1|bcts | 0.709 | 0.699 | -0.010 |
| reproflake | RLCD Laya-512 | `laya512_rlcd_advnone_reproflake` → `laya512_rlcd_advnone_reproflake_xfb` | 44 | four_way|raw | 0.233 | 0.312 | +0.079 |
| reproflake | RLCD Laya-512 | `laya512_rlcd_advnone_reproflake` → `laya512_rlcd_advnone_reproflake_xfb` | 44 | idodtd|raw | 0.336 | 0.453 | +0.117 |
| reproflake | RLCD Laya-512 | `laya512_rlcd_advnone_reproflake` → `laya512_rlcd_advnone_reproflake_xfb` | 44 | top1|raw | 0.721 | 0.725 | +0.004 |
| reproflake | RLCD Laya-512 | `laya512_rlcd_advnone_reproflake` → `laya512_rlcd_advnone_reproflake_xfb` | 44 | four_way|bcts | 0.275 | 0.309 | +0.034 |
| reproflake | RLCD Laya-512 | `laya512_rlcd_advnone_reproflake` → `laya512_rlcd_advnone_reproflake_xfb` | 44 | idodtd|bcts | 0.387 | 0.437 | +0.051 |
| reproflake | RLCD Laya-512 | `laya512_rlcd_advnone_reproflake` → `laya512_rlcd_advnone_reproflake_xfb` | 44 | top1|bcts | 0.719 | 0.683 | -0.036 |
| reproflake | CE-only Laya-512 | `laya512_ce_reproflake` → `laya512_ce_reproflake_xfb` | 42 | four_way|raw | 0.315 | 0.310 | -0.006 |
| reproflake | CE-only Laya-512 | `laya512_ce_reproflake` → `laya512_ce_reproflake_xfb` | 42 | idodtd|raw | 0.438 | 0.432 | -0.006 |
| reproflake | CE-only Laya-512 | `laya512_ce_reproflake` → `laya512_ce_reproflake_xfb` | 42 | top1|raw | 0.691 | 0.713 | +0.022 |
| reproflake | CE-only Laya-512 | `laya512_ce_reproflake` → `laya512_ce_reproflake_xfb` | 42 | four_way|bcts | 0.295 | 0.307 | +0.012 |
| reproflake | CE-only Laya-512 | `laya512_ce_reproflake` → `laya512_ce_reproflake_xfb` | 42 | idodtd|bcts | 0.417 | 0.433 | +0.016 |
| reproflake | CE-only Laya-512 | `laya512_ce_reproflake` → `laya512_ce_reproflake_xfb` | 42 | top1|bcts | 0.675 | 0.696 | +0.021 |
| reproflake | CE-only Laya-512 | `laya512_ce_reproflake` → `laya512_ce_reproflake_xfb` | 43 | four_way|raw | 0.270 | 0.263 | -0.008 |
| reproflake | CE-only Laya-512 | `laya512_ce_reproflake` → `laya512_ce_reproflake_xfb` | 43 | idodtd|raw | 0.387 | 0.370 | -0.017 |
| reproflake | CE-only Laya-512 | `laya512_ce_reproflake` → `laya512_ce_reproflake_xfb` | 43 | top1|raw | 0.719 | 0.710 | -0.009 |
| reproflake | CE-only Laya-512 | `laya512_ce_reproflake` → `laya512_ce_reproflake_xfb` | 43 | four_way|bcts | 0.305 | 0.309 | +0.005 |
| reproflake | CE-only Laya-512 | `laya512_ce_reproflake` → `laya512_ce_reproflake_xfb` | 43 | idodtd|bcts | 0.435 | 0.432 | -0.003 |
| reproflake | CE-only Laya-512 | `laya512_ce_reproflake` → `laya512_ce_reproflake_xfb` | 43 | top1|bcts | 0.717 | 0.681 | -0.036 |
| reproflake | CE-only Laya-512 | `laya512_ce_reproflake` → `laya512_ce_reproflake_xfb` | 44 | four_way|raw | 0.320 | 0.278 | -0.041 |
| reproflake | CE-only Laya-512 | `laya512_ce_reproflake` → `laya512_ce_reproflake_xfb` | 44 | idodtd|raw | 0.453 | 0.391 | -0.061 |
| reproflake | CE-only Laya-512 | `laya512_ce_reproflake` → `laya512_ce_reproflake_xfb` | 44 | top1|raw | 0.723 | 0.725 | +0.002 |
| reproflake | CE-only Laya-512 | `laya512_ce_reproflake` → `laya512_ce_reproflake_xfb` | 44 | four_way|bcts | 0.362 | 0.344 | -0.018 |
| reproflake | CE-only Laya-512 | `laya512_ce_reproflake` → `laya512_ce_reproflake_xfb` | 44 | idodtd|bcts | 0.509 | 0.485 | -0.025 |
| reproflake | CE-only Laya-512 | `laya512_ce_reproflake` → `laya512_ce_reproflake_xfb` | 44 | top1|bcts | 0.712 | 0.691 | -0.021 |

## Jev's repeat run

| Table | Arm | Statistic | Run 1 | Run 2 | d |
|---|---|---|---|---|---|
| idoft | test_only | AUPRC (pooled), raw | 0.890 | 0.891 | +0.001 |
| idoft | no_sentence | AUPRC (pooled), raw | 0.891 | 0.890 | -0.000 |
| idoft | sentence | AUPRC (pooled), raw | 0.898 | 0.898 | +0.001 |
| idoft | test_only | Brier skill, Platt | -0.054 | -0.057 | -0.003 |
| idoft | no_sentence | Brier skill, Platt | 0.000 | 0.001 | +0.001 |
| idoft | sentence | Brier skill, Platt | 0.007 | 0.004 | -0.003 |
| reproflake | test_only | four-way macro-F1, raw | 0.374 | 0.377 | +0.003 |
| reproflake | no_sentence | four-way macro-F1, raw | 0.462 | 0.468 | +0.005 |
| reproflake | sentence | four-way macro-F1, raw | 0.471 | 0.474 | +0.003 |
| reproflake | test_only | four-way macro-F1, BCTS | 0.540 | 0.538 | -0.003 |
| reproflake | no_sentence | four-way macro-F1, BCTS | 0.456 | 0.464 | +0.008 |
| reproflake | sentence | four-way macro-F1, BCTS | 0.496 | 0.497 | +0.001 |
| reproflake | test_only | ID/OD/TD macro-F1, raw | 0.526 | 0.523 | -0.003 |
| reproflake | no_sentence | ID/OD/TD macro-F1, raw | 0.657 | 0.664 | +0.006 |
| reproflake | sentence | ID/OD/TD macro-F1, raw | 0.671 | 0.668 | -0.003 |
| reproflake | test_only | ID/OD/TD macro-F1, BCTS | 0.578 | 0.580 | +0.002 |
| reproflake | no_sentence | ID/OD/TD macro-F1, BCTS | 0.618 | 0.624 | +0.006 |
| reproflake | sentence | ID/OD/TD macro-F1, BCTS | 0.676 | 0.690 | +0.014 |
