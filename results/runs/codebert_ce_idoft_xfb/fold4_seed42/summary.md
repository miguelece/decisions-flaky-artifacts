| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_idoft_xfb / raw | 0.918 | 0.241 | 0.1318 | 0.0577 | -0.040 | 0.0177 | 0.022 [-0.010, 0.064] | 0.024 [-0.002, 0.052] |
| codebert_ce_idoft_xfb / ts | 0.918 | 0.241 | 0.0965 | 0.0265 | 0.034 | 0.0188 |  |  |
| codebert_ce_idoft_xfb / platt | 0.918 | 0.253 | 0.0837 | 0.0637 | 0.060 | 0.0171 |  |  |
| codebert_ce_idoft_xfb / platt_em | 0.918 | 0.000 | 0.1439 | 0.1430 | -0.063 | 0.0134 |  |  |
| codebert_ce_idoft_xfb / known_prior | 0.918 | 0.225 | 0.1357 | 0.0445 | -0.053 | 0.0184 |  |  |
| length | 0.896 | 0.000 | 0.0543 | 0.0389 | 0.001 | 0.0040 | | |
| length+boundary | 0.894 | 0.000 | 0.0507 | 0.0432 | -0.002 | 0.0018 | | |
