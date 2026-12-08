| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ls / raw | 0.127 | 0.115 | 0.0227 | 0.0182 | 0.018 | 0.0020 | 0.034 [-0.069, 0.182] | -0.023 [-0.164, 0.111] |
| codebert_ls / ts | 0.127 | 0.115 | 0.0095 | -0.0043 | 0.026 | 0.0019 |  |  |
| codebert_ls / platt | 0.127 | 0.119 | 0.0096 | -0.0059 | 0.033 | 0.0016 |  |  |
| codebert_ls / platt_em | 0.127 | 0.000 | 0.0329 | -0.0329 | -0.034 | 0.0000 |  |  |
| codebert_ls / known_prior | 0.127 | 0.115 | 0.0206 | 0.0162 | 0.021 | 0.0019 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |
