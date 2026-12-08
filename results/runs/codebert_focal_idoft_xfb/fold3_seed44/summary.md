| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_focal_idoft_xfb / raw | 0.948 | 0.323 | 0.3534 | -0.3534 | -0.854 | 0.0223 | 0.081 [0.029, 0.132] | 0.092 [0.033, 0.150] |
| codebert_focal_idoft_xfb / ts | 0.948 | 0.323 | 0.3570 | -0.3566 | -0.881 | 0.0218 |  |  |
| codebert_focal_idoft_xfb / platt | 0.948 | 0.184 | 0.0365 | 0.0008 | 0.160 | 0.0223 |  |  |
| codebert_focal_idoft_xfb / platt_em | 0.948 | 0.084 | 0.0450 | 0.0428 | 0.131 | 0.0218 |  |  |
| codebert_focal_idoft_xfb / known_prior | 0.948 | 0.171 | 0.0518 | -0.0305 | 0.153 | 0.0222 |  |  |
| length | 0.867 | 0.000 | 0.0207 | -0.0076 | -0.011 | 0.0009 | | |
| length+boundary | 0.856 | 0.000 | 0.0453 | -0.0029 | -0.053 | 0.0014 | | |
