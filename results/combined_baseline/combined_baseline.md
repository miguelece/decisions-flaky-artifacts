# C1: does a model add anything beyond the surface features?

`python scripts/combined_baseline.py`, run as pre-registered in `results/combined_baseline/PREREG.md` (signed on 2026-11-10). FlakeBench detection, four frozen test folds. Both regressions are fitted on each fold's validation tests with the published surface baseline's settings: the refitted baseline on 4 length features and 6 surface features of the test code (how the snippet begins and ends), the combined model on the same plus one model's raw score as a log-odds. Difference = combined minus refitted baseline, fold-averaged AUPRC.

Intervals: the published 1,000 project resamples, with both regressions refitted in every resample (each validation test counted as often as its project is drawn); fine-tuned rows add seeds 42-44 drawn with replacement (two-level interval of the seed mean) and report each seed's own interval (k/3). Holm over the six rows. A gain needs the interval above zero, 3/3 for fine-tuned rows, Holm p < 0.05 and |difference| > 0.03; level rows get a TOST (equivalent when the 90% interval lies inside +-0.03). Stability: 10,000 resamples as ten replicates of 1,000.

## Verdict

Adding Kev-4B (binary head)'s score to the surface-feature regression raises fold-averaged AUPRC by +0.041 [+0.011, +0.089] (3/3 seeds): the model carries signal the surface features lack.

## Primary

| Model | Refitted baseline | Combined | Difference [95% CI] | k/3 above / below | Holm p | Verdict | Level because | TOST 90% interval | Stable at 10,000 |
|---|---|---|---|---|---|---|---|---|---|
| Kev-4B (binary head) | 0.126 | 0.167 | +0.041 [+0.011, +0.089] | 3 / 0 | 0.030 | gain |  |  | yes |
| Kev-4B (six-way head) | 0.126 | 0.173 | +0.047 [+0.022, +0.100] | 3 / 0 | 0.030 | gain |  |  | yes |
| CodeBERT CE | 0.126 | 0.156 | +0.030 [-0.002, +0.070] | 1 / 0 | 0.066 | level, inconclusive | 95% interval includes zero, 1/3 seeds, Holm | [+0.002, +0.064] | yes |
| Jev | 0.126 | 0.181 | +0.055 [+0.022, +0.104] | single interval | 0.030 | gain |  |  | yes |
| Clef | 0.126 | 0.185 | +0.059 [+0.025, +0.108] | single interval | 0.024 | gain |  |  | yes |
| Clef-flash | 0.126 | 0.170 | +0.044 [+0.017, +0.091] | single interval | 0.030 | gain |  |  | yes |

Dropped resamples (a fold's weighted validation tests one class only): 0.

## Sensitivity: the 126 tests IDoFT labels flaky counted as flaky (A25); never decides the verdict

| Model | Refitted baseline | Combined | Difference [95% CI] | k/3 above / below | Holm p | Verdict | Level because | TOST 90% interval | Stable at 10,000 |
|---|---|---|---|---|---|---|---|---|---|
| Kev-4B (binary head) | 0.138 | 0.166 | +0.028 [+0.001, +0.073] | 2 / 0 | 0.092 | level, inconclusive | 2/3 seeds, Holm, below 0.03 | [+0.007, +0.065] | yes |
| Kev-4B (six-way head) | 0.138 | 0.183 | +0.045 [+0.021, +0.092] | 3 / 0 | 0.012 | gain |  |  | yes |
| CodeBERT CE | 0.138 | 0.154 | +0.017 [-0.009, +0.052] | 0 / 0 | 0.214 | level, inconclusive | 95% interval includes zero, 0/3 seeds, Holm, below 0.03 | [-0.005, +0.043] | yes |
| Jev | 0.138 | 0.179 | +0.041 [+0.018, +0.089] | single interval | 0.012 | gain |  |  | yes |
| Clef | 0.138 | 0.182 | +0.044 [+0.016, +0.091] | single interval | 0.016 | gain |  |  | yes |
| Clef-flash | 0.138 | 0.172 | +0.035 [+0.011, +0.081] | single interval | 0.018 | gain |  |  | yes |

Dropped resamples (a fold's weighted validation tests one class only): 0.

## Reference and notes

- Surface baseline as published (fitted on each fold's training tests): fold-averaged AUPRC 0.146. Refitted on validation tests only: 0.126.
- Per-seed differences (fine-tuned rows): Kev-4B (binary head) 42 +0.050 [+0.015, +0.100], 43 +0.032 [+0.006, +0.079], 44 +0.040 [+0.010, +0.088]; Kev-4B (six-way head) 42 +0.045 [+0.019, +0.091], 43 +0.049 [+0.020, +0.101], 44 +0.048 [+0.020, +0.111]; CodeBERT CE 42 +0.028 [-0.001, +0.046], 43 +0.037 [+0.001, +0.089], 44 +0.026 [-0.010, +0.087].
- Jev has one run on FlakeBench, so its interval has no run-to-run term (as in A13).
- Validation tests per fold: fold 1 1,226 (41 flaky, 14 projects); fold 2 1,205 (35 flaky, 14 projects); fold 3 1,167 (32 flaky, 14 projects); fold 4 1,247 (40 flaky, 13 projects).
- Checks passed: A9 values and log-odds ranking, training refit, unit weights, project draws, threshold = A23 SESOI fb_auprc.
- Runtime 5.4 min on 8 processes.
