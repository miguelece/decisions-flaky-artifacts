| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_focal_idoft_xfb / raw | 0.883 | 0.067 | 0.3802 | -0.3802 | -1.023 | 0.0089 | -0.012 [-0.057, 0.052] | -0.010 [-0.049, 0.034] |
| codebert_focal_idoft_xfb / ts | 0.883 | 0.067 | 0.3220 | -0.3220 | -0.708 | 0.0000 |  |  |
| codebert_focal_idoft_xfb / platt | 0.883 | 0.137 | 0.0829 | 0.0580 | -0.006 | 0.0053 |  |  |
| codebert_focal_idoft_xfb / platt_em | 0.883 | 0.000 | 0.1780 | 0.1780 | -0.217 | 0.0000 |  |  |
| codebert_focal_idoft_xfb / known_prior | 0.883 | 0.140 | 0.0728 | -0.0645 | -0.031 | 0.0065 |  |  |
| length | 0.896 | 0.000 | 0.0543 | 0.0389 | 0.001 | 0.0040 | | |
| length+boundary | 0.894 | 0.000 | 0.0507 | 0.0432 | -0.002 | 0.0018 | | |
