# Kev-4B beside RLCD Laya-512

> **Superseded (2026-11-02).** Six-way rows use the default BCTS fit; pooled AUPRC. Use results/per_category/per_category.md; results/fold_detection/fold_detection.md instead.

Mean ± SD (min to max) over the scored seeds of 42, 43, 44; each seed pools folds 1-4. Calibration is refitted per fold on validation ids only. Differences: project-clustered paired bootstrap, 1,000 resamples, 95% intervals.

## FlakeBench, detection head (calibration: Platt)

| Model | Seeds | AUPRC | vs length-only | vs length + surface features | Brier skill raw | Brier skill Platt | Resolution Platt | ECE flaky-class raw / Platt |
|---|---|---|---|---|---|---|---|---|
| kev4b | 42, 43, 44 | 0.136 ± 0.006 (0.129 to 0.141) | +0.062 ± 0.006 (+0.054 to +0.067) (3/3 seeds above, interval excludes zero) | +0.003 ± 0.006 (-0.004 to +0.008) (0/3) | -0.132 ± 0.050 (-0.181 to -0.081) | 0.034 ± 0.012 (0.027 to 0.048) | 0.0017 ± 0.0003 (0.0014 to 0.0019) | 0.0335 / 0.0097 |
| laya512_rlcd_advnone | 42, 43, 44 | 0.081 ± 0.008 (0.074 to 0.090) | +0.006 ± 0.008 (-0.001 to +0.015) (0/3 seeds above, interval excludes zero) | -0.052 ± 0.008 (-0.059 to -0.043) (0/3) | -0.005 ± 0.018 (-0.026 to 0.007) | 0.007 ± 0.005 (0.001 to 0.011) | 0.0006 ± 0.0001 (0.0005 to 0.0007) | 0.0227 / 0.0086 |

Baselines on the same tests: length-only AUPRC 0.075, length + surface features 0.133.

Per seed (raw AUPRC [95% CI]):

| Run | Seed | AUPRC [95% CI] | vs length-only | vs length + surface features | Best epoch, folds 1-4 |
|---|---|---|---|---|---|
| kev4b | 42 | 0.141 [0.097, 0.209] | +0.067 [+0.028, +0.134] | +0.008 [-0.067, +0.077] | final / final / final / final |
| kev4b | 43 | 0.129 [0.086, 0.187] | +0.054 [+0.018, +0.112] | -0.004 [-0.075, +0.057] | final / final / final / final |
| kev4b | 44 | 0.138 [0.090, 0.206] | +0.064 [+0.023, +0.123] | +0.005 [-0.068, +0.071] | final / final / final / final |
| laya512_rlcd_advnone | 42 | 0.090 [0.060, 0.130] | +0.015 [-0.009, +0.043] | -0.043 [-0.104, +0.002] | 1 / 3 / 2 / 2 |
| laya512_rlcd_advnone | 43 | 0.079 [0.051, 0.135] | +0.004 [-0.020, +0.044] | -0.054 [-0.113, +0.003] | 2 / 2 / 2 / 2 |
| laya512_rlcd_advnone | 44 | 0.074 [0.056, 0.099] | -0.001 [-0.021, +0.020] | -0.059 [-0.109, -0.024] | 1 / 1 / 1 / 1 |

Kev-4B minus RLCD Laya-512, same seed and tests (reported only):

| Seed | Raw AUPRC | Brier skill Platt |
|---|---|---|
| 42 | +0.052 [+0.013, +0.112] | +0.037 [+0.002, +0.083] |
| 43 | +0.050 [+0.011, +0.099] | +0.019 [-0.010, +0.051] |
| 44 | +0.064 [+0.023, +0.121] | +0.026 [-0.011, +0.064] |

## FlakeBench, six-way head (calibration: BCTS)

| Model | Seeds | AUPRC | vs length-only | vs length + surface features | Brier skill raw | Brier skill BCTS | Resolution BCTS | ECE flaky-class raw / BCTS |
|---|---|---|---|---|---|---|---|---|
| kev4b_sixway | 42, 43, 44 | 0.152 ± 0.011 (0.141 to 0.163) | +0.077 ± 0.011 (+0.066 to +0.089) (3/3 seeds above, interval excludes zero) | +0.019 ± 0.011 (+0.008 to +0.030) (0/3) | -0.006 ± 0.016 (-0.023 to 0.008) | 0.039 ± 0.006 (0.034 to 0.045) | 0.0022 ± 0.0002 (0.0020 to 0.0024) | 0.0284 / 0.0113 |
| laya512_rlcd_advnone_sixway | 42, 43, 44 | 0.099 ± 0.003 (0.097 to 0.103) | +0.024 ± 0.003 (+0.022 to +0.028) (0/3 seeds above, interval excludes zero) | -0.034 ± 0.003 (-0.036 to -0.030) (0/3) | -0.015 ± 0.046 (-0.067 to 0.012) | 0.006 ± 0.008 (-0.002 to 0.015) | 0.0012 ± 0.0002 (0.0010 to 0.0014) | 0.0251 / 0.0127 |

Baselines on the same tests: length-only AUPRC 0.075, length + surface features 0.133.

Category metrics (per-category AUPRC: P(category), that category's flaky tests against all other tests; flaky-only macro-F1: argmax over the five flaky categories, flaky tests only):

| Model | Method | Macro-F1 pooled | Macro-F1 per-fold mean | Flaky-only macro-F1 | AUPRC async wait | AUPRC concurrency | AUPRC time | AUPRC unordered collections | AUPRC test order dependency | Mean category AUPRC |
|---|---|---|---|---|---|---|---|---|---|---|
| kev4b_sixway | raw | 0.210 ± 0.015 (0.196 to 0.225) | 0.212 ± 0.028 (0.191 to 0.243) | 0.640 ± 0.024 (0.616 to 0.663) | 0.135 ± 0.010 | 0.102 ± 0.045 | 0.147 ± 0.037 | 0.060 ± 0.007 | 0.025 ± 0.002 | 0.094 ± 0.019 (0.072 to 0.107) |
| kev4b_sixway | bcts | 0.180 ± 0.015 (0.171 to 0.198) | 0.186 ± 0.026 (0.170 to 0.216) | 0.500 ± 0.048 (0.461 to 0.553) | 0.130 ± 0.005 | 0.090 ± 0.037 | 0.076 ± 0.017 | 0.054 ± 0.003 | 0.017 ± 0.001 | 0.073 ± 0.010 (0.062 to 0.082) |
| laya512_rlcd_advnone_sixway | raw | 0.169 ± 0.005 (0.164 to 0.174) | 0.166 ± 0.002 (0.164 to 0.169) | 0.411 ± 0.099 (0.320 to 0.516) | 0.103 ± 0.010 | 0.047 ± 0.029 | 0.036 ± 0.019 | 0.015 ± 0.008 | 0.011 ± 0.001 | 0.042 ± 0.003 (0.038 to 0.044) |
| laya512_rlcd_advnone_sixway | bcts | 0.164 ± 0.000 (0.164 to 0.164) | 0.164 ± 0.000 (0.164 to 0.164) | 0.296 ± 0.062 (0.256 to 0.368) | 0.102 ± 0.005 | 0.028 ± 0.010 | 0.034 ± 0.011 | 0.017 ± 0.006 | 0.010 ± 0.000 | 0.038 ± 0.003 (0.035 to 0.042) |
| base rate | — | — | — | — | 0.0093 | 0.0045 | 0.0040 | 0.0049 | 0.0110 | 0.0067 |

Flaky-only macro-F1 floors (each test fold uses its own training set): most common training category 0.098; categories drawn at the training shares 0.181 ± 0.023.

Per seed (raw AUPRC [95% CI]):

| Run | Seed | AUPRC [95% CI] | vs length-only | vs length + surface features | Best epoch, folds 1-4 | Macro-F1 raw / BCTS | Flaky-only macro-F1 raw / BCTS |
|---|---|---|---|---|---|---|---|
| kev4b_sixway | 42 | 0.141 [0.099, 0.198] | +0.066 [+0.030, +0.114] | +0.008 [-0.059, +0.067] | final / final / final / final | 0.196 / 0.171 | 0.616 / 0.461 |
| kev4b_sixway | 43 | 0.151 [0.108, 0.215] | +0.077 [+0.038, +0.135] | +0.018 [-0.048, +0.080] | final / final / final / final | 0.225 / 0.198 | 0.641 / 0.553 |
| kev4b_sixway | 44 | 0.163 [0.113, 0.234] | +0.089 [+0.043, +0.156] | +0.030 [-0.040, +0.100] | final / final / final / final | 0.208 / 0.172 | 0.663 / 0.486 |
| laya512_rlcd_advnone_sixway | 42 | 0.097 [0.069, 0.138] | +0.022 [-0.003, +0.058] | -0.036 [-0.093, +0.009] | 2 / 3 / 2 / 3 | 0.174 / 0.164 | 0.516 / 0.368 |
| laya512_rlcd_advnone_sixway | 43 | 0.098 [0.069, 0.146] | +0.023 [-0.002, +0.061] | -0.035 [-0.090, +0.016] | 2 / 2 / 2 / 2 | 0.164 / 0.164 | 0.397 / 0.264 |
| laya512_rlcd_advnone_sixway | 44 | 0.103 [0.063, 0.167] | +0.028 [-0.007, +0.083] | -0.030 [-0.097, +0.036] | 1 / 2 / 1 / 2 | 0.168 / 0.164 | 0.320 / 0.256 |

Kev-4B minus RLCD Laya-512, same seed and tests (reported only):

| Seed | Raw AUPRC | Brier skill BCTS |
|---|---|---|
| 42 | +0.044 [+0.011, +0.082] | +0.038 [-0.011, +0.085] |
| 43 | +0.053 [+0.022, +0.091] | +0.028 [-0.009, +0.067] |
| 44 | +0.060 [+0.022, +0.102] | +0.031 [-0.007, +0.065] |

## IDoFT, detection head (calibration: Platt)

| Model | Seeds | AUPRC | vs length-only | vs length + surface features | Brier skill raw | Brier skill Platt | Resolution Platt | ECE flaky-class raw / Platt | AUPRC, non-flaky positive |
|---|---|---|---|---|---|---|---|---|---|
| kev4b_idoft_xfb | 42, 43, 44 | 0.957 ± 0.003 (0.954 to 0.961) | +0.076 ± 0.003 (+0.073 to +0.079) (3/3 seeds above, interval excludes zero) | +0.084 ± 0.003 (+0.081 to +0.088) (3/3) | 0.102 ± 0.015 (0.086 to 0.115) | 0.174 ± 0.020 (0.151 to 0.187) | 0.0255 ± 0.0023 (0.0229 to 0.0272) | 0.1021 / 0.0375 | 0.516 ± 0.015 (0.502 to 0.532) |
| laya512_rlcd_advnone_idoft_xfb | 42, 43, 44 | 0.930 ± 0.013 (0.917 to 0.943) | +0.049 ± 0.013 (+0.036 to +0.062) (3/3 seeds above, interval excludes zero) | +0.057 ± 0.013 (+0.045 to +0.070) (3/3) | 0.057 ± 0.018 (0.046 to 0.078) | 0.086 ± 0.009 (0.079 to 0.096) | 0.0137 ± 0.0016 (0.0120 to 0.0152) | 0.0610 / 0.0327 | 0.333 ± 0.004 (0.328 to 0.336) |

Baselines on the same tests: length-only AUPRC 0.881, length + surface features 0.873; non-flaky positive 0.168 and 0.169.

Per seed (raw AUPRC [95% CI]):

| Run | Seed | AUPRC [95% CI] | vs length-only | vs length + surface features | Best epoch, folds 1-4 |
|---|---|---|---|---|---|
| kev4b_idoft_xfb | 42 | 0.956 [0.931, 0.975] | +0.075 [+0.045, +0.107] | +0.084 [+0.046, +0.120] | final / final / final / final |
| kev4b_idoft_xfb | 43 | 0.954 [0.926, 0.974] | +0.073 [+0.043, +0.103] | +0.081 [+0.044, +0.117] | final / final / final / final |
| kev4b_idoft_xfb | 44 | 0.961 [0.942, 0.975] | +0.079 [+0.044, +0.120] | +0.088 [+0.047, +0.132] | final / final / final / final |
| laya512_rlcd_advnone_idoft_xfb | 42 | 0.929 [0.881, 0.962] | +0.048 [+0.020, +0.075] | +0.056 [+0.023, +0.091] | 1 / 1 / 1 / 1 |
| laya512_rlcd_advnone_idoft_xfb | 43 | 0.943 [0.917, 0.963] | +0.062 [+0.033, +0.096] | +0.070 [+0.034, +0.108] | 1 / 1 / 1 / 2 |
| laya512_rlcd_advnone_idoft_xfb | 44 | 0.917 [0.878, 0.949] | +0.036 [+0.007, +0.063] | +0.045 [+0.011, +0.074] | 1 / 1 / 1 / 1 |

Kev-4B minus RLCD Laya-512, same seed and tests (reported only):

| Seed | Raw AUPRC | Brier skill Platt |
|---|---|---|
| 42 | +0.027 [+0.004, +0.056] | +0.068 [+0.006, +0.153] |
| 43 | +0.011 [-0.002, +0.025] | +0.086 [-0.028, +0.223] |
| 44 | +0.043 [+0.023, +0.068] | +0.108 [+0.041, +0.179] |
