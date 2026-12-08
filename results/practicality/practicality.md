# PR: would a developer use this?

`python scripts/practicality.py`. Saved predictions only. Intervals: 95% project-clustered bootstrap of the seed mean (1,000 project resamples, seed 20261013, F6's), seed SD in brackets after it for fine-tuned models. Checks passed: raw FlakeBench budgets reproduce F6 (point, SD, interval) and the relabelled ones A25; IDoFT's raw bottom 1/5/10% reproduce F6; coverage points and SDs reproduce A18; the category hints match F6; Kev-4B's top 5% gives 4.15 false alarms per flaky test found at recall 0.289.

## Cost per model (A24)

Training GPU-hours per run (one fold, one seed). Scoring: Kev-4B's GPU-seconds per 1,000 tests; CodeBERT and Laya score inside their training run (included in its hours). Hosted: dollars per 1,000 tests from the request logs; no training.

| Model | Dataset | Task | Arm | Training GPU-h per run | Scoring per 1,000 tests | Hosted $ per 1,000 tests |
|---|---|---|---|---|---|---|
| CodeBERT CE | FlakeBench | detection | test only | 0.20 | in training run | — |
| RLCD Laya-512 | FlakeBench | detection | test only | 0.63 | in training run | — |
| CE-only Laya-512 | FlakeBench | detection | test only | 0.22 | in training run | — |
| Kev-4B | FlakeBench | detection | test only | 0.66 | 92 GPU-s | — |
| CodeBERT CE | FlakeBench | six-way | test only | 0.14 | in training run | — |
| RLCD Laya-512 | FlakeBench | six-way | test only | 0.25 | in training run | — |
| CE-only Laya-512 | FlakeBench | six-way | test only | 0.25 | in training run | — |
| Kev-4B | FlakeBench | six-way | test only | 0.84 | 106 GPU-s | — |
| CodeBERT CE | IDoFT | detection | test only | 0.07 | in training run | — |
| FlakyLens focal | IDoFT | detection | test only | 0.07 | in training run | — |
| RLCD Laya-512 | IDoFT | detection | test only | 0.14 | in training run | — |
| CE-only Laya-512 | IDoFT | detection | test only | 0.15 | in training run | — |
| Kev-4B | IDoFT | detection | test only | 0.39 | 344 GPU-s | — |
| Kev-4B | IDoFT | detection | context | 1.26 | 243 GPU-s | — |
| CodeBERT CE | ReproFlake | four-way | test only | 0.01 | in training run | — |
| FlakyLens focal | ReproFlake | four-way | test only | 0.02 | in training run | — |
| RLCD Laya-512 | ReproFlake | four-way | test only | 0.03 | in training run | — |
| CE-only Laya-512 | ReproFlake | four-way | test only | 0.03 | in training run | — |
| Kev-4B | ReproFlake | four-way | test only | 0.12 | 193 GPU-s | — |
| Kev-4B | ReproFlake | four-way | context | 0.30 | 249 GPU-s | — |
| FlakyLens focal | FlakeBench | detection | test only | 0.13 | in training run | — |
| FlakyLens focal | FlakeBench | six-way | test only | 0.14 | in training run | — |
| Clef | FlakeBench | detection (six-way answer) | test only | 0 | — | $0.099 |
| Clef | FlakeBench | six-way | test only | 0 | — | $0.099 |
| Clef | IDoFT | detection | test only | 0 | — | $0.092 |
| Clef | ReproFlake | four-way | test only | 0 | — | $0.106 |
| Clef-flash | FlakeBench | detection (six-way answer) | test only | 0 | — | $0.037 |
| Clef-flash | FlakeBench | six-way | test only | 0 | — | $0.037 |
| Clef-flash | IDoFT | detection | test only | 0 | — | $0.034 |
| Clef-flash | ReproFlake | four-way | test only | 0 | — | $0.040 |
| Jev | FlakeBench | detection (six-way answer) | test only | 0 | — | $0.026 |
| Jev | FlakeBench | six-way | test only | 0 | — | $0.026 |
| Jev | IDoFT | detection | test only | 0 | — | $0.025 |
| Jev | ReproFlake | four-way | test only | 0 | — | $0.028 |
| Jev | IDoFT | detection | context | 0 | — | $0.051 |
| Jev | IDoFT | detection | context + sentence | 0 | — | $0.053 |
| Jev | ReproFlake | four-way | context | 0 | — | $0.050 |
| Jev | ReproFlake | four-way | context + sentence | 0 | — | $0.051 |

## False alarms on FlakeBench (8,210 tests, 276 flaky)

Each model ranks the four test folds' tests together (F6's ranking); the top share is reviewed. Fine-tuned models and baselines: raw scores. Hosted models: Platt, refitted per fold on validation tests (their raw rows, as in F6, are in the JSON). False alarms per flaky test found = (100 − flaky per 100) / flaky per 100 of the seed mean; its interval is that of the per-100 figure, transformed. *Relabelled*: the 126 tests labelled non-flaky in FlakeBench and flaky in IDoFT counted as flaky (A25).

### Top 1% (82 tests reviewed)

| Model | Score | Flaky per 100 reviewed | Recall | False alarms per flaky found | Relabelled: per 100 | Relabelled: recall | Relabelled: false alarms per found |
|---|---|---|---|---|---|---|---|
| CodeBERT CE | Raw | 23.0 [13.7, 33.4] (SD 7.6) | 0.068 [0.042, 0.104] (SD 0.022) | 3.3 [2.0, 6.3] | 23.0 [13.8, 33.4] (SD 7.6) | 0.047 [0.027, 0.080] (SD 0.015) | 3.3 [2.0, 6.2] |
| FlakyLens focal | Raw | 13.4 [6.4, 26.6] (SD 3.2) | 0.040 [0.020, 0.084] (SD 0.010) | 6.5 [2.8, 14.5] | 13.8 [7.1, 27.3] (SD 4.0) | 0.028 [0.014, 0.063] (SD 0.008) | 6.2 [2.7, 13.1] |
| RLCD Laya-512 | Raw | 15.0 [7.9, 22.5] (SD 5.5) | 0.045 [0.024, 0.068] (SD 0.016) | 5.7 [3.5, 11.7] | 15.4 [8.2, 23.4] (SD 6.1) | 0.032 [0.017, 0.052] (SD 0.013) | 5.5 [3.3, 11.2] |
| CE-only Laya-512 | Raw | 16.2 [10.6, 22.4] (SD 7.0) | 0.048 [0.031, 0.074] (SD 0.021) | 5.2 [3.5, 8.4] | 17.5 [11.9, 25.2] (SD 8.1) | 0.036 [0.024, 0.059] (SD 0.017) | 4.7 [3.0, 7.4] |
| Kev-4B (binary head) | Raw | 22.8 [12.3, 36.2] (SD 2.5) | 0.068 [0.036, 0.120] (SD 0.007) | 3.4 [1.8, 7.2] | 23.2 [12.6, 36.7] (SD 2.4) | 0.047 [0.024, 0.093] (SD 0.005) | 3.3 [1.7, 6.9] |
| Kev-4B (six-way head) | Raw | 24.4 [15.0, 35.6] (SD 4.4) | 0.072 [0.045, 0.117] (SD 0.013) | 3.1 [1.8, 5.7] | 26.8 [16.1, 39.2] (SD 5.3) | 0.055 [0.033, 0.094] (SD 0.011) | 2.7 [1.5, 5.2] |
| Clef (six-way P(flaky)) | Platt | 26.9 [14.1, 38.3] | 0.080 [0.048, 0.109] | 2.7 [1.6, 6.1] | 31.8 [14.7, 50.1] | 0.065 [0.039, 0.085] | 2.1 [1.0, 5.8] |
| Clef-flash (six-way P(flaky)) | Platt | 15.8 [9.2, 23.9] | 0.047 [0.026, 0.083] | 5.3 [3.2, 9.9] | 15.8 [9.2, 24.4] | 0.032 [0.017, 0.060] | 5.3 [3.1, 9.9] |
| Jev (six-way P(flaky)) | Platt | 14.6 [7.1, 28.4] | 0.044 [0.022, 0.089] | 5.8 [2.5, 13.1] | 18.3 [7.2, 36.6] | 0.037 [0.016, 0.071] | 4.5 [1.7, 12.9] |
| Length-only | Raw | 9.7 [2.4, 18.8] | 0.029 [0.009, 0.049] | 9.3 [4.3, 40.4] | 19.5 [5.0, 35.2] | 0.040 [0.013, 0.062] | 4.1 [1.8, 19.0] |
| Length + surface features | Raw | 25.6 [15.3, 36.6] | 0.076 [0.046, 0.121] | 2.9 [1.7, 5.6] | 32.9 [18.4, 49.1] | 0.067 [0.041, 0.106] | 2.0 [1.0, 4.4] |
| *random review* | — | 3.4 | 0.010 | 28.7 | — | — | — |

### Top 5% (410 tests reviewed)

| Model | Score | Flaky per 100 reviewed | Recall | False alarms per flaky found | Relabelled: per 100 | Relabelled: recall | Relabelled: false alarms per found |
|---|---|---|---|---|---|---|---|
| CodeBERT CE | Raw | 15.3 [9.7, 21.6] (SD 0.6) | 0.228 [0.153, 0.303] (SD 0.010) | 5.5 [3.6, 9.3] | 16.2 [10.5, 22.5] (SD 1.0) | 0.166 [0.103, 0.248] (SD 0.010) | 5.2 [3.5, 8.5] |
| FlakyLens focal | Raw | 14.4 [9.1, 20.0] (SD 2.6) | 0.214 [0.145, 0.292] (SD 0.038) | 6.0 [4.0, 9.9] | 17.1 [10.1, 24.2] (SD 4.3) | 0.174 [0.110, 0.246] (SD 0.044) | 4.9 [3.1, 8.9] |
| RLCD Laya-512 | Raw | 11.8 [7.8, 16.1] (SD 2.1) | 0.175 [0.127, 0.235] (SD 0.031) | 7.5 [5.2, 11.8] | 12.7 [8.9, 17.2] (SD 1.2) | 0.130 [0.093, 0.197] (SD 0.012) | 6.8 [4.8, 10.3] |
| CE-only Laya-512 | Raw | 12.9 [8.4, 18.0] (SD 0.8) | 0.192 [0.130, 0.262] (SD 0.011) | 6.8 [4.6, 11.0] | 14.7 [9.5, 20.0] (SD 1.6) | 0.150 [0.104, 0.222] (SD 0.017) | 5.8 [4.0, 9.5] |
| Kev-4B (binary head) | Raw | 19.4 [12.3, 26.9] (SD 1.3) | 0.289 [0.194, 0.400] (SD 0.020) | 4.2 [2.7, 7.1] | 21.0 [13.3, 29.2] (SD 1.2) | 0.215 [0.137, 0.331] (SD 0.012) | 3.8 [2.4, 6.5] |
| Kev-4B (six-way head) | Raw | 19.1 [13.0, 25.9] (SD 1.1) | 0.284 [0.205, 0.393] (SD 0.016) | 4.2 [2.9, 6.7] | 21.8 [14.8, 29.6] (SD 2.7) | 0.223 [0.155, 0.329] (SD 0.027) | 3.6 [2.4, 5.8] |
| Clef (six-way P(flaky)) | Platt | 17.4 [10.5, 24.1] | 0.259 [0.165, 0.355] | 4.7 [3.2, 8.6] | 19.9 [11.5, 27.7] | 0.203 [0.139, 0.288] | 4.0 [2.6, 7.7] |
| Clef-flash (six-way P(flaky)) | Platt | 13.3 [7.9, 18.4] | 0.197 [0.132, 0.269] | 6.5 [4.4, 11.6] | 16.2 [8.7, 23.7] | 0.165 [0.115, 0.220] | 5.2 [3.2, 10.5] |
| Jev (six-way P(flaky)) | Platt | 18.7 [11.6, 25.4] | 0.278 [0.186, 0.376] | 4.3 [2.9, 7.6] | 20.9 [12.5, 28.4] | 0.213 [0.146, 0.298] | 3.8 [2.5, 7.0] |
| Length-only | Raw | 8.8 [4.8, 13.4] | 0.130 [0.078, 0.198] | 10.4 [6.4, 19.6] | 11.4 [6.3, 17.7] | 0.117 [0.072, 0.181] | 7.7 [4.6, 14.8] |
| Length + surface features | Raw | 12.2 [8.0, 16.3] | 0.181 [0.119, 0.270] | 7.2 [5.1, 11.6] | 14.6 [9.6, 20.0] | 0.149 [0.100, 0.232] | 5.8 [4.0, 9.5] |
| *random review* | — | 3.4 | 0.050 | 28.7 | — | — | — |

### Top 10% (821 tests reviewed)

| Model | Score | Flaky per 100 reviewed | Recall | False alarms per flaky found | Relabelled: per 100 | Relabelled: recall | Relabelled: false alarms per found |
|---|---|---|---|---|---|---|---|
| CodeBERT CE | Raw | 11.1 [7.4, 15.6] (SD 0.3) | 0.332 [0.234, 0.437] (SD 0.009) | 8.0 [5.4, 12.5] | 12.8 [8.6, 18.3] (SD 0.9) | 0.262 [0.181, 0.377] (SD 0.019) | 6.8 [4.5, 10.7] |
| FlakyLens focal | Raw | 11.4 [7.6, 15.8] (SD 0.9) | 0.339 [0.243, 0.445] (SD 0.025) | 7.8 [5.3, 12.2] | 13.5 [8.5, 19.6] (SD 2.2) | 0.276 [0.184, 0.387] (SD 0.045) | 6.4 [4.1, 10.8] |
| RLCD Laya-512 | Raw | 9.6 [6.4, 12.9] (SD 1.1) | 0.284 [0.216, 0.361] (SD 0.032) | 9.5 [6.8, 14.6] | 10.9 [7.1, 15.1] (SD 0.9) | 0.222 [0.170, 0.305] (SD 0.019) | 8.2 [5.6, 13.0] |
| CE-only Laya-512 | Raw | 9.9 [6.8, 13.7] (SD 0.4) | 0.293 [0.211, 0.394] (SD 0.011) | 9.1 [6.3, 13.8] | 12.1 [8.2, 16.2] (SD 0.9) | 0.247 [0.180, 0.345] (SD 0.018) | 7.3 [5.2, 11.3] |
| Kev-4B (binary head) | Raw | 14.3 [9.4, 19.5] (SD 0.8) | 0.426 [0.317, 0.550] (SD 0.024) | 6.0 [4.1, 9.6] | 16.1 [11.0, 21.8] (SD 1.2) | 0.329 [0.238, 0.472] (SD 0.024) | 5.2 [3.6, 8.1] |
| Kev-4B (six-way head) | Raw | 14.7 [10.1, 19.6] (SD 0.9) | 0.438 [0.336, 0.551] (SD 0.025) | 5.8 [4.1, 8.9] | 18.5 [11.8, 25.8] (SD 1.1) | 0.378 [0.283, 0.494] (SD 0.022) | 4.4 [2.9, 7.5] |
| Clef (six-way P(flaky)) | Platt | 14.1 [9.4, 18.8] | 0.420 [0.317, 0.534] | 6.1 [4.3, 9.6] | 15.8 [10.3, 21.3] | 0.323 [0.245, 0.444] | 5.3 [3.7, 8.7] |
| Clef-flash (six-way P(flaky)) | Platt | 12.9 [8.9, 16.9] | 0.384 [0.290, 0.489] | 6.7 [4.9, 10.3] | 14.6 [9.7, 19.6] | 0.299 [0.227, 0.406] | 5.8 [4.1, 9.3] |
| Jev (six-way P(flaky)) | Platt | 14.5 [9.9, 19.3] | 0.431 [0.329, 0.558] | 5.9 [4.2, 9.1] | 15.8 [10.5, 21.3] | 0.323 [0.247, 0.457] | 5.3 [3.7, 8.6] |
| Length-only | Raw | 9.7 [6.0, 13.4] | 0.290 [0.194, 0.388] | 9.3 [6.4, 15.5] | 11.7 [7.1, 16.3] | 0.239 [0.165, 0.336] | 7.6 [5.1, 13.1] |
| Length + surface features | Raw | 10.8 [7.3, 14.7] | 0.322 [0.224, 0.437] | 8.2 [5.8, 12.8] | 12.9 [8.7, 17.4] | 0.264 [0.184, 0.383] | 6.7 [4.8, 10.5] |
| *random review* | — | 3.4 | 0.100 | 28.7 | — | — | — |

## IDoFT at its non-flaky share (565 of 3,693 tests, 15.3%)

IDoFT is 85% flaky, so the useful search is for its non-flaky tests: each model's lowest P(flaky) are flagged non-flaky, as many as IDoFT has non-flaky tests (F5's budget). Wrong flags per non-flaky test found = flaky tests flagged per non-flaky test found. Fine-tuned models raw; hosted models Platt.

| Model | Score | Non-flaky per 100 flagged | Recall of non-flaky tests | Flaky tests flagged per non-flaky found |
|---|---|---|---|---|
| CodeBERT CE (seed 42) | Raw | 36.6 [25.4, 44.3] | 0.366 [0.288, 0.444] | 1.73 [1.26, 2.93] |
| FlakyLens focal | Raw | 36.5 [27.2, 44.4] (SD 2.0) | 0.365 [0.273, 0.478] (SD 0.020) | 1.74 [1.25, 2.67] |
| RLCD Laya-512 | Raw | 33.5 [25.3, 40.3] (SD 0.1) | 0.335 [0.273, 0.422] (SD 0.001) | 1.98 [1.48, 2.96] |
| CE-only Laya-512 | Raw | 32.2 [24.1, 38.9] (SD 2.1) | 0.322 [0.242, 0.423] (SD 0.021) | 2.11 [1.57, 3.15] |
| Kev-4B | Raw | 48.7 [37.4, 56.7] (SD 5.5) | 0.487 [0.395, 0.597] (SD 0.055) | 1.05 [0.76, 1.67] |
| Clef | Platt | 18.1 [7.7, 30.5] | 0.181 [0.083, 0.296] | 4.54 [2.28, 11.99] |
| Clef-flash | Platt | 17.1 [10.9, 24.6] | 0.171 [0.114, 0.253] | 4.85 [3.07, 8.18] |
| Jev | Platt | 14.5 [7.4, 21.7] | 0.145 [0.081, 0.227] | 5.90 [3.60, 12.46] |
| Length-only | Raw | 15.2 [10.3, 21.3] | 0.152 [0.106, 0.224] | 5.57 [3.69, 8.73] |
| Length + surface features | Raw | 19.3 [12.1, 25.2] | 0.193 [0.122, 0.267] | 4.18 [2.97, 7.28] |
| *random flagging* | — | 15.3 | 0.153 | 5.54 |

The budget equals the number of non-flaky tests, so per 100 flagged and recall are the same share.
Platt reverses the raw order (a negative slope fitted on the validation tests) for Clef on IDoFT, fold 2. In the pooled Platt ranking, the tests of such a fold rank in reverse; the raw rows are in the JSON.

## Coverage at fixed error (A18, with project intervals)

A18's rule: label flaky when P(flaky) ≥ 0.5, most confident first; coverage at error e = the largest share labelled automatically with at most e of those labels wrong. Seed mean [95% project interval] (SD).

### FlakeBench

| Model | Score | At 0.5% error | At 1% error | At 2% error |
|---|---|---|---|---|
| CodeBERT CE | Raw | 0.138 [0.043, 0.305] (SD 0.121) | 0.344 [0.175, 0.638] (SD 0.193) | 0.795 [0.527, 0.986] (SD 0.008) |
| CodeBERT CE | Platt | 0.058 [0.016, 0.240] (SD 0.072) | 0.261 [0.058, 0.665] (SD 0.227) | 0.749 [0.415, 0.972] (SD 0.099) |
| RLCD Laya-512 | Raw | 0.040 [0.028, 0.262] (SD 0.038) | 0.163 [0.040, 0.604] (SD 0.199) | 0.677 [0.183, 0.978] (SD 0.076) |
| RLCD Laya-512 | Platt | 0.081 [0.051, 0.309] (SD 0.046) | 0.273 [0.078, 0.676] (SD 0.091) | 0.723 [0.327, 0.976] (SD 0.004) |
| CE-only Laya-512 | Raw | 0.073 [0.060, 0.299] (SD 0.051) | 0.243 [0.073, 0.626] (SD 0.177) | 0.714 [0.274, 0.984] (SD 0.006) |
| CE-only Laya-512 | Platt | 0.181 [0.091, 0.395] (SD 0.102) | 0.315 [0.186, 0.697] (SD 0.087) | 0.722 [0.395, 0.981] (SD 0.040) |
| Kev-4B | Raw | 0.307 [0.165, 0.463] (SD 0.014) | 0.514 [0.352, 0.784] (SD 0.046) | 0.843 [0.577, 0.972] (SD 0.041) |
| Kev-4B | Platt | 0.208 [0.064, 0.377] (SD 0.096) | 0.373 [0.233, 0.814] (SD 0.124) | 0.862 [0.555, 0.986] (SD 0.025) |
| Clef | Raw | 0.001 [0.000, 0.095] | 0.001 [0.000, 0.142] | 0.091 [0.000, 0.277] |
| Clef | Platt | 0.251 [0.178, 0.570] | 0.404 [0.248, 0.845] | 0.860 [0.434, 0.983] |
| Clef-flash | Raw | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| Clef-flash | Platt | 0.206 [0.085, 0.469] | 0.418 [0.216, 0.796] | 0.813 [0.503, 0.979] |
| Jev | Raw | 0.003 [0.000, 0.036] | 0.003 [0.000, 0.054] | 0.003 [0.000, 0.119] |
| Jev | Platt | 0.347 [0.054, 0.645] | 0.628 [0.362, 0.873] | 0.881 [0.644, 0.985] |
| Length-only | Raw | 0.152 [0.088, 0.397] | 0.356 [0.147, 0.720] | 0.725 [0.365, 0.964] |

### IDoFT (binary subset)

| Model | Score | At 5% error | At 10% error |
|---|---|---|---|
| CodeBERT CE | Raw | 0.061 [0.038, 0.693] | 0.750 [0.065, 0.971] |
| CodeBERT CE | Platt | 0.061 [0.037, 0.714] | 0.751 [0.067, 0.988] |
| FlakyLens focal | Raw | 0.002 [0.001, 0.020] (SD 0.001) | 0.002 [0.001, 0.092] (SD 0.001) |
| FlakyLens focal | Platt | 0.092 [0.070, 0.722] (SD 0.074) | 0.726 [0.114, 0.991] (SD 0.039) |
| RLCD Laya-512 | Raw | 0.341 [0.219, 0.606] (SD 0.186) | 0.743 [0.407, 0.991] (SD 0.028) |
| RLCD Laya-512 | Platt | 0.364 [0.185, 0.688] (SD 0.097) | 0.742 [0.408, 0.984] (SD 0.037) |
| CE-only Laya-512 | Raw | 0.237 [0.131, 0.696] (SD 0.174) | 0.640 [0.256, 0.986] (SD 0.194) |
| CE-only Laya-512 | Platt | 0.269 [0.161, 0.727] (SD 0.049) | 0.740 [0.307, 0.985] (SD 0.074) |
| Kev-4B | Raw | 0.571 [0.444, 0.834] (SD 0.007) | 0.874 [0.658, 1.000] (SD 0.034) |
| Kev-4B | Platt | 0.291 [0.196, 0.814] (SD 0.174) | 0.851 [0.374, 1.000] (SD 0.036) |
| Clef | Raw | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| Clef | Platt | 0.017 [0.000, 0.045] | 0.026 [0.004, 0.899] |
| Clef-flash | Raw | 0.000 [0.000, 0.001] | 0.000 [0.000, 0.001] |
| Clef-flash | Platt | 0.019 [0.004, 0.040] | 0.415 [0.015, 0.869] |
| Jev | Raw | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| Jev | Platt | 0.034 [0.006, 0.110] | 0.170 [0.048, 0.813] |
| Length-only | Raw | 0.024 [0.006, 0.301] | 0.272 [0.218, 0.911] |

## Break-even cost ratio (A6)

The cost ratio (a missed real failure against a needless look at a flaky one) up to which acting on the model's labels costs less than looking at every failure, at each flaky share of the failures. "none": no ratio from 1 up saves. Seed-mean break-even, as A6 (no interval).

| Model | 3.4% | 10% | 25% | 50% | 75% |
|---|---|---|---|---|---|
| CodeBERT CE | none | none | 2 | 6 | 18 |
| FlakyLens focal | none | none | 1 | 4 | 12 |
| RLCD Laya-512 | none | none | 1 | 3 | 10 |
| CE-only Laya-512 | none | none | 2 | 5 | 15 |
| Kev-4B (binary head) | none | none | 2 | 7 | 20 |
| Clef (six-way P(flaky)) | none | none | 2 | 5 | 15 |
| Clef-flash (six-way P(flaky)) | none | none | 1 | 4 | 12 |
| Jev (six-way P(flaky)) | none | none | 2 | 7 | 20 |
| Length-only | none | none | 1 | 3 | 9 |

Kev-4B's top 100 on FlakeBench (binary head, raw; A6): 77 non-flaky [65, 88].

## Category hints (F6; FlakeBench's 276 flaky tests, five causes)

| | Top-1 accuracy | Top-2 accuracy |
|---|---|---|
| Kev-4B, raw | 0.671 [0.580, 0.759] (SD 0.020) | 0.872 [0.814, 0.922] (SD 0.020) |
| Kev-4B, BCTS | 0.594 [0.461, 0.742] (SD 0.038) | 0.774 [0.658, 0.880] (SD 0.051) |
| Most common training cause (two most common) | 0.326 | 0.601 |

## FlakeFlagger, as framing only

FlakeFlagger's predictor flagged 4,683 non-flaky tests against 583 true flaky ones, about 8 false alarms per flaky test found (Table III). It uses rerun and coverage features, which no model here sees, so the comparison is framing, not a result. Source: FlakeFlagger (ICSE 2021), Table III.

## Macros

`practicality_macros.tex`: `\PRKevTopOnePerHundred` = 22.8, `\PRKevTopOneRecall` = 0.07, `\PRKevTopOneAlarms` = 3.4, `\PRKevTopOneAlarmsLo` = 1.8, `\PRKevTopOneAlarmsHi` = 7.2, `\PRKevTopOneAlarmsRelabelled` = 3.3, `\PRKevTopFivePerHundred` = 19.4, `\PRKevTopFiveRecall` = 0.29, `\PRKevTopFiveAlarms` = 4.2, `\PRKevTopFiveAlarmsLo` = 2.7, `\PRKevTopFiveAlarmsHi` = 7.1, `\PRKevTopFiveAlarmsRelabelled` = 3.8, `\PRKevTopTenPerHundred` = 14.3, `\PRKevTopTenRecall` = 0.43, `\PRKevTopTenAlarms` = 6.0, `\PRKevTopTenAlarmsLo` = 4.1, `\PRKevTopTenAlarmsHi` = 9.6, `\PRKevTopTenAlarmsRelabelled` = 5.2, `\PRKevTopFiveRecallLo` = 0.19, `\PRKevTopFiveRecallHi` = 0.40, `\PRKevTopHundredNonFlaky` = 77, `\PRKevIDoFTNonFlakyPerHundred` = 48.7, `\PRKevIDoFTNonFlakyRecall` = 0.49, `\PRKevIDoFTWrongPerFound` = 1.05, `\PRKevCoverageOnePct` = 0.51, `\PRKevCoverageOnePctLo` = 0.35, `\PRKevCoverageOnePctHi` = 0.78, `\PRKevBreakEvenThreeFour` = none, `\PRKevBreakEvenTen` = none, `\PRKevBreakEvenTwentyFive` = 2, `\PRKevBreakEvenFifty` = 7, `\PRKevBreakEvenSeventyFive` = 20, `\PRKevCatTopOneRaw` = 67, `\PRKevCatTopTwoRaw` = 87, `\PRKevCatTopOneBCTS` = 59, `\PRKevCatTopTwoBCTS` = 77, `\PRCatFloorTopOne` = 33, `\PRCatFloorTopTwo` = 60, `\PRFlakeFlaggerFalsePositives` = 4,683, `\PRFlakeFlaggerTrueFlaky` = 583, `\PRFlakeFlaggerAlarms` = 8.0, `\PRClefDollarsPerThousand` = 0.099, `\PRClefflashDollarsPerThousand` = 0.037, `\PRJevDollarsPerThousand` = 0.026.
