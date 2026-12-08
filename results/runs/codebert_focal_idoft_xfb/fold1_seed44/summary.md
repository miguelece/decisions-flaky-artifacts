| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_focal_idoft_xfb / raw | 0.952 | 0.221 | 0.2681 | -0.2681 | -0.495 | 0.0136 | 0.056 [0.029, 0.098] | 0.055 [0.025, 0.100] |
| codebert_focal_idoft_xfb / ts | 0.952 | 0.221 | 0.1775 | -0.1775 | -0.308 | 0.0153 |  |  |
| codebert_focal_idoft_xfb / platt | 0.952 | 0.000 | 0.0323 | 0.0103 | 0.075 | 0.0098 |  |  |
| codebert_focal_idoft_xfb / platt_em | 0.952 | 0.000 | 0.5047 | -0.5047 | -1.996 | 0.0131 |  |  |
| codebert_focal_idoft_xfb / known_prior | 0.952 | 0.000 | 0.0438 | 0.0265 | 0.077 | 0.0111 |  |  |
| length | 0.896 | 0.000 | 0.0338 | -0.0301 | 0.002 | 0.0019 | | |
| length+boundary | 0.897 | 0.000 | 0.0281 | -0.0220 | 0.015 | 0.0030 | | |
