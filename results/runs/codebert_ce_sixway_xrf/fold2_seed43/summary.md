| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_sixway_xrf / raw | 0.081 | 0.074 | 0.0490 | -0.0073 | -0.486 | 0.0005 | -0.003 [-0.022, 0.084] | -0.058 [-0.149, 0.029] |
| codebert_ce_sixway_xrf / ts | 0.083 | 0.083 | 0.0342 | 0.0134 | -0.455 | 0.0006 |  |  |
| codebert_ce_sixway_xrf / bcts | 0.089 | 0.080 | 0.0318 | 0.0093 | -0.367 | 0.0006 |  |  |
| codebert_ce_sixway_xrf / bcts_em | 0.079 | 0.084 | 0.0497 | 0.0467 | -0.619 | 0.0009 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.184 | 0.973 | 0.129 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.184 | 0.973 | 0.129 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.184 | 0.974 | 0.129 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.188 | 0.970 | 0.160 | 0.000 | 0.000 | 0.000 | 0.000 |
