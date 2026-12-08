| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_focal_flakebench / raw | 0.164 | -0.004 | 0.2375 | 0.2375 | -1.854 | 0.0023 | 0.063 [-0.011, 0.228] | -0.059 [-0.239, 0.177] |
| codebert_focal_flakebench / ts | 0.164 | -0.004 | 0.0202 | 0.0095 | 0.042 | 0.0027 |  |  |
| codebert_focal_flakebench / platt | 0.164 | 0.000 | 0.0103 | -0.0057 | 0.047 | 0.0019 |  |  |
| codebert_focal_flakebench / platt_em | 0.164 | 0.000 | 0.0295 | -0.0295 | -0.020 | 0.0000 |  |  |
| codebert_focal_flakebench / known_prior | 0.164 | 0.000 | 0.0195 | -0.0195 | 0.002 | 0.0000 |  |  |
| length (T3) | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary (T3) | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |
