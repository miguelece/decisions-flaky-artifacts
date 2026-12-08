| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce / raw | 0.080 | 0.000 | 0.0297 | -0.0296 | -0.021 | 0.0000 | -0.004 [-0.019, 0.049] | -0.059 [-0.167, 0.026] |
| codebert_ce / ts | 0.080 | 0.000 | 0.0074 | -0.0059 | 0.016 | 0.0004 |  |  |
| codebert_ce / platt | 0.080 | -0.004 | 0.0176 | 0.0001 | -0.035 | 0.0011 |  |  |
| codebert_ce / platt_em | 0.080 | -0.006 | 0.0584 | 0.0584 | -0.355 | 0.0015 |  |  |
| codebert_ce / known_prior | 0.080 | 0.000 | 0.0298 | -0.0297 | -0.021 | 0.0000 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |
