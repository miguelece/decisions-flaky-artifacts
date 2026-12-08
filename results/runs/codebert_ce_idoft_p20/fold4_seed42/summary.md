| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_idoft_p20 / raw | 0.922 | 0.191 | 0.1542 | 0.0729 | -0.116 | 0.0127 | 0.026 [-0.004, 0.068] | 0.028 [0.002, 0.056] |
| codebert_ce_idoft_p20 / ts | 0.922 | 0.191 | 0.1081 | 0.0373 | -0.009 | 0.0186 |  |  |
| codebert_ce_idoft_p20 / platt | 0.922 | 0.248 | 0.1048 | 0.0746 | 0.019 | 0.0192 |  |  |
| codebert_ce_idoft_p20 / platt_em | 0.922 | 0.000 | 0.1572 | 0.1572 | -0.117 | 0.0090 |  |  |
| codebert_ce_idoft_p20 / known_prior | 0.922 | 0.180 | 0.1535 | 0.0630 | -0.129 | 0.0146 |  |  |
| length | 0.896 | 0.000 | 0.0543 | 0.0389 | 0.001 | 0.0040 | | |
| length+boundary | 0.894 | 0.000 | 0.0507 | 0.0432 | -0.002 | 0.0018 | | |
