| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_focal_idoft_xfb / raw | 0.924 | 0.233 | 0.2802 | -0.2802 | -0.531 | 0.0165 | 0.028 [0.001, 0.063] | 0.030 [-0.002, 0.068] |
| codebert_focal_idoft_xfb / ts | 0.924 | 0.233 | 0.2986 | -0.2986 | -0.525 | 0.0144 |  |  |
| codebert_focal_idoft_xfb / platt | 0.924 | 0.172 | 0.1061 | 0.0883 | 0.002 | 0.0123 |  |  |
| codebert_focal_idoft_xfb / platt_em | 0.924 | 0.000 | 0.1780 | 0.1780 | -0.217 | 0.0000 |  |  |
| codebert_focal_idoft_xfb / known_prior | 0.924 | 0.182 | 0.0576 | -0.0187 | 0.052 | 0.0167 |  |  |
| length | 0.896 | 0.000 | 0.0543 | 0.0389 | 0.001 | 0.0040 | | |
| length+boundary | 0.894 | 0.000 | 0.0507 | 0.0432 | -0.002 | 0.0018 | | |
