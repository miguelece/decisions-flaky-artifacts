# Cross-dataset category transfer, FlakeBench ↔ ReproFlake

Written by `scripts/category_transfer_score.py`. Mapping approved 2026-10-29 (`results/category_transfer/mapping.md`).

## The mapping

| FlakeBench category | n | ReproFlake category | n | Kind | Justification |
|---|---:|---|---:|---|---|
| test order dependency | 90 | OD | 123 | one-to-one | The definitions are the same: "state left behind by other tests" (ReproFlake adds "that ran before it"). |
| async wait | 76 | TD | 36 | **merge** (with concurrency) | TD names "fixed waits" and "timeouts" explicitly, which is FlakeBench's "asynchronous work finishing within a fixed wait". |
| concurrency | 37 | TD | | **merge** (with async wait) | TD names "thread scheduling". FlakeBench's "shared state between threads" is wider than timing (a data race is not a duration), so this row is the loosest fit of the four. |
| unordered collections | 40 | ID | 677 | one-to-one, **ID wider** | ID's own example is "the iteration order of a hash-based collection". ID also covers other unspecified behavior (reflection order and more), which has no FlakeBench counterpart. |
| time | 33 | (none) | | **left out** | Clock, dates and time zones. TD is about durations, not the clock, and ID is about library behavior, not the environment. |
| (none) | | NIO | 105 | **left out** | NIO is a test polluting *its own* rerun. FlakeBench's order dependency is defined by *other* tests. |
| non-flaky | 7,934 | (no class) | | **dropped** | ReproFlake has only flaky tests. In FlakeBench → ReproFlake, the non-flaky probability is dropped before renormalizing. |

**Many-to-one merges:** one. FlakeBench's async wait + concurrency → TD: the two probabilities are summed in FlakeBench → ReproFlake, and both are scored as TD's class in ReproFlake → FlakeBench.

**The mapped label space is three classes on both sides:** ID ≈ unordered collections, OD ≈ test order dependency, TD ≈ async wait + concurrency.

**How it is scored.** Each model's logits are carried onto the three mapped classes (log-sum-exp within a class: the source probabilities restricted to mapped labels, merged classes summed, renormalized). BCTS is fitted on the source dataset's validation tests; target labels are never used to fit. Each source fold-k model scores the target's fold-k test tests, so each target test has one prediction per seed. Mean ± SD over seeds; comparisons are macro-F1 by project-clustered paired bootstrap, with k/3 the seeds whose interval excludes zero.

**Raw is the primary column** (project decision, 2026-10-29). In each direction one arm's BCTS is fitted on FlakeBench's validation folds, which hold only 24–37 tests in the mapped classes, with no OD test in two folds; fold 2's fit is degenerate on every seed (the fit notes under each table). BCTS is reported beside raw, as planned, and flagged.

**Lossy by construction.** The mapping drops time and NIO and merges async wait with concurrency. Category is close to project on ReproFlake: OD is 69% ormlite-core (85 of 123), TD 36 tests from 10 projects; NIO (95% junit-quickcheck) is excluded anyway. The class shares flip between the datasets (ID 16.5% of FlakeBench's mapped tests, 81.0% of ReproFlake's).

## FlakeBench models → ReproFlake

Target: 836 ReproFlake tests (ID 677 (81.0%), OD 123 (14.7%), TD 36 (4.3%)). Floors (macro-F1): majority 0.298, prior shares 0.316; comparisons use the prior shares floor.

| Model | Calibration | Arm | Macro-F1 | AUPRC ID | AUPRC OD | AUPRC TD | Brier skill |
|---|---|---|---|---|---|---|---|
| Kev-4B | raw | FlakeBench → ReproFlake | 0.657 ± 0.020 | 0.975 ± 0.009 | 0.485 ± 0.060 | 0.635 ± 0.035 | -0.370 ± 0.096 |
| Kev-4B | raw | ReproFlake in-dataset | 0.547 ± 0.027 | 0.975 ± 0.006 | 0.678 ± 0.043 | 0.543 ± 0.057 | 0.106 ± 0.057 |
| Kev-4B | BCTS | FlakeBench → ReproFlake | 0.456 ± 0.038 | 0.987 ± 0.002 | 0.422 ± 0.111 | 0.340 ± 0.043 | -0.631 ± 0.077 |
| Kev-4B | BCTS | ReproFlake in-dataset | 0.581 ± 0.011 | 0.969 ± 0.005 | 0.405 ± 0.027 | 0.551 ± 0.063 | 0.280 ± 0.060 |
| CodeBERT CE | raw | FlakeBench → ReproFlake | 0.292 ± 0.080 | 0.793 ± 0.034 | 0.253 ± 0.128 | 0.339 ± 0.122 | -1.091 ± 0.359 |
| CodeBERT CE | raw | ReproFlake in-dataset | 0.384 ± 0.028 | 0.950 ± 0.008 | 0.550 ± 0.059 | 0.102 ± 0.035 | 0.307 ± 0.051 |
| CodeBERT CE | BCTS | FlakeBench → ReproFlake | 0.295 ± 0.077 | 0.849 ± 0.071 | 0.251 ± 0.170 | 0.254 ± 0.082 | -1.260 ± 0.259 |
| CodeBERT CE | BCTS | ReproFlake in-dataset | 0.354 ± 0.019 | 0.952 ± 0.013 | 0.327 ± 0.022 | 0.090 ± 0.026 | 0.128 ± 0.074 |
| CE-only Laya-512 | raw | FlakeBench → ReproFlake | 0.222 ± 0.023 | 0.930 ± 0.015 | 0.283 ± 0.043 | 0.382 ± 0.097 | -1.140 ± 0.126 |
| CE-only Laya-512 | raw | ReproFlake in-dataset | 0.426 ± 0.034 | 0.923 ± 0.034 | 0.290 ± 0.102 | 0.303 ± 0.053 | 0.033 ± 0.117 |
| CE-only Laya-512 | BCTS | FlakeBench → ReproFlake | 0.358 ± 0.082 | 0.952 ± 0.010 | 0.483 ± 0.302 | 0.330 ± 0.171 | -1.242 ± 0.363 |
| CE-only Laya-512 | BCTS | ReproFlake in-dataset | 0.453 ± 0.071 | 0.893 ± 0.058 | 0.193 ± 0.045 | 0.309 ± 0.059 | 0.053 ± 0.097 |
| RLCD Laya-512 | raw | FlakeBench → ReproFlake | 0.292 ± 0.112 | 0.852 ± 0.066 | 0.305 ± 0.185 | 0.435 ± 0.079 | -1.324 ± 0.408 |
| RLCD Laya-512 | raw | ReproFlake in-dataset | 0.370 ± 0.043 | 0.938 ± 0.007 | 0.280 ± 0.017 | 0.256 ± 0.043 | -0.037 ± 0.038 |
| RLCD Laya-512 | BCTS | FlakeBench → ReproFlake | 0.317 ± 0.123 | 0.930 ± 0.038 | 0.263 ± 0.162 | 0.337 ± 0.080 | -1.656 ± 0.406 |
| RLCD Laya-512 | BCTS | ReproFlake in-dataset | 0.423 ± 0.014 | 0.869 ± 0.040 | 0.182 ± 0.027 | 0.342 ± 0.018 | 0.063 ± 0.054 |
| Clef (hosted, zero-shot) | raw | ReproFlake in-dataset | 0.576 | 0.958 | 0.352 | 0.489 | 0.076 |
| Clef (hosted, zero-shot) | BCTS | ReproFlake in-dataset | 0.540 | 0.952 | 0.307 | 0.465 | 0.192 |
| Clef-flash (hosted, zero-shot) | raw | ReproFlake in-dataset | 0.537 | 0.956 | 0.328 | 0.498 | -0.037 |
| Clef-flash (hosted, zero-shot) | BCTS | ReproFlake in-dataset | 0.533 | 0.942 | 0.272 | 0.459 | 0.087 |
| Jev (hosted, zero-shot) | raw | ReproFlake in-dataset | 0.526 | 0.930 | 0.367 | 0.504 | -0.296 |
| Jev (hosted, zero-shot) | BCTS | ReproFlake in-dataset | 0.602 | 0.897 | 0.318 | 0.454 | 0.129 |

AUPRC base rates (ID / OD / TD): 0.810 / 0.147 / 0.043.

- Kev-4B, BCTS on FlakeBench validation (transfer), tests per fold (ID/OD/TD): fold 1: 37 (7/2/28); fold 2: 24 (4/0/20); fold 3: 26 (7/6/13); fold 4: 37 (6/0/31). **Degenerate fits:** fold 2 seed 42 (T 0.12, max |bias| 29.7), fold 2 seed 43 (T 0.08, max |bias| 31.3), fold 2 seed 44 (T 0.15, max |bias| 27.8).
- Kev-4B, BCTS on ReproFlake validation (in-dataset), tests per fold (ID/OD/TD): fold 1: 139 (108/25/6); fold 2: 126 (101/8/17); fold 3: 135 (105/18/12); fold 4: 139 (98/22/19).
- CodeBERT CE, BCTS on FlakeBench validation (transfer), tests per fold (ID/OD/TD): fold 1: 37 (7/2/28); fold 2: 24 (4/0/20); fold 3: 26 (7/6/13); fold 4: 37 (6/0/31). **Degenerate fits:** fold 1 seed 42 (T 0.19, max |bias| 3.2), fold 1 seed 44 (T 0.18, max |bias| 1.1), fold 2 seed 42 (T 0.11, max |bias| 7.9), fold 2 seed 44 (T 0.01, max |bias| 108.4), fold 3 seed 44 (T 0.22, max |bias| 4.6).
- CodeBERT CE, BCTS on ReproFlake validation (in-dataset), tests per fold (ID/OD/TD): fold 1: 139 (108/25/6); fold 2: 126 (101/8/17); fold 3: 135 (105/18/12); fold 4: 139 (98/22/19).
- CE-only Laya-512, BCTS on FlakeBench validation (transfer), tests per fold (ID/OD/TD): fold 1: 37 (7/2/28); fold 2: 24 (4/0/20); fold 3: 26 (7/6/13); fold 4: 37 (6/0/31). **Degenerate fits:** fold 1 seed 44 (T 0.19, max |bias| 4.6), fold 2 seed 42 (T 0.21, max |bias| 0.2), fold 2 seed 43 (T 0.00, max |bias| 1613.4), fold 2 seed 44 (T 0.21, max |bias| 1.6).
- CE-only Laya-512, BCTS on ReproFlake validation (in-dataset), tests per fold (ID/OD/TD): fold 1: 139 (108/25/6); fold 2: 126 (101/8/17); fold 3: 135 (105/18/12); fold 4: 139 (98/22/19).
- RLCD Laya-512, BCTS on FlakeBench validation (transfer), tests per fold (ID/OD/TD): fold 1: 37 (7/2/28); fold 2: 24 (4/0/20); fold 3: 26 (7/6/13); fold 4: 37 (6/0/31). **Degenerate fits:** fold 1 seed 44 (T 0.02, max |bias| 41.7), fold 2 seed 43 (T 0.19, max |bias| 9.1), fold 3 seed 44 (T 0.23, max |bias| 9.8).
- RLCD Laya-512, BCTS on ReproFlake validation (in-dataset), tests per fold (ID/OD/TD): fold 1: 139 (108/25/6); fold 2: 126 (101/8/17); fold 3: 135 (105/18/12); fold 4: 139 (98/22/19).

| Model | Calibration | Transfer − in-dataset | Transfer − floor | In-dataset − floor |
|---|---|---|---|---|
| Kev-4B | raw | +0.110 (0/3) | +0.342 (3/3 above) | +0.232 (3/3 above) |
| Kev-4B | BCTS | -0.125 (2/3 below) | +0.140 (3/3 above) | +0.265 (3/3 above) |
| CodeBERT CE | raw | -0.091 (1/3 below) | -0.023 (1/3 below) | +0.068 (0/3) |
| CodeBERT CE | BCTS | -0.059 (1/3 below) | -0.020 (1/3 below) | +0.038 (1/3 above) |
| CE-only Laya-512 | raw | -0.204 (3/3 below) | -0.094 (3/3 below) | +0.110 (2/3 above) |
| CE-only Laya-512 | BCTS | -0.095 (1/3 below) | +0.043 (0/3) | +0.138 (2/3 above) |
| RLCD Laya-512 | raw | -0.078 (0/3) | -0.023 (0/3) | +0.054 (0/3) |
| RLCD Laya-512 | BCTS | -0.106 (1/3 below) | +0.001 (1/3 below) | +0.107 (3/3 above) |
| Clef (hosted) | raw | — | — | +0.260 [+0.126, +0.360] * |
| Clef (hosted) | BCTS | — | — | +0.224 [+0.093, +0.353] * |
| Clef-flash (hosted) | raw | — | — | +0.221 [+0.084, +0.335] * |
| Clef-flash (hosted) | BCTS | — | — | +0.217 [+0.080, +0.350] * |
| Jev (hosted) | raw | — | — | +0.211 [+0.077, +0.328] * |
| Jev (hosted) | BCTS | — | — | +0.286 [+0.151, +0.394] * |

Trained models: mean difference over seeds, with the seeds (of 3) whose 95% interval excludes zero. Hosted: one run, 95% interval; * excludes zero.

## ReproFlake models → FlakeBench

Target: 243 FlakeBench tests (ID 40 (16.5%), OD 90 (37.0%), TD 113 (46.5%)). Floors (macro-F1): majority 0.163, prior shares 0.310; comparisons use the prior shares floor.

| Model | Calibration | Arm | Macro-F1 | AUPRC ID | AUPRC OD | AUPRC TD | Brier skill |
|---|---|---|---|---|---|---|---|
| Kev-4B | raw | ReproFlake → FlakeBench | 0.482 ± 0.053 | 0.810 ± 0.017 | 0.643 ± 0.038 | 0.869 ± 0.027 | -0.240 ± 0.141 |
| Kev-4B | raw | FlakeBench in-dataset | 0.803 ± 0.009 | 0.840 ± 0.005 | 0.831 ± 0.036 | 0.901 ± 0.039 | 0.557 ± 0.037 |
| Kev-4B | BCTS | ReproFlake → FlakeBench | 0.553 ± 0.008 | 0.727 ± 0.034 | 0.630 ± 0.026 | 0.807 ± 0.021 | 0.160 ± 0.014 |
| Kev-4B | BCTS | FlakeBench in-dataset | 0.650 ± 0.017 | 0.754 ± 0.016 | 0.680 ± 0.025 | 0.716 ± 0.012 | 0.288 ± 0.021 |
| CodeBERT CE | raw | ReproFlake → FlakeBench | 0.123 ± 0.003 | 0.463 ± 0.063 | 0.424 ± 0.038 | 0.463 ± 0.037 | -0.898 ± 0.043 |
| CodeBERT CE | raw | FlakeBench in-dataset | 0.406 ± 0.058 | 0.293 ± 0.102 | 0.401 ± 0.080 | 0.787 ± 0.096 | 0.127 ± 0.070 |
| CodeBERT CE | BCTS | ReproFlake → FlakeBench | 0.207 ± 0.045 | 0.427 ± 0.003 | 0.487 ± 0.083 | 0.542 ± 0.047 | -0.459 ± 0.042 |
| CodeBERT CE | BCTS | FlakeBench in-dataset | 0.394 ± 0.007 | 0.322 ± 0.034 | 0.444 ± 0.051 | 0.738 ± 0.069 | 0.066 ± 0.074 |
| CE-only Laya-512 | raw | ReproFlake → FlakeBench | 0.220 ± 0.046 | 0.544 ± 0.111 | 0.450 ± 0.086 | 0.725 ± 0.047 | -0.900 ± 0.155 |
| CE-only Laya-512 | raw | FlakeBench in-dataset | 0.431 ± 0.210 | 0.469 ± 0.095 | 0.477 ± 0.122 | 0.770 ± 0.077 | 0.227 ± 0.103 |
| CE-only Laya-512 | BCTS | ReproFlake → FlakeBench | 0.290 ± 0.048 | 0.610 ± 0.109 | 0.448 ± 0.032 | 0.765 ± 0.033 | -0.330 ± 0.104 |
| CE-only Laya-512 | BCTS | FlakeBench in-dataset | 0.465 ± 0.050 | 0.384 ± 0.077 | 0.518 ± 0.064 | 0.754 ± 0.106 | 0.128 ± 0.045 |
| RLCD Laya-512 | raw | ReproFlake → FlakeBench | 0.168 ± 0.048 | 0.527 ± 0.099 | 0.397 ± 0.087 | 0.586 ± 0.061 | -0.953 ± 0.224 |
| RLCD Laya-512 | raw | FlakeBench in-dataset | 0.442 ± 0.107 | 0.524 ± 0.131 | 0.446 ± 0.061 | 0.796 ± 0.021 | 0.175 ± 0.121 |
| RLCD Laya-512 | BCTS | ReproFlake → FlakeBench | 0.215 ± 0.061 | 0.524 ± 0.089 | 0.438 ± 0.070 | 0.726 ± 0.035 | -0.381 ± 0.128 |
| RLCD Laya-512 | BCTS | FlakeBench in-dataset | 0.406 ± 0.028 | 0.536 ± 0.091 | 0.420 ± 0.045 | 0.783 ± 0.045 | 0.049 ± 0.077 |
| FlakyLens focal | raw | ReproFlake → FlakeBench | 0.507 ± 0.013 | 0.582 ± 0.076 | 0.644 ± 0.073 | 0.851 ± 0.018 | 0.117 ± 0.055 |
| FlakyLens focal | raw | FlakeBench in-dataset | 0.707 ± 0.035 | 0.771 ± 0.041 | 0.758 ± 0.006 | 0.880 ± 0.009 | 0.458 ± 0.058 |
| FlakyLens focal | BCTS | ReproFlake → FlakeBench | 0.306 ± 0.018 | 0.516 ± 0.047 | 0.431 ± 0.056 | 0.811 ± 0.013 | -0.296 ± 0.030 |
| FlakyLens focal | BCTS | FlakeBench in-dataset | 0.643 ± 0.092 | 0.692 ± 0.129 | 0.666 ± 0.078 | 0.722 ± 0.076 | 0.275 ± 0.103 |
| Clef (hosted, zero-shot) | raw | FlakeBench in-dataset | 0.778 | 0.793 | 0.885 | 0.852 | 0.531 |
| Clef (hosted, zero-shot) | BCTS | FlakeBench in-dataset | 0.649 | 0.698 | 0.770 | 0.730 | 0.375 |
| Clef-flash (hosted, zero-shot) | raw | FlakeBench in-dataset | 0.740 | 0.777 | 0.897 | 0.870 | 0.503 |
| Clef-flash (hosted, zero-shot) | BCTS | FlakeBench in-dataset | 0.627 | 0.660 | 0.771 | 0.779 | 0.322 |
| Jev (hosted, zero-shot) | raw | FlakeBench in-dataset | 0.819 | 0.855 | 0.880 | 0.933 | 0.633 |
| Jev (hosted, zero-shot) | BCTS | FlakeBench in-dataset | 0.801 | 0.733 | 0.808 | 0.809 | 0.533 |

AUPRC base rates (ID / OD / TD): 0.165 / 0.370 / 0.465.

- Kev-4B, BCTS on ReproFlake validation (transfer), tests per fold (ID/OD/TD): fold 1: 139 (108/25/6); fold 2: 126 (101/8/17); fold 3: 135 (105/18/12); fold 4: 139 (98/22/19).
- Kev-4B, BCTS on FlakeBench validation (in-dataset), tests per fold (ID/OD/TD): fold 1: 37 (7/2/28); fold 2: 24 (4/0/20); fold 3: 26 (7/6/13); fold 4: 37 (6/0/31). **Degenerate fits:** fold 2 seed 42 (T 0.12, max |bias| 29.7), fold 2 seed 43 (T 0.08, max |bias| 31.3), fold 2 seed 44 (T 0.15, max |bias| 27.8).
- CodeBERT CE, BCTS on ReproFlake validation (transfer), tests per fold (ID/OD/TD): fold 1: 139 (108/25/6); fold 2: 126 (101/8/17); fold 3: 135 (105/18/12); fold 4: 139 (98/22/19).
- CodeBERT CE, BCTS on FlakeBench validation (in-dataset), tests per fold (ID/OD/TD): fold 1: 37 (7/2/28); fold 2: 24 (4/0/20); fold 3: 26 (7/6/13); fold 4: 37 (6/0/31). **Degenerate fits:** fold 1 seed 42 (T 0.13, max |bias| 3.7), fold 1 seed 44 (T 0.15, max |bias| 1.4), fold 2 seed 42 (T 0.00, max |bias| 355.4), fold 2 seed 43 (T 0.18, max |bias| 0.4), fold 2 seed 44 (T 0.05, max |bias| 20.0), fold 3 seed 42 (T 0.19, max |bias| 9.3).
- CE-only Laya-512, BCTS on ReproFlake validation (transfer), tests per fold (ID/OD/TD): fold 1: 139 (108/25/6); fold 2: 126 (101/8/17); fold 3: 135 (105/18/12); fold 4: 139 (98/22/19).
- CE-only Laya-512, BCTS on FlakeBench validation (in-dataset), tests per fold (ID/OD/TD): fold 1: 37 (7/2/28); fold 2: 24 (4/0/20); fold 3: 26 (7/6/13); fold 4: 37 (6/0/31). **Degenerate fits:** fold 1 seed 44 (T 0.22, max |bias| 3.6), fold 2 seed 43 (T 0.01, max |bias| 34.4), fold 2 seed 44 (T 0.03, max |bias| 20.5).
- RLCD Laya-512, BCTS on ReproFlake validation (transfer), tests per fold (ID/OD/TD): fold 1: 139 (108/25/6); fold 2: 126 (101/8/17); fold 3: 135 (105/18/12); fold 4: 139 (98/22/19).
- RLCD Laya-512, BCTS on FlakeBench validation (in-dataset), tests per fold (ID/OD/TD): fold 1: 37 (7/2/28); fold 2: 24 (4/0/20); fold 3: 26 (7/6/13); fold 4: 37 (6/0/31). **Degenerate fits:** fold 1 seed 44 (T 0.18, max |bias| 5.9), fold 3 seed 44 (T 0.21, max |bias| 10.7).
- FlakyLens focal, BCTS on ReproFlake validation (transfer), tests per fold (ID/OD/TD): fold 1: 139 (108/25/6); fold 2: 126 (101/8/17); fold 3: 135 (105/18/12); fold 4: 139 (98/22/19). **Degenerate fits:** fold 2 seed 43 (T 0.13, max |bias| 6.2), fold 2 seed 44 (T 0.13, max |bias| 9.4).
- FlakyLens focal, BCTS on FlakeBench validation (in-dataset), tests per fold (ID/OD/TD): fold 1: 37 (7/2/28); fold 2: 24 (4/0/20); fold 3: 26 (7/6/13); fold 4: 37 (6/0/31). **Degenerate fits:** fold 2 seed 42 (T 0.04, max |bias| 51.5), fold 2 seed 43 (T 0.03, max |bias| 45.2).

| Model | Calibration | Transfer − in-dataset | Transfer − floor | In-dataset − floor |
|---|---|---|---|---|
| Kev-4B | raw | -0.321 (3/3 below) | +0.172 (3/3 above) | +0.493 (3/3 above) |
| Kev-4B | BCTS | -0.098 (3/3 below) | +0.243 (3/3 above) | +0.340 (3/3 above) |
| CodeBERT CE | raw | -0.283 (3/3 below) | -0.187 (3/3 below) | +0.095 (1/3 above) |
| CodeBERT CE | BCTS | -0.186 (3/3 below) | -0.103 (2/3 below) | +0.083 (1/3 above) |
| CE-only Laya-512 | raw | -0.211 (2/3 below) | -0.090 (2/3 below) | +0.121 (2/3 above) |
| CE-only Laya-512 | BCTS | -0.175 (2/3 below) | -0.020 (0/3) | +0.155 (2/3 above) |
| RLCD Laya-512 | raw | -0.275 (3/3 below) | -0.143 (2/3 below) | +0.132 (2/3 above) |
| RLCD Laya-512 | BCTS | -0.191 (2/3 below) | -0.095 (1/3 below) | +0.096 (2/3 above) |
| FlakyLens focal | raw | -0.199 (3/3 below) | +0.197 (2/3 above) | +0.396 (3/3 above) |
| FlakyLens focal | BCTS | -0.337 (3/3 below) | -0.004 (0/3) | +0.333 (3/3 above) |
| Clef (hosted) | raw | — | — | +0.467 [+0.368, +0.542] * |
| Clef (hosted) | BCTS | — | — | +0.338 [+0.252, +0.464] * |
| Clef-flash (hosted) | raw | — | — | +0.430 [+0.338, +0.527] * |
| Clef-flash (hosted) | BCTS | — | — | +0.317 [+0.219, +0.481] * |
| Jev (hosted) | raw | — | — | +0.509 [+0.407, +0.573] * |
| Jev (hosted) | BCTS | — | — | +0.491 [+0.413, +0.547] * |

Trained models: mean difference over seeds, with the seeds (of 3) whose 95% interval excludes zero. Hosted: one run, 95% interval; * excludes zero.

## Sensitivity: without concurrency

The sensitivity (2026-10-29): FlakeBench's concurrency maps to nothing, so TD is async wait alone.

### FlakeBench models → ReproFlake

Target: 836 ReproFlake tests (ID 677 (81.0%), OD 123 (14.7%), TD 36 (4.3%)). Floors (macro-F1): majority 0.298, prior shares 0.316; comparisons use the prior shares floor.

| Model | Calibration | Arm | Macro-F1 | AUPRC ID | AUPRC OD | AUPRC TD | Brier skill |
|---|---|---|---|---|---|---|---|
| Kev-4B | raw | FlakeBench → ReproFlake | 0.646 ± 0.026 | 0.974 ± 0.009 | 0.510 ± 0.101 | 0.607 ± 0.040 | -0.392 ± 0.100 |
| Kev-4B | raw | ReproFlake in-dataset | 0.547 ± 0.027 | 0.975 ± 0.006 | 0.678 ± 0.043 | 0.543 ± 0.057 | 0.106 ± 0.057 |
| Kev-4B | BCTS | FlakeBench → ReproFlake | 0.466 ± 0.018 | 0.986 ± 0.002 | 0.444 ± 0.081 | 0.332 ± 0.036 | -0.530 ± 0.054 |
| Kev-4B | BCTS | ReproFlake in-dataset | 0.581 ± 0.011 | 0.969 ± 0.005 | 0.405 ± 0.027 | 0.551 ± 0.063 | 0.280 ± 0.060 |
| CodeBERT CE | raw | FlakeBench → ReproFlake | 0.323 ± 0.112 | 0.793 ± 0.047 | 0.243 ± 0.113 | 0.358 ± 0.109 | -1.007 ± 0.402 |
| CodeBERT CE | raw | ReproFlake in-dataset | 0.384 ± 0.028 | 0.950 ± 0.008 | 0.550 ± 0.059 | 0.102 ± 0.035 | 0.307 ± 0.051 |
| CodeBERT CE | BCTS | FlakeBench → ReproFlake | 0.342 ± 0.097 | 0.846 ± 0.076 | 0.250 ± 0.154 | 0.285 ± 0.086 | -1.097 ± 0.209 |
| CodeBERT CE | BCTS | ReproFlake in-dataset | 0.354 ± 0.019 | 0.952 ± 0.013 | 0.327 ± 0.022 | 0.090 ± 0.026 | 0.128 ± 0.074 |
| CE-only Laya-512 | raw | FlakeBench → ReproFlake | 0.390 ± 0.036 | 0.922 ± 0.014 | 0.296 ± 0.038 | 0.340 ± 0.068 | -0.914 ± 0.147 |
| CE-only Laya-512 | raw | ReproFlake in-dataset | 0.426 ± 0.034 | 0.923 ± 0.034 | 0.290 ± 0.102 | 0.303 ± 0.053 | 0.033 ± 0.117 |
| CE-only Laya-512 | BCTS | FlakeBench → ReproFlake | 0.377 ± 0.091 | 0.947 ± 0.015 | 0.485 ± 0.307 | 0.344 ± 0.114 | -1.061 ± 0.376 |
| CE-only Laya-512 | BCTS | ReproFlake in-dataset | 0.453 ± 0.071 | 0.893 ± 0.058 | 0.193 ± 0.045 | 0.309 ± 0.059 | 0.053 ± 0.097 |
| RLCD Laya-512 | raw | FlakeBench → ReproFlake | 0.352 ± 0.153 | 0.873 ± 0.049 | 0.300 ± 0.175 | 0.382 ± 0.159 | -1.243 ± 0.416 |
| RLCD Laya-512 | raw | ReproFlake in-dataset | 0.370 ± 0.043 | 0.938 ± 0.007 | 0.280 ± 0.017 | 0.256 ± 0.043 | -0.037 ± 0.038 |
| RLCD Laya-512 | BCTS | FlakeBench → ReproFlake | 0.337 ± 0.114 | 0.928 ± 0.040 | 0.264 ± 0.181 | 0.326 ± 0.076 | -1.411 ± 0.370 |
| RLCD Laya-512 | BCTS | ReproFlake in-dataset | 0.423 ± 0.014 | 0.869 ± 0.040 | 0.182 ± 0.027 | 0.342 ± 0.018 | 0.063 ± 0.054 |
| Clef (hosted, zero-shot) | raw | ReproFlake in-dataset | 0.576 | 0.958 | 0.352 | 0.489 | 0.076 |
| Clef (hosted, zero-shot) | BCTS | ReproFlake in-dataset | 0.540 | 0.952 | 0.307 | 0.465 | 0.192 |
| Clef-flash (hosted, zero-shot) | raw | ReproFlake in-dataset | 0.537 | 0.956 | 0.328 | 0.498 | -0.037 |
| Clef-flash (hosted, zero-shot) | BCTS | ReproFlake in-dataset | 0.533 | 0.942 | 0.272 | 0.459 | 0.087 |
| Jev (hosted, zero-shot) | raw | ReproFlake in-dataset | 0.526 | 0.930 | 0.367 | 0.504 | -0.296 |
| Jev (hosted, zero-shot) | BCTS | ReproFlake in-dataset | 0.602 | 0.897 | 0.318 | 0.454 | 0.129 |

AUPRC base rates (ID / OD / TD): 0.810 / 0.147 / 0.043.

- Kev-4B, BCTS on FlakeBench validation (transfer), tests per fold (ID/OD/TD): fold 1: 29 (7/2/20); fold 2: 20 (4/0/16); fold 3: 24 (7/6/11); fold 4: 28 (6/0/22). **Degenerate fits:** fold 2 seed 42 (T 0.13, max |bias| 34.4), fold 2 seed 43 (T 0.10, max |bias| 29.9), fold 2 seed 44 (T 0.10, max |bias| 49.1).
- Kev-4B, BCTS on ReproFlake validation (in-dataset), tests per fold (ID/OD/TD): fold 1: 139 (108/25/6); fold 2: 126 (101/8/17); fold 3: 135 (105/18/12); fold 4: 139 (98/22/19).
- CodeBERT CE, BCTS on FlakeBench validation (transfer), tests per fold (ID/OD/TD): fold 1: 29 (7/2/20); fold 2: 20 (4/0/16); fold 3: 24 (7/6/11); fold 4: 28 (6/0/22). **Degenerate fits:** fold 1 seed 42 (T 0.22, max |bias| 3.0), fold 1 seed 44 (T 0.24, max |bias| 2.2), fold 2 seed 42 (T 0.18, max |bias| 8.1), fold 2 seed 44 (T 0.01, max |bias| 132.8), fold 3 seed 42 (T 0.20, max |bias| 8.7), fold 3 seed 43 (T 0.25, max |bias| 2.7), fold 3 seed 44 (T 0.23, max |bias| 4.3).
- CodeBERT CE, BCTS on ReproFlake validation (in-dataset), tests per fold (ID/OD/TD): fold 1: 139 (108/25/6); fold 2: 126 (101/8/17); fold 3: 135 (105/18/12); fold 4: 139 (98/22/19).
- CE-only Laya-512, BCTS on FlakeBench validation (transfer), tests per fold (ID/OD/TD): fold 1: 29 (7/2/20); fold 2: 20 (4/0/16); fold 3: 24 (7/6/11); fold 4: 28 (6/0/22). **Degenerate fits:** fold 1 seed 44 (T 0.19, max |bias| 4.4), fold 2 seed 42 (T 0.24, max |bias| 3.1), fold 2 seed 43 (T 0.00, max |bias| 33.1).
- CE-only Laya-512, BCTS on ReproFlake validation (in-dataset), tests per fold (ID/OD/TD): fold 1: 139 (108/25/6); fold 2: 126 (101/8/17); fold 3: 135 (105/18/12); fold 4: 139 (98/22/19).
- RLCD Laya-512, BCTS on FlakeBench validation (transfer), tests per fold (ID/OD/TD): fold 1: 29 (7/2/20); fold 2: 20 (4/0/16); fold 3: 24 (7/6/11); fold 4: 28 (6/0/22). **Degenerate fits:** fold 1 seed 44 (T 0.02, max |bias| 5.2), fold 2 seed 43 (T 0.15, max |bias| 12.6).
- RLCD Laya-512, BCTS on ReproFlake validation (in-dataset), tests per fold (ID/OD/TD): fold 1: 139 (108/25/6); fold 2: 126 (101/8/17); fold 3: 135 (105/18/12); fold 4: 139 (98/22/19).

| Model | Calibration | Transfer − in-dataset | Transfer − floor | In-dataset − floor |
|---|---|---|---|---|
| Kev-4B | raw | +0.099 (0/3) | +0.331 (3/3 above) | +0.232 (3/3 above) |
| Kev-4B | BCTS | -0.115 (2/3 below) | +0.150 (3/3 above) | +0.265 (3/3 above) |
| CodeBERT CE | raw | -0.061 (1/3 below) | +0.007 (0/3) | +0.068 (0/3) |
| CodeBERT CE | BCTS | -0.012 (1/3 below) | +0.027 (1/3 below) | +0.038 (1/3 above) |
| CE-only Laya-512 | raw | -0.036 (0/3) | +0.074 (0/3) | +0.110 (2/3 above) |
| CE-only Laya-512 | BCTS | -0.076 (1/3 below) | +0.061 (0/3) | +0.138 (2/3 above) |
| RLCD Laya-512 | raw | -0.018 (1/3 below) | +0.036 (1/3 above) | +0.054 (0/3) |
| RLCD Laya-512 | BCTS | -0.086 (1/3 below) | +0.021 (0/3) | +0.107 (3/3 above) |
| Clef (hosted) | raw | — | — | +0.260 [+0.126, +0.360] * |
| Clef (hosted) | BCTS | — | — | +0.224 [+0.093, +0.353] * |
| Clef-flash (hosted) | raw | — | — | +0.221 [+0.084, +0.335] * |
| Clef-flash (hosted) | BCTS | — | — | +0.217 [+0.080, +0.350] * |
| Jev (hosted) | raw | — | — | +0.211 [+0.077, +0.328] * |
| Jev (hosted) | BCTS | — | — | +0.286 [+0.151, +0.394] * |

Trained models: mean difference over seeds, with the seeds (of 3) whose 95% interval excludes zero. Hosted: one run, 95% interval; * excludes zero.

### ReproFlake models → FlakeBench

Target: 206 FlakeBench tests (ID 40 (19.4%), OD 90 (43.7%), TD 76 (36.9%)). Floors (macro-F1): majority 0.203, prior shares 0.306; comparisons use the prior shares floor.

| Model | Calibration | Arm | Macro-F1 | AUPRC ID | AUPRC OD | AUPRC TD | Brier skill |
|---|---|---|---|---|---|---|---|
| Kev-4B | raw | ReproFlake → FlakeBench | 0.488 ± 0.051 | 0.828 ± 0.005 | 0.749 ± 0.040 | 0.830 ± 0.033 | -0.293 ± 0.137 |
| Kev-4B | raw | FlakeBench in-dataset | 0.794 ± 0.007 | 0.847 ± 0.008 | 0.861 ± 0.033 | 0.845 ± 0.059 | 0.537 ± 0.033 |
| Kev-4B | BCTS | ReproFlake → FlakeBench | 0.556 ± 0.008 | 0.741 ± 0.036 | 0.736 ± 0.025 | 0.749 ± 0.027 | 0.141 ± 0.016 |
| Kev-4B | BCTS | FlakeBench in-dataset | 0.723 ± 0.005 | 0.764 ± 0.009 | 0.716 ± 0.018 | 0.628 ± 0.017 | 0.251 ± 0.012 |
| CodeBERT CE | raw | ReproFlake → FlakeBench | 0.137 ± 0.003 | 0.500 ± 0.060 | 0.537 ± 0.019 | 0.370 ± 0.040 | -0.779 ± 0.041 |
| CodeBERT CE | raw | FlakeBench in-dataset | 0.424 ± 0.041 | 0.313 ± 0.103 | 0.447 ± 0.055 | 0.755 ± 0.123 | 0.100 ± 0.077 |
| CodeBERT CE | BCTS | ReproFlake → FlakeBench | 0.227 ± 0.045 | 0.457 ± 0.009 | 0.606 ± 0.059 | 0.451 ± 0.046 | -0.368 ± 0.037 |
| CodeBERT CE | BCTS | FlakeBench in-dataset | 0.395 ± 0.040 | 0.336 ± 0.038 | 0.535 ± 0.046 | 0.660 ± 0.106 | -0.027 ± 0.088 |
| CE-only Laya-512 | raw | ReproFlake → FlakeBench | 0.221 ± 0.057 | 0.563 ± 0.112 | 0.505 ± 0.090 | 0.630 ± 0.040 | -0.876 ± 0.179 |
| CE-only Laya-512 | raw | FlakeBench in-dataset | 0.564 ± 0.152 | 0.469 ± 0.096 | 0.539 ± 0.127 | 0.709 ± 0.088 | 0.212 ± 0.100 |
| CE-only Laya-512 | BCTS | ReproFlake → FlakeBench | 0.287 ± 0.067 | 0.625 ± 0.103 | 0.508 ± 0.037 | 0.672 ± 0.054 | -0.325 ± 0.120 |
| CE-only Laya-512 | BCTS | FlakeBench in-dataset | 0.484 ± 0.025 | 0.411 ± 0.069 | 0.580 ± 0.042 | 0.735 ± 0.062 | 0.069 ± 0.031 |
| RLCD Laya-512 | raw | ReproFlake → FlakeBench | 0.194 ± 0.054 | 0.551 ± 0.086 | 0.479 ± 0.085 | 0.504 ± 0.038 | -0.858 ± 0.215 |
| RLCD Laya-512 | raw | FlakeBench in-dataset | 0.553 ± 0.111 | 0.526 ± 0.120 | 0.524 ± 0.076 | 0.763 ± 0.035 | 0.188 ± 0.114 |
| RLCD Laya-512 | BCTS | ReproFlake → FlakeBench | 0.233 ± 0.062 | 0.537 ± 0.085 | 0.515 ± 0.067 | 0.651 ± 0.042 | -0.343 ± 0.116 |
| RLCD Laya-512 | BCTS | FlakeBench in-dataset | 0.387 ± 0.038 | 0.502 ± 0.067 | 0.487 ± 0.027 | 0.751 ± 0.037 | -0.032 ± 0.075 |
| FlakyLens focal | raw | ReproFlake → FlakeBench | 0.520 ± 0.017 | 0.603 ± 0.072 | 0.717 ± 0.016 | 0.795 ± 0.004 | 0.134 ± 0.065 |
| FlakyLens focal | raw | FlakeBench in-dataset | 0.700 ± 0.047 | 0.772 ± 0.046 | 0.775 ± 0.024 | 0.814 ± 0.007 | 0.410 ± 0.084 |
| FlakyLens focal | BCTS | ReproFlake → FlakeBench | 0.315 ± 0.021 | 0.523 ± 0.045 | 0.564 ± 0.063 | 0.733 ± 0.030 | -0.270 ± 0.029 |
| FlakyLens focal | BCTS | FlakeBench in-dataset | 0.619 ± 0.094 | 0.671 ± 0.156 | 0.705 ± 0.075 | 0.631 ± 0.097 | 0.188 ± 0.143 |
| Clef (hosted, zero-shot) | raw | FlakeBench in-dataset | 0.800 | 0.831 | 0.900 | 0.810 | 0.556 |
| Clef (hosted, zero-shot) | BCTS | FlakeBench in-dataset | 0.762 | 0.733 | 0.775 | 0.692 | 0.386 |
| Clef-flash (hosted, zero-shot) | raw | FlakeBench in-dataset | 0.800 | 0.788 | 0.907 | 0.803 | 0.523 |
| Clef-flash (hosted, zero-shot) | BCTS | FlakeBench in-dataset | 0.734 | 0.673 | 0.846 | 0.754 | 0.382 |
| Jev (hosted, zero-shot) | raw | FlakeBench in-dataset | 0.806 | 0.866 | 0.889 | 0.888 | 0.615 |
| Jev (hosted, zero-shot) | BCTS | FlakeBench in-dataset | 0.815 | 0.748 | 0.840 | 0.790 | 0.523 |

AUPRC base rates (ID / OD / TD): 0.194 / 0.437 / 0.369.

- Kev-4B, BCTS on ReproFlake validation (transfer), tests per fold (ID/OD/TD): fold 1: 139 (108/25/6); fold 2: 126 (101/8/17); fold 3: 135 (105/18/12); fold 4: 139 (98/22/19).
- Kev-4B, BCTS on FlakeBench validation (in-dataset), tests per fold (ID/OD/TD): fold 1: 29 (7/2/20); fold 2: 20 (4/0/16); fold 3: 24 (7/6/11); fold 4: 28 (6/0/22). **Degenerate fits:** fold 2 seed 42 (T 0.13, max |bias| 34.4), fold 2 seed 43 (T 0.10, max |bias| 29.9), fold 2 seed 44 (T 0.10, max |bias| 49.1).
- CodeBERT CE, BCTS on ReproFlake validation (transfer), tests per fold (ID/OD/TD): fold 1: 139 (108/25/6); fold 2: 126 (101/8/17); fold 3: 135 (105/18/12); fold 4: 139 (98/22/19).
- CodeBERT CE, BCTS on FlakeBench validation (in-dataset), tests per fold (ID/OD/TD): fold 1: 29 (7/2/20); fold 2: 20 (4/0/16); fold 3: 24 (7/6/11); fold 4: 28 (6/0/22). **Degenerate fits:** fold 1 seed 42 (T 0.15, max |bias| 3.4), fold 1 seed 44 (T 0.18, max |bias| 2.8), fold 2 seed 42 (T 0.00, max |bias| 830.5), fold 2 seed 43 (T 0.22, max |bias| 1.8), fold 2 seed 44 (T 0.00, max |bias| 378.7), fold 3 seed 42 (T 0.17, max |bias| 10.4), fold 3 seed 44 (T 0.25, max |bias| 3.6).
- CE-only Laya-512, BCTS on ReproFlake validation (transfer), tests per fold (ID/OD/TD): fold 1: 139 (108/25/6); fold 2: 126 (101/8/17); fold 3: 135 (105/18/12); fold 4: 139 (98/22/19).
- CE-only Laya-512, BCTS on FlakeBench validation (in-dataset), tests per fold (ID/OD/TD): fold 1: 29 (7/2/20); fold 2: 20 (4/0/16); fold 3: 24 (7/6/11); fold 4: 28 (6/0/22). **Degenerate fits:** fold 1 seed 44 (T 0.03, max |bias| 1.6), fold 2 seed 43 (T 0.09, max |bias| 11.8), fold 2 seed 44 (T 0.04, max |bias| 2.1).
- RLCD Laya-512, BCTS on ReproFlake validation (transfer), tests per fold (ID/OD/TD): fold 1: 139 (108/25/6); fold 2: 126 (101/8/17); fold 3: 135 (105/18/12); fold 4: 139 (98/22/19).
- RLCD Laya-512, BCTS on FlakeBench validation (in-dataset), tests per fold (ID/OD/TD): fold 1: 29 (7/2/20); fold 2: 20 (4/0/16); fold 3: 24 (7/6/11); fold 4: 28 (6/0/22). **Degenerate fits:** fold 1 seed 44 (T 0.25, max |bias| 2.3), fold 2 seed 43 (T 0.25, max |bias| 4.2), fold 3 seed 44 (T 0.15, max |bias| 15.8).
- FlakyLens focal, BCTS on ReproFlake validation (transfer), tests per fold (ID/OD/TD): fold 1: 139 (108/25/6); fold 2: 126 (101/8/17); fold 3: 135 (105/18/12); fold 4: 139 (98/22/19). **Degenerate fits:** fold 2 seed 43 (T 0.13, max |bias| 6.2), fold 2 seed 44 (T 0.13, max |bias| 9.4).
- FlakyLens focal, BCTS on FlakeBench validation (in-dataset), tests per fold (ID/OD/TD): fold 1: 29 (7/2/20); fold 2: 20 (4/0/16); fold 3: 24 (7/6/11); fold 4: 28 (6/0/22). **Degenerate fits:** fold 2 seed 42 (T 0.05, max |bias| 47.4), fold 2 seed 43 (T 0.02, max |bias| 110.9).

| Model | Calibration | Transfer − in-dataset | Transfer − floor | In-dataset − floor |
|---|---|---|---|---|
| Kev-4B | raw | -0.307 (2/3 below) | +0.182 (3/3 above) | +0.488 (3/3 above) |
| Kev-4B | BCTS | -0.168 (3/3 below) | +0.249 (3/3 above) | +0.417 (3/3 above) |
| CodeBERT CE | raw | -0.287 (3/3 below) | -0.169 (3/3 below) | +0.118 (1/3 above) |
| CodeBERT CE | BCTS | -0.168 (2/3 below) | -0.079 (1/3 below) | +0.089 (1/3 above) |
| CE-only Laya-512 | raw | -0.343 (3/3 below) | -0.085 (1/3 below) | +0.258 (2/3 above) |
| CE-only Laya-512 | BCTS | -0.197 (2/3 below) | -0.019 (0/3) | +0.178 (2/3 above) |
| RLCD Laya-512 | raw | -0.359 (3/3 below) | -0.112 (2/3 below) | +0.247 (3/3 above) |
| RLCD Laya-512 | BCTS | -0.154 (2/3 below) | -0.073 (1/3 below) | +0.081 (1/3 above) |
| FlakyLens focal | raw | -0.181 (3/3 below) | +0.214 (2/3 above) | +0.394 (3/3 above) |
| FlakyLens focal | BCTS | -0.304 (3/3 below) | +0.009 (0/3) | +0.312 (3/3 above) |
| Clef (hosted) | raw | — | — | +0.494 [+0.390, +0.574] * |
| Clef (hosted) | BCTS | — | — | +0.456 [+0.385, +0.544] * |
| Clef-flash (hosted) | raw | — | — | +0.494 [+0.404, +0.590] * |
| Clef-flash (hosted) | BCTS | — | — | +0.428 [+0.345, +0.550] * |
| Jev (hosted) | raw | — | — | +0.500 [+0.405, +0.567] * |
| Jev (hosted) | BCTS | — | — | +0.509 [+0.437, +0.574] * |

Trained models: mean difference over seeds, with the seeds (of 3) whose 95% interval excludes zero. Hosted: one run, 95% interval; * excludes zero.
