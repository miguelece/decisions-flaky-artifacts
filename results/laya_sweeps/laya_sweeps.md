# Laya three-seed sweeps

> **Superseded (2026-11-02).** Six-way rows use the default BCTS fit; pooled AUPRC. Use results/per_category/per_category.md; results/fold_detection/fold_detection.md instead.

Mean ± SD (min to max) over the scored seeds of 42, 43, 44; each seed pools folds 1-4. Calibration is refitted per fold on validation ids only. Differences: project-clustered paired bootstrap, 1,000 resamples, 95% intervals.

## FlakeBench, detection head (calibration: Platt)

| Model | Seeds | AUPRC | vs length-only | vs length + surface features | Brier skill raw | Brier skill Platt | Resolution Platt | ECE flaky-class raw / Platt |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone | 42, 43, 44 | 0.081 ± 0.008 (0.074 to 0.090) | +0.006 ± 0.008 (-0.001 to +0.015) (0/3 seeds above, interval excludes zero) | -0.052 ± 0.008 (-0.059 to -0.043) (0/3) | -0.005 ± 0.018 (-0.026 to 0.007) | 0.007 ± 0.005 (0.001 to 0.011) | 0.0006 ± 0.0001 (0.0005 to 0.0007) | 0.0227 / 0.0086 |
| laya512_ce | 42, 43, 44 | 0.086 ± 0.014 (0.078 to 0.102) | +0.011 ± 0.014 (+0.003 to +0.027) (0/3 seeds above, interval excludes zero) | -0.047 ± 0.014 (-0.055 to -0.031) (0/3) | -0.007 ± 0.019 (-0.019 to 0.016) | 0.008 ± 0.016 (-0.002 to 0.026) | 0.0008 ± 0.0002 (0.0006 to 0.0010) | 0.0239 / 0.0090 |

Baselines on the same tests: length-only AUPRC 0.075, length + surface features 0.133.

Per seed (raw AUPRC [95% CI]):

| Run | Seed | AUPRC [95% CI] | vs length-only | vs length + surface features | Best epoch, folds 1-4 |
|---|---|---|---|---|---|
| laya512_rlcd_advnone | 42 | 0.090 [0.060, 0.130] | +0.015 [-0.009, +0.043] | -0.043 [-0.104, +0.002] | 1 / 3 / 2 / 2 |
| laya512_rlcd_advnone | 43 | 0.079 [0.051, 0.135] | +0.004 [-0.020, +0.044] | -0.054 [-0.113, +0.003] | 2 / 2 / 2 / 2 |
| laya512_rlcd_advnone | 44 | 0.074 [0.056, 0.099] | -0.001 [-0.021, +0.020] | -0.059 [-0.109, -0.024] | 1 / 1 / 1 / 1 |
| laya512_ce | 42 | 0.079 [0.056, 0.111] | +0.004 [-0.018, +0.023] | -0.054 [-0.106, -0.016] | 1 / 2 / 2 / 1 |
| laya512_ce | 43 | 0.102 [0.072, 0.146] | +0.027 [-0.003, +0.063] | -0.031 [-0.092, +0.017] | 2 / 2 / 2 / 2 |
| laya512_ce | 44 | 0.078 [0.053, 0.127] | +0.003 [-0.019, +0.039] | -0.055 [-0.107, -0.007] | 1 / 1 / 1 / 1 |

RLCD minus CE-only, same seed and tests (reported only):

| Seed | Raw AUPRC | Brier skill Platt |
|---|---|---|
| 42 | +0.011 [-0.013, +0.041] | +0.012 [-0.010, +0.035] |
| 43 | -0.023 [-0.062, +0.019] | -0.018 [-0.040, +0.010] |
| 44 | -0.004 [-0.043, +0.022] | +0.001 [-0.034, +0.030] |

## FlakeBench, six-way head (calibration: BCTS)

| Model | Seeds | AUPRC | vs length-only | vs length + surface features | Brier skill raw | Brier skill BCTS | Resolution BCTS | ECE flaky-class raw / BCTS |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_sixway | 42, 43, 44 | 0.099 ± 0.003 (0.097 to 0.103) | +0.024 ± 0.003 (+0.022 to +0.028) (0/3 seeds above, interval excludes zero) | -0.034 ± 0.003 (-0.036 to -0.030) (0/3) | -0.015 ± 0.046 (-0.067 to 0.012) | 0.006 ± 0.008 (-0.002 to 0.015) | 0.0012 ± 0.0002 (0.0010 to 0.0014) | 0.0251 / 0.0127 |
| laya512_ce_sixway | 42, 43, 44 | 0.105 ± 0.006 (0.099 to 0.111) | +0.030 ± 0.006 (+0.024 to +0.036) (0/3 seeds above, interval excludes zero) | -0.028 ± 0.006 (-0.034 to -0.022) (0/3) | 0.003 ± 0.028 (-0.030 to 0.020) | 0.004 ± 0.034 (-0.035 to 0.028) | 0.0014 ± 0.0004 (0.0012 to 0.0018) | 0.0240 / 0.0100 |

Baselines on the same tests: length-only AUPRC 0.075, length + surface features 0.133.

Category metrics (per-category AUPRC: P(category), that category's flaky tests against all other tests; flaky-only macro-F1: argmax over the five flaky categories, flaky tests only):

| Model | Method | Macro-F1 pooled | Macro-F1 per-fold mean | Flaky-only macro-F1 | AUPRC async wait | AUPRC concurrency | AUPRC time | AUPRC unordered collections | AUPRC test order dependency | Mean category AUPRC |
|---|---|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_sixway | raw | 0.169 ± 0.005 (0.164 to 0.174) | 0.166 ± 0.002 (0.164 to 0.169) | 0.411 ± 0.099 (0.320 to 0.516) | 0.103 ± 0.010 | 0.047 ± 0.029 | 0.036 ± 0.019 | 0.015 ± 0.008 | 0.011 ± 0.001 | 0.042 ± 0.003 (0.038 to 0.044) |
| laya512_rlcd_advnone_sixway | bcts | 0.164 ± 0.000 (0.164 to 0.164) | 0.164 ± 0.000 (0.164 to 0.164) | 0.296 ± 0.062 (0.256 to 0.368) | 0.102 ± 0.005 | 0.028 ± 0.010 | 0.034 ± 0.011 | 0.017 ± 0.006 | 0.010 ± 0.000 | 0.038 ± 0.003 (0.035 to 0.042) |
| laya512_ce_sixway | raw | 0.166 ± 0.004 (0.164 to 0.171) | 0.166 ± 0.003 (0.164 to 0.169) | 0.398 ± 0.145 (0.233 to 0.501) | 0.093 ± 0.017 | 0.029 ± 0.009 | 0.032 ± 0.019 | 0.013 ± 0.002 | 0.011 ± 0.002 | 0.035 ± 0.008 (0.027 to 0.040) |
| laya512_ce_sixway | bcts | 0.170 ± 0.003 (0.168 to 0.174) | 0.168 ± 0.001 (0.168 to 0.169) | 0.270 ± 0.074 (0.185 to 0.317) | 0.104 ± 0.008 | 0.024 ± 0.006 | 0.031 ± 0.017 | 0.012 ± 0.004 | 0.010 ± 0.000 | 0.036 ± 0.007 (0.029 to 0.042) |
| base rate | — | — | — | — | 0.0093 | 0.0045 | 0.0040 | 0.0049 | 0.0110 | 0.0067 |

Flaky-only macro-F1 floors (each test fold uses its own training set): most common training category 0.098; categories drawn at the training shares 0.181 ± 0.023.

Per seed (raw AUPRC [95% CI]):

| Run | Seed | AUPRC [95% CI] | vs length-only | vs length + surface features | Best epoch, folds 1-4 | Macro-F1 raw / BCTS | Flaky-only macro-F1 raw / BCTS |
|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_sixway | 42 | 0.097 [0.069, 0.138] | +0.022 [-0.003, +0.058] | -0.036 [-0.093, +0.009] | 2 / 3 / 2 / 3 | 0.174 / 0.164 | 0.516 / 0.368 |
| laya512_rlcd_advnone_sixway | 43 | 0.098 [0.069, 0.146] | +0.023 [-0.002, +0.061] | -0.035 [-0.090, +0.016] | 2 / 2 / 2 / 2 | 0.164 / 0.164 | 0.397 / 0.264 |
| laya512_rlcd_advnone_sixway | 44 | 0.103 [0.063, 0.167] | +0.028 [-0.007, +0.083] | -0.030 [-0.097, +0.036] | 1 / 2 / 1 / 2 | 0.168 / 0.164 | 0.320 / 0.256 |
| laya512_ce_sixway | 42 | 0.099 [0.066, 0.152] | +0.024 [-0.004, +0.063] | -0.034 [-0.095, +0.021] | 2 / 2 / 2 / 1 | 0.171 / 0.174 | 0.461 / 0.308 |
| laya512_ce_sixway | 43 | 0.111 [0.069, 0.175] | +0.036 [-0.003, +0.087] | -0.022 [-0.093, +0.042] | 2 / 2 / 2 / 2 | 0.164 / 0.168 | 0.501 / 0.317 |
| laya512_ce_sixway | 44 | 0.105 [0.064, 0.197] | +0.031 [-0.007, +0.108] | -0.027 [-0.091, +0.054] | 1 / 2 / 1 / 1 | 0.164 / 0.168 | 0.233 / 0.185 |

RLCD minus CE-only, same seed and tests (reported only):

| Seed | Raw AUPRC | Brier skill BCTS |
|---|---|---|
| 42 | -0.002 [-0.039, +0.029] | +0.033 [-0.035, +0.135] |
| 43 | -0.013 [-0.042, +0.013] | -0.021 [-0.066, +0.015] |
| 44 | -0.002 [-0.075, +0.046] | -0.005 [-0.044, +0.029] |

## IDoFT, detection head (calibration: Platt)

| Model | Seeds | AUPRC | vs length-only | vs length + surface features | Brier skill raw | Brier skill Platt | Resolution Platt | ECE flaky-class raw / Platt | AUPRC, non-flaky positive |
|---|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_idoft_xfb | 42, 43, 44 | 0.930 ± 0.013 (0.917 to 0.943) | +0.049 ± 0.013 (+0.036 to +0.062) (3/3 seeds above, interval excludes zero) | +0.057 ± 0.013 (+0.045 to +0.070) (3/3) | 0.057 ± 0.018 (0.046 to 0.078) | 0.086 ± 0.009 (0.079 to 0.096) | 0.0137 ± 0.0016 (0.0120 to 0.0152) | 0.0610 / 0.0327 | 0.333 ± 0.004 (0.328 to 0.336) |
| laya512_ce_idoft_xfb | 42, 43, 44 | 0.919 ± 0.018 (0.906 to 0.939) | +0.037 ± 0.018 (+0.024 to +0.058) (2/3 seeds above, interval excludes zero) | +0.046 ± 0.018 (+0.033 to +0.066) (2/3) | 0.026 ± 0.031 (-0.002 to 0.060) | 0.079 ± 0.030 (0.045 to 0.098) | 0.0121 ± 0.0033 (0.0083 to 0.0140) | 0.0788 / 0.0373 | 0.307 ± 0.021 (0.282 to 0.319) |

Baselines on the same tests: length-only AUPRC 0.881, length + surface features 0.873; non-flaky positive 0.168 and 0.169.

Per seed (raw AUPRC [95% CI]):

| Run | Seed | AUPRC [95% CI] | vs length-only | vs length + surface features | Best epoch, folds 1-4 |
|---|---|---|---|---|---|
| laya512_rlcd_advnone_idoft_xfb | 42 | 0.929 [0.881, 0.962] | +0.048 [+0.020, +0.075] | +0.056 [+0.023, +0.091] | 1 / 1 / 1 / 1 |
| laya512_rlcd_advnone_idoft_xfb | 43 | 0.943 [0.917, 0.963] | +0.062 [+0.033, +0.096] | +0.070 [+0.034, +0.108] | 1 / 1 / 1 / 2 |
| laya512_rlcd_advnone_idoft_xfb | 44 | 0.917 [0.878, 0.949] | +0.036 [+0.007, +0.063] | +0.045 [+0.011, +0.074] | 1 / 1 / 1 / 1 |
| laya512_ce_idoft_xfb | 42 | 0.906 [0.832, 0.963] | +0.024 [-0.020, +0.071] | +0.033 [-0.013, +0.085] | 1 / 1 / 1 / 2 |
| laya512_ce_idoft_xfb | 43 | 0.939 [0.902, 0.966] | +0.058 [+0.034, +0.081] | +0.066 [+0.035, +0.098] | 1 / 2 / 1 / 2 |
| laya512_ce_idoft_xfb | 44 | 0.911 [0.852, 0.960] | +0.030 [+0.005, +0.061] | +0.039 [+0.010, +0.073] | 1 / 1 / 1 / 3 |
| laya512_rlcd_advnone_idoft (reference) | 42 | 0.912 [0.841, 0.966] | +0.031 [-0.011, +0.073] | +0.039 [-0.002, +0.087] | 2 / 2 / 1 / 2 |
| laya512_ce_idoft (reference) | 42 | 0.897 [0.826, 0.952] | +0.016 [-0.026, +0.059] | +0.024 [-0.019, +0.070] | 1 / 1 / 1 / 2 |

RLCD minus CE-only, same seed and tests (reported only):

| Seed | Raw AUPRC | Brier skill Platt |
|---|---|---|
| 42 | +0.023 [-0.012, +0.063] | -0.011 [-0.046, +0.022] |
| 43 | +0.004 [-0.011, +0.023] | -0.002 [-0.050, +0.051] |
| 44 | +0.006 [-0.030, +0.040] | +0.034 [-0.029, +0.084] |

Rerun minus the original IDoFT run, same config and seed (run-to-run noise):

| Original run | Raw AUPRC | Brier skill Platt |
|---|---|---|
| laya512_rlcd_advnone_idoft seed 42 | +0.017 [-0.013, +0.049] | -0.029 [-0.079, +0.010] |
| laya512_ce_idoft seed 42 | +0.009 [-0.008, +0.031] | +0.045 [+0.003, +0.081] |
