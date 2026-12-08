| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ls / raw | 0.230 | 0.000 | 0.0353 | 0.0171 | 0.044 | 0.0027 | 0.129 [0.033, 0.227] | 0.007 [-0.166, 0.132] |
| codebert_ls / ts | 0.231 | 0.000 | 0.0089 | -0.0042 | 0.042 | 0.0028 |  |  |
| codebert_ls / platt | 0.230 | 0.091 | 0.0122 | 0.0046 | 0.107 | 0.0048 |  |  |
| codebert_ls / platt_em | 0.230 | 0.273 | 0.2166 | 0.2165 | -1.727 | 0.0043 |  |  |
| codebert_ls / known_prior | 0.230 | 0.000 | 0.0310 | 0.0129 | 0.045 | 0.0025 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |
