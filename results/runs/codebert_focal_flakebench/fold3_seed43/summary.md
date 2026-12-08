| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_focal_flakebench / raw | 0.254 | 0.258 | 0.1650 | 0.1650 | -0.795 | 0.0044 | 0.153 [0.048, 0.257] | 0.031 [-0.156, 0.169] |
| codebert_focal_flakebench / ts | 0.254 | 0.258 | 0.0159 | 0.0154 | 0.059 | 0.0051 |  |  |
| codebert_focal_flakebench / platt | 0.254 | 0.000 | 0.0087 | -0.0022 | 0.107 | 0.0037 |  |  |
| codebert_focal_flakebench / platt_em | 0.254 | 0.313 | 0.0645 | 0.0641 | -0.049 | 0.0046 |  |  |
| codebert_focal_flakebench / known_prior | 0.254 | 0.000 | 0.0237 | -0.0237 | 0.006 | 0.0000 |  |  |
| length (T3) | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary (T3) | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |
