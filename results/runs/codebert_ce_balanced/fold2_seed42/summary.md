| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_balanced / raw | 0.163 | 0.233 | 0.0850 | 0.0850 | -0.637 | 0.0037 | 0.079 [-0.024, 0.228] | 0.024 [-0.172, 0.209] |
| codebert_ce_balanced / ts | 0.163 | 0.233 | 0.0772 | 0.0772 | -0.621 | 0.0041 |  |  |
| codebert_ce_balanced / platt | 0.163 | 0.000 | 0.0106 | -0.0100 | 0.062 | 0.0024 |  |  |
| codebert_ce_balanced / platt_em | 0.163 | 0.000 | 0.0339 | -0.0339 | -0.035 | 0.0000 |  |  |
| codebert_ce_balanced / known_prior | 0.163 | -0.004 | 0.0251 | -0.0231 | 0.046 | 0.0032 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |
