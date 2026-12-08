| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ls / raw | 0.119 | 0.000 | 0.0179 | 0.0128 | 0.015 | 0.0006 | 0.027 [-0.059, 0.180] | -0.030 [-0.151, 0.110] |
| codebert_ls / ts | 0.119 | 0.000 | 0.0066 | -0.0064 | 0.015 | 0.0003 |  |  |
| codebert_ls / platt | 0.119 | 0.000 | 0.0088 | -0.0083 | 0.022 | 0.0007 |  |  |
| codebert_ls / platt_em | 0.119 | 0.000 | 0.0329 | -0.0329 | -0.034 | 0.0000 |  |  |
| codebert_ls / known_prior | 0.119 | 0.000 | 0.0158 | 0.0110 | 0.016 | 0.0005 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |
