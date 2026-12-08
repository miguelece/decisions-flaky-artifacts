# W step 3: RQ2 across FlakeBench and ReproFlake

`python scripts/final_rq2.py` (project decision, 2026-11-11: ID/OD/TD with four-way beside; the cells against length-only computed; the limits recounted on the frozen set).

## RQ2 across both datasets

Category macro-F1 on FlakeBench (flaky-only, 276 flaky tests, five categories) beside ReproFlake (ID/OD/TD, 836 tests without NIO; four-way, 941 tests), raw and BCTS (fix-absent), pooled over the four test folds; one prediction per test. Each value with its 95% two-level interval (projects, seeds and, on ReproFlake, Jev's two runs resampled, BCTS refitted in each resample; Jev answered FlakeBench once). Differences against the drawn floor (FlakeBench 0.181; ID/OD/TD 0.315; four-way 0.209) and against length-only: k/3 = seeds whose own interval is above zero; **ahead** = the two-level interval excludes zero and, for fine-tuned models, all three seeds agree. FlakeBench and four-way floor margins use 10,000 resamples († not stable there); every other cell 1,000. Hosted models answer once (no k/3). ‡ the FlakeBench verdict differs when the conflicting tests (each pair of identical tests with both labels) are left out.

| Model | Method | FlakeBench macro-F1 | − floor | − length-only | ReproFlake ID/OD/TD | − floor | − length-only | ReproFlake four-way | − floor | − length-only |
|---|---|---|---|---|---|---|---|---|---|---|
| CodeBERT CE | raw | 0.221 [0.140, 0.286] | +0.040 [−0.032, +0.114] 0/3 | −0.063 [−0.150, +0.028] 0/3 | 0.384 [0.317, 0.416] | +0.068 [−0.006, +0.114] 0/3 | +0.032 [−0.090, +0.097] 0/3 | 0.251 [0.197, 0.293] | +0.041 [−0.003, +0.080] 0/3 | +0.003 [−0.067, +0.053] 0/3 |
| CodeBERT CE | BCTS | 0.155 [0.103, 0.260] | −0.026 [−0.075, +0.077] 0/3 | −0.130 [−0.207, +0.022] 0/3 | 0.349 [0.288, 0.546] | +0.034 [−0.021, +0.238] 1/3 | −0.003 [−0.080, +0.197] 0/3 | 0.246 [0.194, 0.383] | +0.037 [−0.006, +0.179] 2/3 | −0.001 [−0.057, +0.141] 0/3 |
| FlakyLens focal | raw | 0.509 [0.409, 0.586] | +0.328 [+0.226, +0.411] 3/3 **ahead** | +0.225 [+0.112, +0.332] 3/3 **ahead** | 0.454 [0.311, 0.576] | +0.138 [−0.007, +0.264] 2/3 | +0.102 [−0.067, +0.228] 0/3 | 0.323 [0.226, 0.411] | +0.114 [+0.009, +0.193] 2/3 | +0.076 [−0.040, +0.165] 0/3 |
| FlakyLens focal | BCTS | 0.449 [0.323, 0.575] | +0.267 [+0.154, +0.394] 3/3 **ahead** | +0.164 [+0.034, +0.323] 3/3 **ahead** ‡ | 0.419 [0.279, 0.541] | +0.104 [−0.028, +0.215] 0/3 | +0.067 [−0.079, +0.178] 0/3 | 0.300 [0.196, 0.388] | +0.091 [−0.004, +0.176] 1/3 | +0.053 [−0.053, +0.130] 0/3 |
| RLCD Laya-512 | raw | 0.411 [0.298, 0.543] | +0.230 [+0.117, +0.366] 3/3 **ahead** | +0.126 [−0.011, +0.303] 1/3 | 0.370 [0.295, 0.481] | +0.055 [−0.010, +0.158] 0/3 | +0.018 [−0.048, +0.103] 0/3 | 0.266 [0.198, 0.350] | +0.057 [+0.006, +0.127] 2/3 † | +0.019 [−0.035, +0.081] 0/3 |
| RLCD Laya-512 | BCTS | 0.327 [0.223, 0.453] | +0.146 [+0.045, +0.280] 3/3 **ahead** | +0.042 [−0.085, +0.212] 0/3 | 0.412 [0.298, 0.527] | +0.096 [−0.001, +0.206] 3/3 | +0.060 [−0.030, +0.160] 2/3 | 0.292 [0.210, 0.383] | +0.083 [+0.012, +0.167] 3/3 **ahead** | +0.045 [−0.019, +0.122] 1/3 |
| CE-only Laya-512 | raw | 0.398 [0.249, 0.529] | +0.217 [+0.064, +0.355] 2/3 ‡ | +0.114 [−0.043, +0.278] 2/3 | 0.426 [0.318, 0.561] | +0.110 [+0.009, +0.239] 2/3 | +0.074 [−0.026, +0.190] 0/3 | 0.302 [0.220, 0.394] | +0.093 [+0.017, +0.169] 2/3 | +0.055 [−0.019, +0.130] 0/3 |
| CE-only Laya-512 | BCTS | 0.277 [0.159, 0.406] | +0.096 [−0.018, +0.235] 2/3 | −0.008 [−0.146, +0.161] 0/3 | 0.454 [0.309, 0.559] | +0.138 [+0.004, +0.235] 2/3 | +0.102 [−0.029, +0.191] 2/3 | 0.320 [0.215, 0.396] | +0.111 [+0.012, +0.181] 3/3 **ahead** † | +0.073 [−0.021, +0.134] 2/3 |
| Kev-4B | raw | 0.640 [0.546, 0.719] | +0.459 [+0.361, +0.544] 3/3 **ahead** | +0.355 [+0.244, +0.471] 3/3 **ahead** | 0.547 [0.414, 0.664] | +0.232 [+0.096, +0.350] 3/3 **ahead** | +0.196 [+0.046, +0.320] 3/3 **ahead** | 0.394 [0.290, 0.541] | +0.185 [+0.085, +0.320] 3/3 **ahead** | +0.147 [+0.035, +0.288] 3/3 **ahead** |
| Kev-4B | BCTS | 0.577 [0.450, 0.708] | +0.396 [+0.278, +0.529] 3/3 **ahead** | +0.292 [+0.153, +0.460] 3/3 **ahead** | 0.579 [0.411, 0.694] | +0.263 [+0.105, +0.370] 3/3 **ahead** | +0.227 [+0.058, +0.343] 3/3 **ahead** | 0.418 [0.286, 0.507] | +0.208 [+0.084, +0.295] 3/3 **ahead** | +0.170 [+0.041, +0.257] 3/3 **ahead** |
| Clef | raw | 0.688 [0.597, 0.759] | +0.507 [+0.413, +0.582] **ahead** | +0.404 [+0.283, +0.522] **ahead** | 0.576 [0.440, 0.676] | +0.260 [+0.128, +0.360] **ahead** | +0.224 [+0.059, +0.338] **ahead** | 0.394 [0.297, 0.475] | +0.185 [+0.093, +0.263] **ahead** | +0.147 [+0.043, +0.234] **ahead** |
| Clef | BCTS | 0.553 [0.401, 0.648] | +0.371 [+0.222, +0.478] **ahead** | +0.268 [+0.091, +0.397] **ahead** | 0.549 [0.392, 0.673] | +0.234 [+0.087, +0.353] **ahead** | +0.197 [+0.046, +0.314] **ahead** | 0.403 [0.266, 0.488] | +0.193 [+0.058, +0.268] **ahead** | +0.155 [+0.025, +0.233] **ahead** |
| Clef-flash | raw | 0.589 [0.509, 0.666] | +0.408 [+0.322, +0.489] **ahead** | +0.305 [+0.191, +0.441] **ahead** | 0.537 [0.400, 0.646] | +0.221 [+0.084, +0.336] **ahead** | +0.185 [+0.024, +0.314] **ahead** | 0.404 [0.300, 0.489] | +0.195 [+0.080, +0.281] **ahead** | +0.157 [+0.041, +0.245] **ahead** |
| Clef-flash | BCTS | 0.413 [0.292, 0.533] | +0.232 [+0.120, +0.364] **ahead** | +0.129 [−0.007, +0.276] ‡ | 0.531 [0.350, 0.648] | +0.215 [+0.042, +0.331] **ahead** | +0.179 [−0.005, +0.299] | 0.452 [0.251, 0.492] | +0.243 [+0.043, +0.299] **ahead** | +0.205 [+0.004, +0.264] **ahead** |
| Jev | raw | 0.659 [0.570, 0.727] | +0.478 [+0.385, +0.553] **ahead** | +0.374 [+0.260, +0.491] **ahead** | 0.526 [0.389, 0.636] | +0.211 [+0.077, +0.326] **ahead** | +0.175 [+0.005, +0.307] **ahead** | 0.374 [0.279, 0.491] | +0.165 [+0.064, +0.273] **ahead** | +0.127 [+0.013, +0.242] **ahead** |
| Jev | BCTS | 0.576 [0.399, 0.662] | +0.395 [+0.229, +0.486] **ahead** | +0.291 [+0.110, +0.407] **ahead** | 0.578 [0.390, 0.663] | +0.263 [+0.081, +0.348] **ahead** | +0.227 [+0.024, +0.318] **ahead** | 0.540 [0.279, 0.567] | +0.331 [+0.072, +0.362] **ahead** | +0.293 [+0.025, +0.323] **ahead** |
| Length-only | raw | 0.285 [0.198, 0.338] | +0.103 [+0.031, +0.158] **ahead** | — | 0.352 [0.293, 0.426] | +0.037 [−0.007, +0.103] | — | 0.247 [0.197, 0.306] | +0.038 [+0.004, +0.084] **ahead** | — |

FlakyLens focal is FlakyLens's loss and class weighting under this project's training protocol (patience 5), beside CodeBERT CE, the same backbone with cross-entropy. Length-only has no calibration (raw).

## Transfer (T)

Macro-F1 on the categories both datasets share (ID/OD/TD after the category transfer's mapping), trained on one dataset and tested on the other, raw and BCTS, pooled over the four test folds of the target; one prediction per test (836 target tests on ReproFlake, 243 target tests on FlakeBench). Points are seed means; differences carry A15's 95% two-level interval at 10,000 resamples and k/3. Raw is the category transfer's primary method; BCTS is flagged (fits on the source's validation tests).

| From → to | Model | Method | Transfer | − floor | − in-dataset |
|---|---|---|---|---|---|
| FlakeBench → ReproFlake | Kev-4B | raw | 0.657 | +0.342 [+0.131, +0.491] 3/3 **ahead** | +0.110 [−0.102, +0.239] 0/3 |
| FlakeBench → ReproFlake | Kev-4B | BCTS | 0.456 | +0.140 [−0.007, +0.376] 3/3 † | −0.125 [−0.276, +0.161] 0/3 |
| FlakeBench → ReproFlake | CodeBERT CE | raw | 0.292 | −0.023 [−0.138, +0.102] 0/3 | −0.091 [−0.215, +0.058] 0/3 |
| FlakeBench → ReproFlake | CodeBERT CE | BCTS | 0.295 | −0.020 [−0.171, +0.125] 0/3 | −0.059 [−0.338, +0.083] 0/3 |
| FlakeBench → ReproFlake | CE-only Laya-512 | raw | 0.222 | −0.094 [−0.159, −0.021] 0/3 **behind** † | −0.204 [−0.361, −0.079] 0/3 **behind** |
| FlakeBench → ReproFlake | CE-only Laya-512 | BCTS | 0.358 | +0.043 [−0.164, +0.190] 0/3 | −0.095 [−0.328, +0.117] 0/3 |
| FlakeBench → ReproFlake | RLCD Laya-512 | raw | 0.292 | −0.023 [−0.186, +0.140] 0/3 | −0.078 [−0.278, +0.114] 0/3 |
| FlakeBench → ReproFlake | RLCD Laya-512 | BCTS | 0.317 | +0.001 [−0.195, +0.112] 0/3 | −0.106 [−0.328, +0.054] 0/3 |
| ReproFlake → FlakeBench | Kev-4B | raw | 0.482 | +0.172 [+0.077, +0.340] 3/3 **ahead** | −0.321 [−0.443, −0.097] 0/3 **behind** |
| ReproFlake → FlakeBench | Kev-4B | BCTS | 0.553 | +0.243 [+0.089, +0.403] 3/3 **ahead** | −0.098 [−0.352, +0.051] 0/3 |
| ReproFlake → FlakeBench | CodeBERT CE | raw | 0.123 | −0.187 [−0.226, −0.083] 0/3 **behind** | −0.283 [−0.411, −0.107] 0/3 **behind** |
| ReproFlake → FlakeBench | CodeBERT CE | BCTS | 0.207 | −0.103 [−0.191, +0.050] 0/3 † | −0.186 [−0.394, −0.015] 0/3 **behind** |
| ReproFlake → FlakeBench | CE-only Laya-512 | raw | 0.220 | −0.090 [−0.166, +0.006] 0/3 | −0.211 [−0.438, +0.008] 0/3 |
| ReproFlake → FlakeBench | CE-only Laya-512 | BCTS | 0.290 | −0.020 [−0.139, +0.142] 0/3 | −0.175 [−0.363, +0.051] 0/3 |
| ReproFlake → FlakeBench | RLCD Laya-512 | raw | 0.168 | −0.143 [−0.202, −0.041] 0/3 | −0.275 [−0.443, −0.110] 0/3 **behind** |
| ReproFlake → FlakeBench | RLCD Laya-512 | BCTS | 0.215 | −0.095 [−0.186, +0.107] 0/3 | −0.191 [−0.383, +0.023] 0/3 |
| ReproFlake → FlakeBench | FlakyLens focal | raw | 0.507 | +0.197 [+0.016, +0.318] 2/3 | −0.199 [−0.324, −0.122] 0/3 **behind** |
| ReproFlake → FlakeBench | FlakyLens focal | BCTS | 0.306 | −0.004 [−0.144, +0.225] 0/3 | −0.337 [−0.488, −0.044] 0/3 **behind** |

## Limits

Recounted on the 941 frozen ReproFlake tests (projects as the folds group them), beside the count the logs give.

| Limit | Logged | Source | Frozen set |
|---|---|---|---|
| One category per repository | 127 of 135 repositories hold one category | `the working notes` | 127 of 135 (7 hold two, 1 three or more) |
| NIO from one project | NIO is 95% junit-quickcheck (100 of 105) | `the working notes` | 100 of 105 (95%) pholser/junit-quickcheck; 3 projects |
| OD mostly one project | OD is 69% ormlite-core (85 of 123) | `the working notes` | 85 of 123 (69%) j256/ormlite-core; 8 projects |
| TD from one source | TD is all Jira | `the working notes` | Jira 36 of 36 |
| Overlap with IDoFT | 651 tests overlap IDoFT | `the working notes` | 618 of the frozen tests; 323 without them |

## Without the IDoFT-overlap tests (S2)

Four-way macro-F1 on 323 tests (the frozen ReproFlake tests outside the overlap), raw and BCTS, pooled over the four test folds; one prediction per test. Differences with A15's 95% two-level interval at 10,000 resamples and k/3 († not stable there).

| Model | Method | − floor | − length-only |
|---|---|---|---|
| CodeBERT CE | raw | −0.005 [−0.012, +0.002] 0/3 | −0.038 [−0.083, −0.001] 0/3 |
| CodeBERT CE | BCTS | +0.143 [−0.011, +0.203] 2/3 | +0.109 [−0.062, +0.168] 0/3 |
| FlakyLens focal | raw | +0.171 [+0.003, +0.303] 2/3 | +0.138 [−0.044, +0.270] 1/3 |
| FlakyLens focal | BCTS | +0.134 [−0.023, +0.250] 1/3 | +0.101 [−0.074, +0.221] 0/3 |
| RLCD Laya-512 | raw | +0.049 [−0.001, +0.112] 0/3 | +0.015 [−0.037, +0.072] 0/3 |
| RLCD Laya-512 | BCTS | +0.116 [−0.005, +0.209] 2/3 | +0.083 [−0.035, +0.175] 0/3 |
| CE-only Laya-512 | raw | +0.141 [+0.012, +0.272] 2/3 | +0.108 [−0.019, +0.237] 0/3 |
| CE-only Laya-512 | BCTS | +0.159 [−0.004, +0.242] 2/3 | +0.125 [−0.035, +0.207] 1/3 |
| Kev-4B | raw | +0.159 [+0.029, +0.299] 3/3 **ahead** | +0.126 [−0.014, +0.268] 1/3 |
| Kev-4B | BCTS | +0.214 [+0.038, +0.333] 3/3 **ahead** | +0.180 [+0.002, +0.301] 3/3 **ahead** † |
| Clef | raw | +0.182 [+0.048, +0.324] **ahead** | +0.148 [+0.007, +0.292] **ahead** † |
| Clef | BCTS | +0.236 [+0.028, +0.339] **ahead** | +0.203 [−0.005, +0.306] † |
| Clef-flash | raw | +0.204 [+0.039, +0.371] **ahead** | +0.171 [−0.001, +0.339] † |
| Clef-flash | BCTS | +0.183 [−0.000, +0.329] † | +0.150 [−0.038, +0.298] † |
| Jev | raw | +0.145 [+0.012, +0.292] **ahead** | +0.111 [−0.029, +0.261] |
| Jev | BCTS | +0.214 [+0.024, +0.347] **ahead** | +0.181 [−0.010, +0.315] † |
| Length-only | raw | +0.033 [−0.004, +0.078] | — |

## Checks

- A13 macro-F1 cells and S1 margins: 80 values, all within 1e-09.
- A2 ID/OD/TD margins: 16 values, all within 1e-09.
- A16 FlakeBench length-only: 9 values, all within 1e-09.
- F4 ReproFlake length-only: 2 values, all within 1e-09.
