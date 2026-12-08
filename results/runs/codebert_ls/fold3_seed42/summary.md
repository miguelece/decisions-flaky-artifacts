| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ls / raw | 0.119 | 0.000 | 0.0266 | 0.0198 | 0.004 | 0.0006 | 0.018 [-0.029, 0.072] | -0.105 [-0.252, 0.013] |
| codebert_ls / ts | 0.119 | 0.000 | 0.0061 | -0.0061 | 0.010 | 0.0000 |  |  |
| codebert_ls / platt | 0.119 | 0.000 | 0.0058 | -0.0056 | 0.041 | 0.0013 |  |  |
| codebert_ls / platt_em | 0.119 | 0.000 | 0.0264 | -0.0264 | -0.008 | 0.0000 |  |  |
| codebert_ls / known_prior | 0.119 | 0.000 | 0.0170 | 0.0154 | 0.007 | 0.0001 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |
