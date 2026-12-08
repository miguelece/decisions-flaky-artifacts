| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_focal_idoft_xfb / raw | 0.952 | 0.336 | 0.3000 | -0.3000 | -0.629 | 0.0199 | 0.084 [0.034, 0.135] | 0.096 [0.038, 0.154] |
| codebert_focal_idoft_xfb / ts | 0.952 | 0.336 | 0.2971 | -0.2970 | -0.628 | 0.0205 |  |  |
| codebert_focal_idoft_xfb / platt | 0.952 | 0.176 | 0.0286 | -0.0140 | 0.150 | 0.0202 |  |  |
| codebert_focal_idoft_xfb / platt_em | 0.952 | 0.336 | 0.0506 | -0.0506 | 0.123 | 0.0201 |  |  |
| codebert_focal_idoft_xfb / known_prior | 0.952 | 0.145 | 0.0300 | -0.0114 | 0.152 | 0.0205 |  |  |
| length | 0.867 | 0.000 | 0.0207 | -0.0076 | -0.011 | 0.0009 | | |
| length+boundary | 0.856 | 0.000 | 0.0453 | -0.0029 | -0.053 | 0.0014 | | |
