| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_focal_idoft_xfb / raw | 0.942 | 0.135 | 0.4939 | -0.4939 | -1.939 | 0.0095 | 0.047 [0.024, 0.080] | 0.046 [0.017, 0.085] |
| codebert_focal_idoft_xfb / ts | 0.942 | 0.135 | 0.3582 | -0.3582 | -1.055 | 0.0000 |  |  |
| codebert_focal_idoft_xfb / platt | 0.942 | 0.055 | 0.0293 | -0.0008 | 0.072 | 0.0104 |  |  |
| codebert_focal_idoft_xfb / platt_em | 0.942 | 0.216 | 0.3087 | -0.3087 | -0.761 | 0.0101 |  |  |
| codebert_focal_idoft_xfb / known_prior | 0.942 | 0.095 | 0.1033 | -0.1033 | -0.012 | 0.0092 |  |  |
| length | 0.896 | 0.000 | 0.0338 | -0.0301 | 0.002 | 0.0019 | | |
| length+boundary | 0.897 | 0.000 | 0.0281 | -0.0220 | 0.015 | 0.0030 | | |
