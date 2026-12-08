| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_focal_flakebench / raw | 0.130 | 0.180 | 0.1347 | 0.1347 | -1.309 | 0.0014 | 0.037 [-0.059, 0.190] | -0.020 [-0.150, 0.119] |
| codebert_focal_flakebench / ts | 0.130 | 0.180 | 0.1710 | 0.1710 | -1.504 | 0.0014 |  |  |
| codebert_focal_flakebench / platt | 0.130 | 0.000 | 0.0142 | -0.0107 | 0.029 | 0.0011 |  |  |
| codebert_focal_flakebench / platt_em | 0.130 | 0.000 | 0.0329 | -0.0329 | -0.034 | 0.0000 |  |  |
| codebert_focal_flakebench / known_prior | 0.130 | 0.144 | 0.0348 | -0.0053 | -0.201 | 0.0021 |  |  |
| length (T3) | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary (T3) | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |
