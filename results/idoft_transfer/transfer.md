# Cross-dataset transfer, IDoFT → FlakeBench

IDoFT-trained fold models scored on FlakeBench, binary. Calibration fitted on each fold's IDoFT validation ids only. Metrics per fold model, averaged over its four folds; mean ± SD over seeds. IDoFT is about 85% flaky and FlakeBench about 3%: class mix and projects change together.

## Primary: repositories IDoFT does not have, identical-input tests removed

3926 tests, 105 flaky (2.67%).

| Model | Seeds | Raw AUPRC | Brier skill: raw / TS / Platt / known prior / Platt + EM | Mean P(flaky) − share: raw / known prior / Platt + EM | EM prior (Platt prior) |
|---|---|---|---|---|---|
| CodeBERT CE | 1 | 0.021 [0.014, 0.029] | -34.135 / -29.967 / -30.535 / -4.849 / -36.390 (CI > 0: 0/0/0/0/0 of 1) | 0.939 / 0.276 / 0.973 | 1.0000 (0.859) |
| FlakyLens (CodeBERT, focal) | 3 | 0.022 ± 0.001 | -13.809 ± 3.362 / -14.683 ± 4.600 / -30.749 ± 0.485 / -0.147 ± 0.181 / -36.390 ± 0.000 (CI > 0: 0/0/0/0/0 of 3) | 0.575 ± 0.074 / 0.029 ± 0.024 / 0.973 ± 0.000 | 1.0000 ± 0.0000 (0.859 ± 0.000) |
| Laya-512 RLCD | 3 | 0.023 ± 0.002 | -32.067 ± 1.170 / -29.797 ± 0.516 / -29.985 ± 0.466 / -2.866 ± 1.496 / -36.343 ± 0.043 (CI > 0: 0/0/0/0/0 of 3) | 0.911 ± 0.016 / 0.182 ± 0.078 / 0.973 ± 0.001 | 0.9993 ± 0.0006 (0.859 ± 0.000) |
| Laya-512 CE-only | 3 | 0.023 ± 0.001 | -33.068 ± 0.489 / -30.187 ± 0.131 / -30.368 ± 0.026 / -6.738 ± 1.365 / -36.372 ± 0.032 (CI > 0: 0/0/0/0/0 of 3) | 0.925 ± 0.008 / 0.303 ± 0.041 / 0.973 ± 0.000 | 0.9997 ± 0.0005 (0.859 ± 0.000) |
| Kev-4B | 3 | 0.023 ± 0.002 | -35.128 ± 0.285 / -31.220 ± 0.396 / -31.292 ± 0.441 / -9.955 ± 2.359 / -35.790 ± 0.179 (CI > 0: 0/0/0/0/0 of 3) | 0.953 ± 0.005 / 0.447 ± 0.061 / 0.964 ± 0.003 | 0.9906 ± 0.0026 (0.859 ± 0.000) |

Reference (reported only, no tests): in-domain FlakeBench runs, out-of-fold, on the same tests; length baselines.

| Reference | Seeds | Raw AUPRC | Brier skill (Platt) |
|---|---|---|---|
| codebert_ce (in-domain) | 3 | 0.144 ± 0.022 | -0.012 ± 0.066 |
| laya512_rlcd_advnone (in-domain) | 3 | 0.085 ± 0.007 | 0.011 ± 0.014 |
| laya512_ce (in-domain) | 3 | 0.094 ± 0.019 | 0.001 ± 0.031 |
| kev4b (in-domain) | 3 | 0.180 ± 0.007 | 0.055 ± 0.024 |
| length | — | 0.074 | 0.016 |
| length+boundary | — | 0.189 | 0.097 |

## Sensitivity: all FlakeBench tests

8210 tests, 276 flaky (3.36%).

| Model | Seeds | Raw AUPRC | Brier skill: raw / TS / Platt / known prior / Platt + EM | Mean P(flaky) − share: raw / known prior / Platt + EM | EM prior (Platt prior) |
|---|---|---|---|---|---|
| CodeBERT CE | 1 | 0.029 | -26.816 / -23.493 / -23.928 / -4.613 / -28.746 | 0.929 / 0.305 / 0.966 | 1.0000 (0.859) |
| FlakyLens (CodeBERT, focal) | 3 | 0.030 ± 0.002 | -10.733 ± 2.703 / -11.438 ± 3.632 / -24.099 ± 0.307 / -0.168 ± 0.207 / -28.746 ± 0.000 | 0.563 ± 0.075 / 0.035 ± 0.030 / 0.966 ± 0.000 | 1.0000 ± 0.0000 (0.859 ± 0.000) |
| Laya-512 RLCD | 3 | 0.030 ± 0.002 | -25.054 ± 0.944 / -23.213 ± 0.248 / -23.334 ± 0.215 / -2.730 ± 1.377 / -28.730 ± 0.028 | 0.899 ± 0.017 / 0.198 ± 0.082 / 0.966 ± 0.001 | 0.9997 ± 0.0005 (0.859 ± 0.000) |
| Laya-512 CE-only | 3 | 0.030 ± 0.001 | -25.828 ± 0.484 / -23.480 ± 0.099 / -23.612 ± 0.070 / -5.897 ± 1.121 / -28.497 ± 0.433 | 0.912 ± 0.010 / 0.318 ± 0.038 / 0.962 ± 0.008 | 0.9956 ± 0.0076 (0.859 ± 0.000) |
| Kev-4B | 3 | 0.031 ± 0.002 | -27.656 ± 0.236 / -24.452 ± 0.293 / -24.421 ± 0.308 / -8.832 ± 1.871 / -28.270 ± 0.018 | 0.945 ± 0.005 / 0.472 ± 0.059 / 0.957 ± 0.000 | 0.9906 ± 0.0002 (0.859 ± 0.000) |

Reference (reported only, no tests): in-domain FlakeBench runs, out-of-fold, on the same tests; length baselines.

| Reference | Seeds | Raw AUPRC | Brier skill (Platt) |
|---|---|---|---|
| codebert_ce (in-domain) | 3 | 0.113 ± 0.009 | 0.004 ± 0.031 |
| laya512_rlcd_advnone (in-domain) | 3 | 0.081 ± 0.008 | 0.007 ± 0.005 |
| laya512_ce (in-domain) | 3 | 0.086 ± 0.014 | 0.008 ± 0.016 |
| kev4b (in-domain) | 3 | 0.136 ± 0.006 | 0.034 ± 0.012 |
| length | — | 0.075 | 0.016 |
| length+boundary | — | 0.133 | 0.043 |

## Sensitivity: identical-input tests removed

8018 tests, 210 flaky (2.62%).

| Model | Seeds | Raw AUPRC | Brier skill: raw / TS / Platt / known prior / Platt + EM | Mean P(flaky) − share: raw / known prior / Platt + EM | EM prior (Platt prior) |
|---|---|---|---|---|---|
| CodeBERT CE | 1 | 0.021 | -34.702 / -30.431 / -30.990 / -4.879 / -37.181 | 0.937 / 0.270 / 0.974 | 1.0000 (0.859) |
| FlakyLens (CodeBERT, focal) | 3 | 0.022 ± 0.001 | -13.995 ± 3.491 / -14.907 ± 4.679 / -31.208 ± 0.392 / -0.150 ± 0.187 / -37.181 ± 0.000 | 0.570 ± 0.075 / 0.029 ± 0.025 / 0.974 ± 0.000 | 1.0000 ± 0.0000 (0.859 ± 0.000) |
| Laya-512 RLCD | 3 | 0.022 ± 0.002 | -32.432 ± 1.207 / -30.067 ± 0.311 / -30.221 ± 0.271 / -2.812 ± 1.443 / -37.162 ± 0.032 | 0.906 ± 0.017 / 0.173 ± 0.073 / 0.974 ± 0.000 | 0.9997 ± 0.0005 (0.859 ± 0.000) |
| Laya-512 CE-only | 3 | 0.023 ± 0.001 | -33.425 ± 0.628 / -30.402 ± 0.134 / -30.571 ± 0.095 / -6.656 ± 1.262 / -36.833 ± 0.602 | 0.919 ± 0.010 / 0.290 ± 0.037 / 0.969 ± 0.008 | 0.9952 ± 0.0083 (0.859 ± 0.000) |
| Kev-4B | 3 | 0.023 ± 0.002 | -35.776 ± 0.305 / -31.655 ± 0.374 / -31.611 ± 0.392 / -9.739 ± 2.301 / -36.550 ± 0.024 | 0.952 ± 0.005 / 0.430 ± 0.059 / 0.964 ± 0.000 | 0.9903 ± 0.0002 (0.859 ± 0.000) |

Reference (reported only, no tests): in-domain FlakeBench runs, out-of-fold, on the same tests; length baselines.

| Reference | Seeds | Raw AUPRC | Brier skill (Platt) |
|---|---|---|---|
| codebert_ce (in-domain) | 3 | 0.124 ± 0.017 | 0.009 ± 0.037 |
| laya512_rlcd_advnone (in-domain) | 3 | 0.079 ± 0.006 | 0.005 ± 0.005 |
| laya512_ce (in-domain) | 3 | 0.085 ± 0.012 | 0.008 ± 0.021 |
| kev4b (in-domain) | 3 | 0.149 ± 0.009 | 0.045 ± 0.014 |
| length | — | 0.075 | 0.020 |
| length+boundary | — | 0.150 | 0.056 |

