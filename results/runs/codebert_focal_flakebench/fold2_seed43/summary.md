| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_focal_flakebench / raw | 0.088 | 0.010 | 0.1479 | 0.1479 | -0.835 | 0.0016 | 0.003 [-0.011, 0.065] | -0.051 [-0.158, 0.039] |
| codebert_focal_flakebench / ts | 0.088 | 0.010 | 0.0329 | 0.0174 | -0.267 | 0.0017 |  |  |
| codebert_focal_flakebench / platt | 0.088 | 0.000 | 0.0126 | -0.0064 | 0.011 | 0.0010 |  |  |
| codebert_focal_flakebench / platt_em | 0.088 | 0.000 | 0.0309 | -0.0309 | -0.024 | 0.0000 |  |  |
| codebert_focal_flakebench / known_prior | 0.088 | 0.000 | 0.0252 | -0.0252 | -0.009 | 0.0000 |  |  |
| length (T3) | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary (T3) | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |
