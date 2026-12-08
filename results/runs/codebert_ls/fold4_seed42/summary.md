| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ls / raw | 0.115 | 0.000 | 0.0281 | 0.0199 | 0.016 | 0.0014 | 0.022 [-0.070, 0.200] | -0.035 [-0.159, 0.137] |
| codebert_ls / ts | 0.115 | 0.000 | 0.0065 | -0.0057 | 0.023 | 0.0007 |  |  |
| codebert_ls / platt | 0.115 | 0.000 | 0.0068 | -0.0057 | 0.024 | 0.0010 |  |  |
| codebert_ls / platt_em | 0.115 | 0.000 | 0.0329 | -0.0329 | -0.034 | 0.0000 |  |  |
| codebert_ls / known_prior | 0.115 | 0.000 | 0.0259 | 0.0178 | 0.018 | 0.0014 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |
