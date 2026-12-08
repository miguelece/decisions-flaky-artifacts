| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_focal_flakebench / raw | 0.101 | -0.007 | 0.1946 | 0.1946 | -1.130 | 0.0010 | 0.016 [-0.006, 0.116] | -0.038 [-0.146, 0.079] |
| codebert_focal_flakebench / ts | 0.101 | -0.007 | 0.0152 | -0.0088 | -0.007 | 0.0013 |  |  |
| codebert_focal_flakebench / platt | 0.101 | 0.085 | 0.0260 | -0.0008 | -0.166 | 0.0021 |  |  |
| codebert_focal_flakebench / platt_em | 0.101 | 0.070 | 0.0266 | 0.0101 | -0.219 | 0.0022 |  |  |
| codebert_focal_flakebench / known_prior | 0.101 | 0.000 | 0.0234 | -0.0234 | -0.011 | 0.0000 |  |  |
| length (T3) | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary (T3) | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |
