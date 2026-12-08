# Decision value at realistic failure shares

`python scripts/decision_shares.py`. Population: failing tests whose flaky share is 3.4%, 10%, 25%, 50%, 75%. Each model's calibrated P(flaky) is prior-corrected from FlakeBench's 3.4% to that share, and the 8,210 tests are reweighted to it; this assumes a flaky test's score does not depend on whether it failed. A non-flaky failure labelled flaky costs C (a missed real failure); a flaky failure labelled non-flaky costs 1 (a needless review); reviewing every failure costs 1,000 × share per 1,000 failures. Saving = review-all minus model cost; 95% project-clustered interval of the seed mean. Break-even = the cost ratio up to which the saving stays positive, counting up from C = 1 (savings are not monotone in C; a later stretch where a model flags a few tests that happen to be flaky does not count).

## Break-even cost ratio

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

## Saving per 1,000 failures at 10× (review all = 1,000 × share)

| Model | 3.4% (review all 34) | 10% (review all 100) | 25% (review all 250) | 50% (review all 500) | 75% (review all 750) |
|---|---|---|---|---|---|
| CodeBERT CE | -5.3 [-14.9, +0.0] | -5.6 [-16.3, +0.2] | -8.6 [-20.2, -0.4] | -15.3 [-38.4, +3.4] | +45.2 [-35.0, +113.2] |
| FlakyLens focal | -1.2 [-3.8, +0.0] | -5.2 [-16.1, +0.0] | -12.7 [-31.0, -0.7] | -19.9 [-45.7, +0.7] | +38.5 [-35.8, +97.4] |
| RLCD Laya-512 | +0.0 [+0.0, +0.0] | -0.4 [-1.2, +0.0] | -1.3 [-2.6, -0.3] | -12.7 [-25.4, -2.6] | -0.3 [-68.9, +44.0] |
| CE-only Laya-512 | +0.0 [+0.0, +0.0] | -0.4 [-1.2, +0.0] | -4.8 [-9.6, -1.0] | -19.8 [-42.1, -1.2] | +27.2 [-23.9, +60.8] |
| Kev-4B (binary head) | +0.0 [+0.0, +0.0] | -0.9 [-3.5, +0.5] | -4.8 [-12.1, +0.4] | -12.0 [-35.4, +7.7] | +96.9 [+32.0, +159.4] |
| Clef (six-way P(flaky)) | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | -7.7 [-20.4, +2.5] | -26.1 [-71.0, +7.9] | +93.4 [+12.6, +158.7] |
| Clef-flash (six-way P(flaky)) | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | -1.9 [-5.9, +0.0] | -12.2 [-29.6, +3.7] | +33.1 [-35.5, +85.2] |
| Jev (six-way P(flaky)) | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | -26.3 [-68.6, +8.0] | +114.7 [+32.6, +185.3] |
| Length-only | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | -3.9 [-9.4, +2.1] | -18.2 [-66.5, +15.4] |

## Saving per 1,000 failures at 50× (review all = 1,000 × share)

| Model | 3.4% (review all 34) | 10% (review all 100) | 25% (review all 250) | 50% (review all 500) | 75% (review all 750) |
|---|---|---|---|---|---|
| CodeBERT CE | -14.2 [-44.2, +0.0] | -22.7 [-65.8, +0.0] | -23.6 [-69.0, +0.0] | -15.0 [-49.7, +3.3] | -28.7 [-69.5, -1.5] |
| FlakyLens focal | +0.0 [+0.0, +0.0] | -5.7 [-17.6, +0.0] | -15.8 [-50.0, +0.0] | -25.5 [-68.6, -1.2] | -29.2 [-71.6, -2.1] |
| RLCD Laya-512 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | -2.5 [-6.1, +0.0] | -11.2 [-24.7, -1.3] |
| CE-only Laya-512 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | -2.5 [-6.6, +0.6] | -29.7 [-62.5, -5.9] |
| Kev-4B (binary head) | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | -1.6 [-5.1, +0.0] | -4.0 [-17.2, +2.9] | -19.3 [-49.6, +1.2] |
| Clef (six-way P(flaky)) | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | -22.7 [-71.5, +10.5] |
| Clef-flash (six-way P(flaky)) | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | -3.2 [-10.3, +0.0] | -10.3 [-39.2, +8.7] |
| Jev (six-way P(flaky)) | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | -92.0 [-194.0, -20.0] |
| Length-only | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | -1.6 [-6.2, +0.0] |

## TPR and FPR at the usefulness tables' review budgets (raw ranking, FlakeBench)

| Model | Top 1%: TPR / FPR | Top 5%: TPR / FPR | Top 10%: TPR / FPR |
|---|---|---|---|
| CodeBERT CE | 0.068 [0.042, 0.104] / 0.008 [0.007, 0.009] | 0.228 [0.153, 0.303] / 0.044 [0.041, 0.046] | 0.332 [0.234, 0.437] / 0.092 [0.088, 0.095] |
| FlakyLens focal | 0.040 [0.020, 0.084] / 0.009 [0.008, 0.010] | 0.214 [0.145, 0.292] / 0.044 [0.042, 0.047] | 0.339 [0.243, 0.445] / 0.092 [0.088, 0.095] |
| RLCD Laya-512 | 0.045 [0.024, 0.068] / 0.009 [0.008, 0.009] | 0.175 [0.127, 0.235] / 0.046 [0.044, 0.047] | 0.284 [0.216, 0.361] / 0.094 [0.091, 0.096] |
| CE-only Laya-512 | 0.048 [0.031, 0.074] / 0.009 [0.008, 0.009] | 0.192 [0.130, 0.262] / 0.045 [0.043, 0.047] | 0.293 [0.211, 0.394] / 0.093 [0.090, 0.096] |
| Kev-4B (binary head) | 0.068 [0.036, 0.120] / 0.008 [0.007, 0.009] | 0.289 [0.194, 0.400] / 0.042 [0.038, 0.045] | 0.426 [0.317, 0.550] / 0.089 [0.084, 0.093] |
| Kev-4B (six-way head) | 0.072 [0.045, 0.117] / 0.008 [0.007, 0.009] | 0.284 [0.205, 0.393] / 0.042 [0.039, 0.045] | 0.438 [0.336, 0.551] / 0.088 [0.084, 0.092] |
| Clef (six-way P(flaky)) | 0.065 [0.035, 0.107] / 0.008 [0.007, 0.009] | 0.279 [0.205, 0.375] / 0.042 [0.039, 0.045] | 0.409 [0.307, 0.539] / 0.089 [0.085, 0.093] |
| Clef-flash (six-way P(flaky)) | 0.040 [0.014, 0.078] / 0.009 [0.008, 0.010] | 0.236 [0.157, 0.308] / 0.044 [0.041, 0.047] | 0.370 [0.281, 0.483] / 0.091 [0.087, 0.094] |
| Jev (six-way P(flaky)) | 0.058 [0.032, 0.100] / 0.008 [0.007, 0.009] | 0.271 [0.185, 0.382] / 0.042 [0.039, 0.045] | 0.437 [0.325, 0.562] / 0.088 [0.084, 0.092] |
| Length-only | 0.029 [0.009, 0.049] / 0.009 [0.008, 0.010] | 0.130 [0.078, 0.198] / 0.047 [0.045, 0.049] | 0.290 [0.194, 0.388] / 0.093 [0.090, 0.097] |
| Length + surface features | 0.076 [0.046, 0.121] / 0.008 [0.007, 0.009] | 0.181 [0.119, 0.270] / 0.045 [0.043, 0.047] | 0.322 [0.224, 0.437] / 0.092 [0.089, 0.095] |

## Precision against the flaky share (the same score threshold as each budget)

Flaky tests per 100 flagged when the threshold that flags the top 5% of FlakeBench is applied to a population with the given flaky share.

| Model | 3.4% | 10% | 25% | 50% | 75% |
|---|---|---|---|---|---|
| CodeBERT CE | 15 [10, 20] | 37 [27, 45] | 63 [52, 71] | 84 [77, 88] | 94 [91, 96] |
| FlakyLens focal | 15 [10, 19] | 35 [26, 43] | 62 [51, 70] | 83 [76, 87] | 94 [90, 95] |
| RLCD Laya-512 | 12 [9, 15] | 30 [23, 37] | 56 [48, 63] | 79 [73, 84] | 92 [89, 94] |
| CE-only Laya-512 | 13 [9, 17] | 32 [24, 40] | 59 [48, 66] | 81 [74, 86] | 93 [89, 95] |
| Kev-4B (binary head) | 20 [13, 26] | 43 [33, 53] | 70 [59, 77] | 87 [81, 91] | 95 [93, 97] |
| Kev-4B (six-way head) | 19 [14, 26] | 43 [34, 52] | 69 [61, 76] | 87 [82, 91] | 95 [93, 97] |
| Clef (six-way P(flaky)) | 19 [14, 25] | 42 [34, 51] | 69 [61, 76] | 87 [82, 90] | 95 [93, 97] |
| Clef-flash (six-way P(flaky)) | 16 [11, 20] | 38 [27, 45] | 64 [53, 71] | 84 [77, 88] | 94 [91, 96] |
| Jev (six-way P(flaky)) | 18 [13, 25] | 42 [31, 51] | 68 [58, 76] | 86 [80, 90] | 95 [93, 97] |
| Length-only | 9 [5, 13] | 23 [15, 32] | 48 [35, 59] | 73 [61, 81] | 89 [83, 93] |
| Length + surface features | 12 [8, 18] | 31 [22, 41] | 57 [46, 67] | 80 [72, 86] | 92 [88, 95] |

## Top 100 (Kev-4B, binary head, raw)

Non-flaky tests among the 100 FlakeBench tests Kev-4B rates most likely flaky: seed 42 79.0, seed 43 80.0, seed 44 72.0; mean 77.0 [65.0, 88.0]. They are tests, not failures: FlakeBench labels every test, failing or not.
