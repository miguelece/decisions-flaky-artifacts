| Model | Tests | n (flaky) | AUPRC stripped / kept | Difference kept − stripped [95% CI] | Brier skill (Platt) stripped / kept | Difference [95% CI] |
|---|---|---|---|---|---|---|
| codebert_ce | all | 3693 (3128) | 0.915 / 0.926 | +0.012 [-0.003, +0.025] | 0.077 / 0.094 | +0.018 [-0.025, +0.052] |
| codebert_ce | javadoc | 325 (303) | 0.984 / 0.980 | -0.004 [-0.020, +0.007] | 0.097 / 0.098 | +0.002 [-0.068, +0.117] |
| laya512_rlcd_advnone | all | 3693 (3128) | 0.912 / 0.920 | +0.008 [-0.012, +0.027] | 0.112 / 0.088 | -0.023 [-0.099, +0.038] |
| laya512_rlcd_advnone | javadoc | 325 (303) | 0.981 / 0.983 | +0.002 [-0.006, +0.013] | 0.146 / 0.091 | -0.055 [-0.233, +0.047] |

Javadoc tests on the folds: 325 (303 flaky, 22 non-flaky). Javadoc mentioning flakiness (none): 0 tests, 0 flaky.
A test of IDoFT's leading Javadoc only; IDoFT's code has no other comments. FlakeBench is a confound only: no flaky FlakeBench test has a comment.
