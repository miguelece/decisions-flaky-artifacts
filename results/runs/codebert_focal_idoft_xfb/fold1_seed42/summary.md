| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_focal_idoft_xfb / raw | 0.959 | 0.287 | 0.2196 | -0.2186 | -0.275 | 0.0180 | 0.064 [0.038, 0.103] | 0.063 [0.035, 0.105] |
| codebert_focal_idoft_xfb / ts | 0.959 | 0.287 | 0.1835 | -0.1834 | -0.200 | 0.0174 |  |  |
| codebert_focal_idoft_xfb / platt | 0.959 | 0.000 | 0.0574 | 0.0196 | 0.025 | 0.0097 |  |  |
| codebert_focal_idoft_xfb / platt_em | 0.959 | 0.000 | 0.8565 | -0.8565 | -6.028 | 0.0000 |  |  |
| codebert_focal_idoft_xfb / known_prior | 0.959 | 0.081 | 0.0513 | 0.0414 | 0.099 | 0.0151 |  |  |
| length | 0.896 | 0.000 | 0.0338 | -0.0301 | 0.002 | 0.0019 | | |
| length+boundary | 0.897 | 0.000 | 0.0281 | -0.0220 | 0.015 | 0.0030 | | |
