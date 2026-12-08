| Model | AUPRC [95% CI] | vs length-only: difference [95% CI] | vs length + surface features: difference [95% CI] | Brier skill raw / Platt (primary, ADR 0002) [95% CI] / Platt+EM [95% CI] | Per-fold AUPRC | Per-category AUPRC |
|---|---|---|---|---|---|---|
| codebert_ce | 0.111 [0.070, 0.165] | +0.036 [+0.007, +0.075] | -0.022 [-0.086, +0.031] | -0.006 / 0.025 [-0.011, 0.046] / -0.287 [-0.620, -0.109] | 0.063 / 0.117 / 0.202 / 0.125 | async wait 0.092, concurrency 0.052, test order dependency 0.018, time 0.010, unordered collections 0.009 |
| laya512_ce | 0.079 [0.056, 0.111] | +0.004 [-0.018, +0.023] | -0.054 [-0.106, -0.016] | -0.017 / -0.002 [-0.049, 0.026] / -0.354 [-0.723, -0.176] | 0.092 / 0.080 / 0.107 / 0.112 | async wait 0.036, concurrency 0.037, test order dependency 0.016, time 0.007, unordered collections 0.009 |
| laya512_rlcd_advnone (reported only) | 0.090 [0.060, 0.130] | +0.015 [-0.009, +0.043] | -0.043 [-0.104, +0.002] | -0.026 / 0.011 [-0.030, 0.031] / -0.343 [-0.702, -0.159] | 0.106 / 0.089 / 0.151 / 0.094 | async wait 0.062, concurrency 0.038, test order dependency 0.018, time 0.006, unordered collections 0.006 |

Baselines on the same tests: length-only AUPRC 0.075, length + surface features 0.133.

Sensitivity without the 94 conflicting-label rows:

| Model | n | vs length-only | vs length + surface features |
|---|---|---|---|
| codebert_ce | 8116 | +0.039 [+0.005, +0.082] | -0.031 [-0.108, +0.032] |
| laya512_ce | 8116 | -0.003 [-0.026, +0.019] | -0.072 [-0.134, -0.026] |
| laya512_rlcd_advnone | 8116 | +0.010 [-0.017, +0.042] | -0.060 [-0.126, -0.005] |

Rule outcome (length-only, deciding models codebert_ce, laya512_ce): **Go**; without the conflicting rows: **Go**. The stage-1 detection call is a project decision.
