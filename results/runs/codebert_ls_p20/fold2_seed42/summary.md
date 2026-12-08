| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ls_p20 / raw | 0.051 | 0.044 | 0.0336 | 0.0336 | -0.475 | 0.0003 | -0.034 [-0.067, 0.078] | -0.088 [-0.171, -0.002] |
| codebert_ls_p20 / ts | 0.051 | 0.044 | 0.0295 | 0.0116 | -0.503 | 0.0004 |  |  |
| codebert_ls_p20 / platt | 0.051 | 0.030 | 0.0262 | 0.0069 | -0.354 | 0.0003 |  |  |
| codebert_ls_p20 / platt_em | 0.051 | 0.041 | 0.0672 | 0.0672 | -0.581 | 0.0005 |  |  |
| codebert_ls_p20 / known_prior | 0.051 | 0.044 | 0.0326 | 0.0326 | -0.472 | 0.0003 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |
