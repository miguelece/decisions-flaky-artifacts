| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_saved / raw | 0.105 | 0.000 | 0.0286 | -0.0286 | -0.015 | 0.0000 | 0.020 [-0.007, 0.084] | -0.035 [-0.159, 0.060] |
| codebert_ce_saved / ts | 0.105 | 0.000 | 0.0085 | -0.0085 | 0.023 | 0.0006 |  |  |
| codebert_ce_saved / platt | 0.105 | 0.000 | 0.0089 | -0.0074 | 0.034 | 0.0011 |  |  |
| codebert_ce_saved / platt_em | 0.105 | 0.000 | 0.0339 | -0.0339 | -0.035 | 0.0000 |  |  |
| codebert_ce_saved / known_prior | 0.105 | 0.000 | 0.0287 | -0.0287 | -0.015 | 0.0000 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |
