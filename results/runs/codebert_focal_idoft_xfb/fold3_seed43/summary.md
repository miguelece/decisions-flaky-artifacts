| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_focal_idoft_xfb / raw | 0.953 | 0.202 | 0.4408 | -0.4408 | -1.436 | 0.0204 | 0.086 [0.035, 0.134] | 0.097 [0.039, 0.157] |
| codebert_focal_idoft_xfb / ts | 0.953 | 0.202 | 0.3542 | -0.3542 | -1.007 | 0.0000 |  |  |
| codebert_focal_idoft_xfb / platt | 0.953 | 0.157 | 0.0124 | -0.0018 | 0.153 | 0.0193 |  |  |
| codebert_focal_idoft_xfb / platt_em | 0.953 | 0.094 | 0.0308 | 0.0217 | 0.148 | 0.0199 |  |  |
| codebert_focal_idoft_xfb / known_prior | 0.953 | 0.084 | 0.0794 | -0.0774 | 0.098 | 0.0197 |  |  |
| length | 0.867 | 0.000 | 0.0207 | -0.0076 | -0.011 | 0.0009 | | |
| length+boundary | 0.856 | 0.000 | 0.0453 | -0.0029 | -0.053 | 0.0014 | | |
