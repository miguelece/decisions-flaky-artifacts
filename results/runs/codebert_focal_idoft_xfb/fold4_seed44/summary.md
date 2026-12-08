| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_focal_idoft_xfb / raw | 0.880 | 0.078 | 0.3306 | -0.3306 | -0.798 | 0.0062 | -0.016 [-0.070, 0.057] | -0.014 [-0.062, 0.039] |
| codebert_focal_idoft_xfb / ts | 0.880 | 0.078 | 0.3259 | -0.3251 | -0.704 | 0.0043 |  |  |
| codebert_focal_idoft_xfb / platt | 0.880 | 0.124 | 0.0946 | 0.0604 | -0.032 | 0.0060 |  |  |
| codebert_focal_idoft_xfb / platt_em | 0.880 | 0.000 | 0.1780 | 0.1780 | -0.217 | 0.0000 |  |  |
| codebert_focal_idoft_xfb / known_prior | 0.880 | 0.162 | 0.0632 | -0.0300 | -0.014 | 0.0055 |  |  |
| length | 0.896 | 0.000 | 0.0543 | 0.0389 | 0.001 | 0.0040 | | |
| length+boundary | 0.894 | 0.000 | 0.0507 | 0.0432 | -0.002 | 0.0018 | | |
