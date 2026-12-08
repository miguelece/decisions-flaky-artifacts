Mean ± SD (min to max) over seeds 42, 43, 44; each seed pools folds 1-4. Calibration is refitted per fold on validation ids only.

## Detection head (calibration: Platt)

| Model | AUPRC | vs length-only | vs length + surface features | Brier skill raw | Brier skill Platt | Resolution Platt | ECE flaky-class raw / Platt |
|---|---|---|---|---|---|---|---|
| codebert_ce | 0.113 ± 0.009 (0.106 to 0.123) | +0.038 ± 0.009 (+0.031 to +0.048) (2/3 seeds above, interval excludes zero) | -0.020 ± 0.009 (-0.027 to -0.010) (0/3) | -0.007 ± 0.002 (-0.009 to -0.006) | 0.004 ± 0.031 (-0.032 to 0.025) | 0.0010 ± 0.0003 (0.0008 to 0.0013) | 0.0277 / 0.0089 |
| codebert_ls | 0.085 ± 0.016 (0.074 to 0.104) | +0.011 ± 0.016 (-0.001 to +0.029) (1/3 seeds above, interval excludes zero) | -0.048 ± 0.016 (-0.059 to -0.029) (0/3) | -0.052 ± 0.047 (-0.098 to -0.005) | -0.040 ± 0.010 (-0.051 to -0.031) | 0.0008 ± 0.0003 (0.0007 to 0.0012) | 0.0251 / 0.0112 |

Baselines on the same tests: length-only AUPRC 0.075, length + surface features 0.133.

Per seed (raw AUPRC [95% CI]; differences by project-clustered paired bootstrap):

| Model | Seed | AUPRC [95% CI] | vs length-only | vs length + surface features | Best epoch, folds 1-4 |
|---|---|---|---|---|---|
| codebert_ce | 42 | 0.111 [0.070, 0.165] | +0.036 [+0.007, +0.075] | -0.022 [-0.086, +0.031] | 1 / 1 / 1 / 1 |
| codebert_ce | 43 | 0.106 [0.068, 0.172] | +0.031 [-0.003, +0.093] | -0.027 [-0.092, +0.041] | 2 / 2 / 2 / 3 |
| codebert_ce | 44 | 0.123 [0.078, 0.191] | +0.048 [+0.008, +0.107] | -0.010 [-0.076, +0.059] | 2 / 2 / 2 / 2 |
| codebert_ls | 42 | 0.074 [0.049, 0.132] | -0.001 [-0.029, +0.054] | -0.059 [-0.111, -0.001] | 2 / 5 / 1 / 2 |
| codebert_ls | 43 | 0.078 [0.058, 0.120] | +0.003 [-0.019, +0.045] | -0.055 [-0.106, -0.007] | 3 / 4 / 3 / 3 |
| codebert_ls | 44 | 0.104 [0.069, 0.160] | +0.029 [+0.001, +0.063] | -0.029 [-0.086, +0.021] | 3 / 2 / 2 / 2 |

Label smoothing minus CE, same seed and tests (reported only):

| Seed | Raw AUPRC | Brier skill Platt |
|---|---|---|
| 42 | -0.037 [-0.080, +0.011] | -0.056 [-0.161, +0.015] |
| 43 | -0.028 [-0.063, +0.002] | -0.070 [-0.147, -0.014] |
| 44 | -0.019 [-0.060, +0.011] | -0.005 [-0.075, +0.057] |

## Six-way head (calibration: BCTS)

| Model | AUPRC | vs length-only | vs length + surface features | Brier skill raw | Brier skill BCTS | Resolution BCTS | ECE flaky-class raw / BCTS | Macro-F1 raw | Macro-F1 BCTS |
|---|---|---|---|---|---|---|---|---|---|
| codebert_ce | 0.104 ± 0.018 (0.089 to 0.124) | +0.030 ± 0.018 (+0.014 to +0.049) (1/3 seeds above, interval excludes zero) | -0.028 ± 0.018 (-0.044 to -0.009) (0/3) | -0.044 ± 0.024 (-0.065 to -0.018) | -0.007 ± 0.021 (-0.024 to 0.016) | 0.0014 ± 0.0003 (0.0010 to 0.0016) | 0.0300 / 0.0109 | 0.164 ± 0.000 (0.164 to 0.164) | 0.173 ± 0.006 (0.167 to 0.178) |
| codebert_ls | 0.073 ± 0.006 (0.069 to 0.080) | -0.002 ± 0.006 (-0.006 to +0.005) (0/3 seeds above, interval excludes zero) | -0.060 ± 0.006 (-0.064 to -0.053) (0/3) | -0.137 ± 0.072 (-0.220 to -0.085) | -0.096 ± 0.026 (-0.118 to -0.067) | 0.0010 ± 0.0004 (0.0006 to 0.0013) | 0.0436 / 0.0134 | 0.173 ± 0.002 (0.170 to 0.175) | 0.176 ± 0.007 (0.170 to 0.184) |

Baselines on the same tests: length-only AUPRC 0.075, length + surface features 0.133.

Per seed (raw AUPRC [95% CI]; differences by project-clustered paired bootstrap):

| Model | Seed | AUPRC [95% CI] | vs length-only | vs length + surface features | Best epoch, folds 1-4 | Macro-F1 raw / BCTS (pooled; per-fold mean) |
|---|---|---|---|---|---|---|
| codebert_ce | 42 | 0.089 [0.062, 0.139] | +0.014 [-0.011, +0.056] | -0.044 [-0.089, +0.007] | 2 / 3 / 1 / 1 | 0.164 / 0.167; 0.164 / 0.166 |
| codebert_ce | 43 | 0.124 [0.079, 0.199] | +0.049 [+0.011, +0.110] | -0.009 [-0.073, +0.058] | 3 / 2 / 2 / 2 | 0.164 / 0.178; 0.164 / 0.175 |
| codebert_ce | 44 | 0.101 [0.068, 0.174] | +0.026 [-0.005, +0.093] | -0.032 [-0.093, +0.039] | 2 / 3 / 2 / 3 | 0.164 / 0.174; 0.164 / 0.178 |
| codebert_ls | 42 | 0.071 [0.048, 0.108] | -0.004 [-0.028, +0.024] | -0.062 [-0.113, -0.023] | 2 / 5 / 1 / 2 | 0.170 / 0.170; 0.168 / 0.168 |
| codebert_ls | 43 | 0.080 [0.054, 0.133] | +0.005 [-0.017, +0.043] | -0.053 [-0.105, -0.003] | 3 / 5 / 3 / 2 | 0.174 / 0.184; 0.171 / 0.182 |
| codebert_ls | 44 | 0.069 [0.050, 0.110] | -0.006 [-0.021, +0.020] | -0.064 [-0.110, -0.023] | 4 / 6 / 2 / 1 | 0.175 / 0.175; 0.173 / 0.175 |

Label smoothing minus CE, same seed and tests (reported only):

| Seed | Raw AUPRC | Brier skill BCTS |
|---|---|---|
| 42 | -0.018 [-0.052, +0.002] | -0.055 [-0.119, -0.020] |
| 43 | -0.044 [-0.083, -0.008] | -0.120 [-0.284, -0.020] |
| 44 | -0.032 [-0.085, -0.006] | -0.094 [-0.225, -0.013] |
