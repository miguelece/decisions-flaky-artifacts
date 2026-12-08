# Paired tests among the top models

`python scripts/top_pairs.py`. Every pair in {Kev-4B, Jev, Clef, Clef-flash}, paired on the same 1,000 project resamples (seed 20261013); difference = first minus second, 95% percentile interval. Kev-4B is the mean over seeds 42-44; k/3 = its seeds whose own paired interval is above / below zero. p: two-sided, from the resampled differences; Holm within each table (6 pairs). Thresholds (rerun noise, approved on 2026-11-02): macro-F1 FlakeBench 0.12, ReproFlake 0.05; top-1 FlakeBench 0.11; FlakeBench AUPRC 0.03. A difference is meaningful when its interval excludes zero, it survives Holm, and it is above the threshold (project decision, 2026-11-01).

## FlakeBench flaky-only macro-F1, raw

Values: Clef 0.688 > Jev 0.659 > Kev-4B 0.640 > Clef-flash 0.589.

| Pair | Difference [95% CI] | k/3 above / below | p | p Holm | Verdict |
|---|---|---|---|---|---|
| Kev-4B − Jev | -0.019 [-0.063, +0.037] | 0 / 0 | 0.541 | 0.541 | no difference shown |
| Kev-4B − Clef | -0.048 [-0.096, +0.015] | 0 / 1 | 0.116 | 0.464 | no difference shown |
| Kev-4B − Clef-flash | +0.051 [-0.020, +0.118] | 1 / 0 | 0.158 | 0.474 | no difference shown |
| Jev − Clef | -0.029 [-0.083, +0.022] | — | 0.248 | 0.496 | no difference shown |
| Jev − Clef-flash | +0.070 [-0.005, +0.129] | — | 0.070 | 0.350 | no difference shown |
| Clef − Clef-flash | +0.099 [+0.028, +0.156] | — | 0.016 | 0.096 | Clef ahead before Holm only |

## FlakeBench flaky-only macro-F1, BCTS

Values: Kev-4B 0.577 > Jev 0.576 > Clef 0.553 > Clef-flash 0.413.

| Pair | Difference [95% CI] | k/3 above / below | p | p Holm | Verdict |
|---|---|---|---|---|---|
| Kev-4B − Jev | +0.001 [-0.058, +0.089] | 0 / 0 | 0.871 | 1.000 | no difference shown |
| Kev-4B − Clef | +0.024 [-0.035, +0.110] | 0 / 0 | 0.354 | 1.000 | no difference shown |
| Kev-4B − Clef-flash | +0.164 [+0.078, +0.267] | 3 / 0 | 0.002 | 0.012 | **Kev-4B ahead** |
| Jev − Clef | +0.023 [-0.052, +0.100] | — | 0.553 | 1.000 | no difference shown |
| Jev − Clef-flash | +0.163 [+0.072, +0.243] | — | 0.004 | 0.016 | **Jev ahead** |
| Clef − Clef-flash | +0.139 [+0.067, +0.216] | — | 0.002 | 0.012 | **Clef ahead** |

## FlakeBench top-1 accuracy (flaky tests), raw

Values: Clef 0.714 > Jev 0.696 > Kev-4B 0.671 > Clef-flash 0.652.

| Pair | Difference [95% CI] | k/3 above / below | p | p Holm | Verdict |
|---|---|---|---|---|---|
| Kev-4B − Jev | -0.025 [-0.072, +0.024] | 0 / 0 | 0.316 | 0.947 | no difference shown |
| Kev-4B − Clef | -0.042 [-0.096, +0.009] | 0 / 1 | 0.118 | 0.589 | no difference shown |
| Kev-4B − Clef-flash | +0.019 [-0.060, +0.086] | 0 / 0 | 0.623 | 0.947 | no difference shown |
| Jev − Clef | -0.017 [-0.061, +0.022] | — | 0.414 | 0.947 | no difference shown |
| Jev − Clef-flash | +0.044 [-0.026, +0.091] | — | 0.178 | 0.711 | no difference shown |
| Clef − Clef-flash | +0.062 [+0.000, +0.111] | — | 0.058 | 0.348 | no difference shown |

## FlakeBench top-1 accuracy (flaky tests), BCTS

Values: Jev 0.612 > Kev-4B 0.594 > Clef 0.562 > Clef-flash 0.446.

| Pair | Difference [95% CI] | k/3 above / below | p | p Holm | Verdict |
|---|---|---|---|---|---|
| Kev-4B − Jev | -0.018 [-0.120, +0.090] | 0 / 0 | 0.869 | 1.000 | no difference shown |
| Kev-4B − Clef | +0.033 [-0.044, +0.122] | 0 / 0 | 0.378 | 1.000 | no difference shown |
| Kev-4B − Clef-flash | +0.149 [+0.039, +0.276] | 3 / 0 | 0.006 | 0.024 | **Kev-4B ahead** |
| Jev − Clef | +0.051 [-0.042, +0.142] | — | 0.402 | 1.000 | no difference shown |
| Jev − Clef-flash | +0.167 [+0.052, +0.265] | — | 0.004 | 0.024 | **Jev ahead** |
| Clef − Clef-flash | +0.116 [+0.056, +0.202] | — | 0.004 | 0.024 | **Clef ahead** |

## ReproFlake ID/OD/TD macro-F1, raw

Values: Clef 0.576 > Kev-4B 0.547 > Clef-flash 0.537 > Jev 0.526.

| Pair | Difference [95% CI] | k/3 above / below | p | p Holm | Verdict |
|---|---|---|---|---|---|
| Kev-4B − Jev | +0.021 [-0.067, +0.121] | 0 / 0 | 0.683 | 1.000 | no difference shown |
| Kev-4B − Clef | -0.028 [-0.103, +0.063] | 0 / 0 | 0.509 | 1.000 | no difference shown |
| Kev-4B − Clef-flash | +0.011 [-0.071, +0.111] | 0 / 0 | 0.803 | 1.000 | no difference shown |
| Jev − Clef | -0.049 [-0.095, +0.004] | — | 0.074 | 0.444 | no difference shown |
| Jev − Clef-flash | -0.010 [-0.029, +0.014] | — | 0.410 | 1.000 | no difference shown |
| Clef − Clef-flash | +0.039 [-0.004, +0.081] | — | 0.088 | 0.444 | no difference shown |

## ReproFlake ID/OD/TD macro-F1, BCTS

Values: Kev-4B 0.579 > Jev 0.578 > Clef 0.549 > Clef-flash 0.531.

| Pair | Difference [95% CI] | k/3 above / below | p | p Holm | Verdict |
|---|---|---|---|---|---|
| Kev-4B − Jev | +0.000 [-0.044, +0.091] | 0 / 0 | 0.973 | 1.000 | no difference shown |
| Kev-4B − Clef | +0.030 [-0.057, +0.099] | 0 / 0 | 0.509 | 1.000 | no difference shown |
| Kev-4B − Clef-flash | +0.048 [-0.012, +0.117] | 0 / 0 | 0.108 | 0.647 | no difference shown |
| Jev − Clef | +0.029 [-0.078, +0.097] | — | 0.649 | 1.000 | no difference shown |
| Jev − Clef-flash | +0.048 [-0.012, +0.091] | — | 0.110 | 0.647 | no difference shown |
| Clef − Clef-flash | +0.018 [-0.053, +0.118] | — | 0.633 | 1.000 | no difference shown |

## ReproFlake four-way macro-F1 (flagged), raw

Values: Clef-flash 0.404 > Clef 0.394 > Kev-4B 0.394 > Jev 0.374.

| Pair | Difference [95% CI] | k/3 above / below | p | p Holm | Verdict |
|---|---|---|---|---|---|
| Kev-4B − Jev | +0.020 [-0.039, +0.115] | 0 / 0 | 0.482 | 1.000 | no difference shown |
| Kev-4B − Clef | -0.000 [-0.051, +0.110] | 0 / 0 | 0.867 | 1.000 | no difference shown |
| Kev-4B − Clef-flash | -0.010 [-0.079, +0.124] | 0 / 0 | 1.000 | 1.000 | no difference shown |
| Jev − Clef | -0.020 [-0.078, +0.033] | — | 0.535 | 1.000 | no difference shown |
| Jev − Clef-flash | -0.030 [-0.085, +0.030] | — | 0.486 | 1.000 | no difference shown |
| Clef − Clef-flash | -0.010 [-0.058, +0.054] | — | 0.845 | 1.000 | no difference shown |

## ReproFlake four-way macro-F1 (flagged), BCTS

Values: Jev 0.540 > Clef-flash 0.452 > Kev-4B 0.418 > Clef 0.403.

| Pair | Difference [95% CI] | k/3 above / below | p | p Holm | Verdict |
|---|---|---|---|---|---|
| Kev-4B − Jev | -0.123 [-0.166, +0.085] | 0 / 0 | 0.509 | 1.000 | no difference shown |
| Kev-4B − Clef | +0.015 [-0.050, +0.093] | 0 / 0 | 0.539 | 1.000 | no difference shown |
| Kev-4B − Clef-flash | -0.035 [-0.085, +0.120] | 0 / 0 | 0.779 | 1.000 | no difference shown |
| Jev − Clef | +0.138 [-0.043, +0.188] | — | 0.222 | 1.000 | no difference shown |
| Jev − Clef-flash | +0.088 [+0.016, +0.123] | — | 0.010 | 0.060 | Jev ahead before Holm only |
| Clef − Clef-flash | -0.050 [-0.102, +0.080] | — | 0.679 | 1.000 | no difference shown |

## FlakeBench detection AUPRC, fold-averaged (six-way P(flaky)), raw

Values: Kev-4B 0.161 > Clef 0.152 > Jev 0.137 > Clef-flash 0.119.

| Pair | Difference [95% CI] | k/3 above / below | p | p Holm | Verdict |
|---|---|---|---|---|---|
| Kev-4B − Jev | +0.023 [-0.003, +0.060] | 1 / 0 | 0.076 | 0.396 | no difference shown |
| Kev-4B − Clef | +0.009 [-0.023, +0.053] | 0 / 0 | 0.408 | 1.000 | no difference shown |
| Kev-4B − Clef-flash | +0.042 [-0.003, +0.084] | 0 / 0 | 0.066 | 0.396 | no difference shown |
| Jev − Clef | -0.014 [-0.044, +0.023] | — | 0.432 | 1.000 | no difference shown |
| Jev − Clef-flash | +0.019 [-0.031, +0.060] | — | 0.414 | 1.000 | no difference shown |
| Clef − Clef-flash | +0.033 [-0.016, +0.066] | — | 0.180 | 0.719 | no difference shown |

## FlakeBench detection AUPRC, fold-averaged (six-way P(flaky)), BCTS

Values: Kev-4B 0.166 > Clef 0.124 > Jev 0.118 > Clef-flash 0.087.

| Pair | Difference [95% CI] | k/3 above / below | p | p Holm | Verdict |
|---|---|---|---|---|---|
| Kev-4B − Jev | +0.048 [+0.015, +0.091] | 3 / 0 | 0.010 | 0.050 | **Kev-4B ahead** |
| Kev-4B − Clef | +0.042 [+0.003, +0.097] | 2 / 0 | 0.036 | 0.144 | Kev-4B ahead before Holm only |
| Kev-4B − Clef-flash | +0.079 [+0.041, +0.136] | 3 / 0 | 0.002 | 0.012 | **Kev-4B ahead** |
| Jev − Clef | -0.006 [-0.032, +0.030] | — | 0.885 | 0.885 | no difference shown |
| Jev − Clef-flash | +0.031 [+0.002, +0.072] | — | 0.046 | 0.144 | Jev ahead before Holm only |
| Clef − Clef-flash | +0.037 [+0.001, +0.075] | — | 0.050 | 0.144 | Clef ahead before Holm only |

# Group order: top group > Laya > CodeBERT

Finding 2's order, pair by pair: each of Kev-4B, Jev, Clef and Clef-flash against each Laya variant (8 pairs), and each Laya variant against CodeBERT CE (2 pairs); Holm over the 10 pairs of a table. Two fine-tuned models are paired seed by seed for k/3.

## FlakeBench flaky-only macro-F1, raw

Top group ahead of Laya: 8 of 8 pairs after Holm (8 before). Laya ahead of CodeBERT CE: 2 of 2 after Holm (2 before).

| Pair | Values | Difference [95% CI] | k/3 above / below | p Holm | Verdict |
|---|---|---|---|---|---|
| Kev-4B − RLCD Laya-512 | 0.640 / 0.411 | +0.229 [+0.158, +0.286] | 3 / 0 | 0.020 | **Kev-4B ahead** |
| Kev-4B − CE-only Laya-512 | 0.640 / 0.398 | +0.242 [+0.170, +0.308] | 3 / 0 | 0.020 | **Kev-4B ahead** |
| Jev − RLCD Laya-512 | 0.659 / 0.411 | +0.248 [+0.172, +0.307] | 3 / 0 | 0.020 | **Jev ahead** |
| Jev − CE-only Laya-512 | 0.659 / 0.398 | +0.261 [+0.181, +0.331] | 3 / 0 | 0.020 | **Jev ahead** |
| Clef − RLCD Laya-512 | 0.688 / 0.411 | +0.278 [+0.204, +0.330] | 3 / 0 | 0.020 | **Clef ahead** |
| Clef − CE-only Laya-512 | 0.688 / 0.398 | +0.290 [+0.211, +0.365] | 3 / 0 | 0.020 | **Clef ahead** |
| Clef-flash − RLCD Laya-512 | 0.589 / 0.411 | +0.178 [+0.111, +0.241] | 2 / 0 | 0.020 | **Clef-flash ahead** |
| Clef-flash − CE-only Laya-512 | 0.589 / 0.398 | +0.191 [+0.124, +0.273] | 2 / 0 | 0.020 | **Clef-flash ahead** |
| RLCD Laya-512 − CodeBERT CE | 0.411 / 0.221 | +0.189 [+0.107, +0.276] | 2 / 0 | 0.020 | **RLCD Laya-512 ahead** |
| CE-only Laya-512 − CodeBERT CE | 0.398 / 0.221 | +0.177 [+0.108, +0.242] | 2 / 0 | 0.020 | **CE-only Laya-512 ahead** |

## FlakeBench flaky-only macro-F1, BCTS

Top group ahead of Laya: 7 of 8 pairs after Holm (7 before). Laya ahead of CodeBERT CE: 2 of 2 after Holm (2 before).

| Pair | Values | Difference [95% CI] | k/3 above / below | p Holm | Verdict |
|---|---|---|---|---|---|
| Kev-4B − RLCD Laya-512 | 0.577 / 0.327 | +0.250 [+0.187, +0.306] | 3 / 0 | 0.020 | **Kev-4B ahead** |
| Kev-4B − CE-only Laya-512 | 0.577 / 0.277 | +0.300 [+0.234, +0.381] | 3 / 0 | 0.020 | **Kev-4B ahead** |
| Jev − RLCD Laya-512 | 0.576 / 0.327 | +0.249 [+0.145, +0.314] | 3 / 0 | 0.020 | **Jev ahead** |
| Jev − CE-only Laya-512 | 0.576 / 0.277 | +0.299 [+0.214, +0.368] | 3 / 0 | 0.020 | **Jev ahead** |
| Clef − RLCD Laya-512 | 0.553 / 0.327 | +0.226 [+0.112, +0.306] | 3 / 0 | 0.020 | **Clef ahead** |
| Clef − CE-only Laya-512 | 0.553 / 0.277 | +0.276 [+0.167, +0.366] | 3 / 0 | 0.020 | **Clef ahead** |
| Clef-flash − RLCD Laya-512 | 0.413 / 0.327 | +0.086 [-0.029, +0.185] | 1 / 0 | 0.176 | no difference shown |
| Clef-flash − CE-only Laya-512 | 0.413 / 0.277 | +0.136 [+0.028, +0.239] | 1 / 0 | 0.024 | **Clef-flash ahead** |
| RLCD Laya-512 − CodeBERT CE | 0.327 / 0.155 | +0.172 [+0.117, +0.257] | 3 / 0 | 0.020 | **RLCD Laya-512 ahead** |
| CE-only Laya-512 − CodeBERT CE | 0.277 / 0.155 | +0.122 [+0.084, +0.179] | 2 / 0 | 0.020 | **CE-only Laya-512 ahead** |

## ReproFlake ID/OD/TD macro-F1, raw

Top group ahead of Laya: 0 of 8 pairs after Holm (2 before). Laya ahead of CodeBERT CE: 0 of 2 after Holm (0 before).

| Pair | Values | Difference [95% CI] | k/3 above / below | p Holm | Verdict |
|---|---|---|---|---|---|
| Kev-4B − RLCD Laya-512 | 0.547 / 0.370 | +0.177 [+0.026, +0.299] | 1 / 0 | 0.270 | Kev-4B ahead before Holm only |
| Kev-4B − CE-only Laya-512 | 0.547 / 0.426 | +0.122 [-0.017, +0.255] | 1 / 0 | 0.727 | no difference shown |
| Jev − RLCD Laya-512 | 0.526 / 0.370 | +0.156 [-0.026, +0.297] | 0 / 0 | 0.727 | no difference shown |
| Jev − CE-only Laya-512 | 0.526 / 0.426 | +0.101 [-0.084, +0.256] | 0 / 0 | 0.911 | no difference shown |
| Clef − RLCD Laya-512 | 0.576 / 0.370 | +0.205 [+0.026, +0.328] | 2 / 0 | 0.220 | Clef ahead before Holm only |
| Clef − CE-only Laya-512 | 0.576 / 0.426 | +0.150 [-0.028, +0.287] | 1 / 0 | 0.727 | no difference shown |
| Clef-flash − RLCD Laya-512 | 0.537 / 0.370 | +0.167 [-0.017, +0.300] | 1 / 0 | 0.639 | no difference shown |
| Clef-flash − CE-only Laya-512 | 0.537 / 0.426 | +0.111 [-0.070, +0.254] | 0 / 0 | 0.911 | no difference shown |
| RLCD Laya-512 − CodeBERT CE | 0.370 / 0.384 | -0.014 [-0.073, +0.137] | 0 / 0 | 0.971 | no difference shown |
| CE-only Laya-512 − CodeBERT CE | 0.426 / 0.384 | +0.042 [-0.050, +0.218] | 0 / 0 | 0.911 | no difference shown |

## ReproFlake ID/OD/TD macro-F1, BCTS

Top group ahead of Laya: 0 of 8 pairs after Holm (3 before). Laya ahead of CodeBERT CE: 0 of 2 after Holm (0 before).

| Pair | Values | Difference [95% CI] | k/3 above / below | p Holm | Verdict |
|---|---|---|---|---|---|
| Kev-4B − RLCD Laya-512 | 0.579 / 0.412 | +0.167 [+0.020, +0.276] | 2 / 0 | 0.200 | Kev-4B ahead before Holm only |
| Kev-4B − CE-only Laya-512 | 0.579 / 0.454 | +0.125 [+0.014, +0.214] | 1 / 0 | 0.252 | Kev-4B ahead before Holm only |
| Jev − RLCD Laya-512 | 0.578 / 0.412 | +0.167 [-0.000, +0.285] | 0 / 0 | 0.384 | no difference shown |
| Jev − CE-only Laya-512 | 0.578 / 0.454 | +0.125 [-0.016, +0.226] | 1 / 0 | 0.384 | no difference shown |
| Clef − RLCD Laya-512 | 0.549 / 0.412 | +0.137 [+0.002, +0.246] | 1 / 0 | 0.384 | Clef ahead before Holm only |
| Clef − CE-only Laya-512 | 0.549 / 0.454 | +0.095 [-0.004, +0.183] | 1 / 0 | 0.384 | no difference shown |
| Clef-flash − RLCD Laya-512 | 0.531 / 0.412 | +0.119 [-0.043, +0.255] | 0 / 0 | 0.468 | no difference shown |
| Clef-flash − CE-only Laya-512 | 0.531 / 0.454 | +0.077 [-0.048, +0.188] | 0 / 0 | 0.468 | no difference shown |
| RLCD Laya-512 − CodeBERT CE | 0.412 / 0.349 | +0.063 [-0.041, +0.154] | 0 / 0 | 0.468 | no difference shown |
| CE-only Laya-512 − CodeBERT CE | 0.454 / 0.349 | +0.105 [-0.007, +0.184] | 1 / 0 | 0.384 | no difference shown |

## ReproFlake four-way macro-F1 (flagged), raw

Top group ahead of Laya: 0 of 8 pairs after Holm (3 before). Laya ahead of CodeBERT CE: 0 of 2 after Holm (0 before).

| Pair | Values | Difference [95% CI] | k/3 above / below | p Holm | Verdict |
|---|---|---|---|---|---|
| Kev-4B − RLCD Laya-512 | 0.394 / 0.266 | +0.128 [+0.015, +0.246] | 1 / 0 | 0.320 | Kev-4B ahead before Holm only |
| Kev-4B − CE-only Laya-512 | 0.394 / 0.302 | +0.092 [-0.002, +0.208] | 1 / 0 | 0.420 | no difference shown |
| Jev − RLCD Laya-512 | 0.374 / 0.266 | +0.108 [-0.016, +0.213] | 1 / 0 | 0.456 | no difference shown |
| Jev − CE-only Laya-512 | 0.374 / 0.302 | +0.073 [-0.048, +0.184] | 0 / 0 | 0.492 | no difference shown |
| Clef − RLCD Laya-512 | 0.394 / 0.266 | +0.128 [+0.015, +0.214] | 1 / 0 | 0.320 | Clef ahead before Holm only |
| Clef − CE-only Laya-512 | 0.394 / 0.302 | +0.092 [-0.009, +0.183] | 1 / 0 | 0.420 | no difference shown |
| Clef-flash − RLCD Laya-512 | 0.404 / 0.266 | +0.138 [+0.009, +0.229] | 1 / 0 | 0.384 | Clef-flash ahead before Holm only |
| Clef-flash − CE-only Laya-512 | 0.404 / 0.302 | +0.102 [-0.011, +0.208] | 1 / 0 | 0.430 | no difference shown |
| RLCD Laya-512 − CodeBERT CE | 0.266 / 0.251 | +0.015 [-0.029, +0.096] | 1 / 0 | 0.525 | no difference shown |
| CE-only Laya-512 − CodeBERT CE | 0.302 / 0.251 | +0.051 [-0.014, +0.144] | 1 / 0 | 0.456 | no difference shown |

## ReproFlake four-way macro-F1 (flagged), BCTS

Top group ahead of Laya: 0 of 8 pairs after Holm (6 before). Laya ahead of CodeBERT CE: 0 of 2 after Holm (0 before).

| Pair | Values | Difference [95% CI] | k/3 above / below | p Holm | Verdict |
|---|---|---|---|---|---|
| Kev-4B − RLCD Laya-512 | 0.418 / 0.292 | +0.125 [+0.017, +0.218] | 2 / 0 | 0.200 | Kev-4B ahead before Holm only |
| Kev-4B − CE-only Laya-512 | 0.418 / 0.320 | +0.097 [+0.020, +0.171] | 2 / 0 | 0.200 | Kev-4B ahead before Holm only |
| Jev − RLCD Laya-512 | 0.540 / 0.292 | +0.248 [+0.037, +0.334] | 3 / 0 | 0.200 | Jev ahead before Holm only |
| Jev − CE-only Laya-512 | 0.540 / 0.320 | +0.220 [+0.026, +0.292] | 2 / 0 | 0.200 | Jev ahead before Holm only |
| Clef − RLCD Laya-512 | 0.403 / 0.292 | +0.110 [+0.011, +0.192] | 1 / 0 | 0.200 | Clef ahead before Holm only |
| Clef − CE-only Laya-512 | 0.403 / 0.320 | +0.082 [+0.011, +0.148] | 2 / 0 | 0.200 | Clef ahead before Holm only |
| Clef-flash − RLCD Laya-512 | 0.452 / 0.292 | +0.160 [-0.006, +0.254] | 0 / 0 | 0.272 | no difference shown |
| Clef-flash − CE-only Laya-512 | 0.452 / 0.320 | +0.132 [-0.017, +0.215] | 1 / 0 | 0.272 | no difference shown |
| RLCD Laya-512 − CodeBERT CE | 0.292 / 0.246 | +0.046 [-0.034, +0.109] | 0 / 0 | 0.272 | no difference shown |
| CE-only Laya-512 − CodeBERT CE | 0.320 / 0.246 | +0.074 [-0.009, +0.127] | 1 / 0 | 0.272 | no difference shown |

‡: the interval and the unadjusted p disagree at the 5% border (percentile interval against the +1-corrected p); the interval decides the raw verdict.
