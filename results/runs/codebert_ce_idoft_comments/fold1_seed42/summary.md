| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_idoft_comments / raw | 0.956 | 0.081 | 0.0855 | 0.0855 | 0.015 | 0.0082 | 0.060 [0.034, 0.097] | 0.059 [0.030, 0.100] |
| codebert_ce_idoft_comments / ts | 0.956 | 0.081 | 0.0294 | 0.0025 | 0.095 | 0.0122 |  |  |
| codebert_ce_idoft_comments / platt | 0.956 | 0.081 | 0.0280 | 0.0098 | 0.087 | 0.0106 |  |  |
| codebert_ce_idoft_comments / platt_em | 0.956 | 0.250 | 0.3293 | -0.3292 | -0.784 | 0.0156 |  |  |
| codebert_ce_idoft_comments / known_prior | 0.956 | 0.081 | 0.0934 | 0.0934 | -0.000 | 0.0085 |  |  |
| length | 0.896 | 0.000 | 0.0338 | -0.0301 | 0.002 | 0.0019 | | |
| length+boundary | 0.897 | 0.000 | 0.0281 | -0.0220 | 0.015 | 0.0030 | | |
