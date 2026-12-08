| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_idoft / raw | 0.916 | 0.240 | 0.1431 | 0.0581 | -0.061 | 0.0219 | 0.020 [-0.013, 0.064] | 0.022 [-0.004, 0.053] |
| codebert_ce_idoft / ts | 0.916 | 0.240 | 0.0973 | 0.0244 | 0.030 | 0.0219 |  |  |
| codebert_ce_idoft / platt | 0.916 | 0.262 | 0.0926 | 0.0693 | 0.055 | 0.0204 |  |  |
| codebert_ce_idoft / platt_em | 0.916 | 0.000 | 0.1530 | 0.1523 | -0.093 | 0.0132 |  |  |
| codebert_ce_idoft / known_prior | 0.916 | 0.231 | 0.1415 | 0.0460 | -0.071 | 0.0209 |  |  |
| length | 0.896 | 0.000 | 0.0543 | 0.0389 | 0.001 | 0.0040 | | |
| length+boundary | 0.894 | 0.000 | 0.0507 | 0.0432 | -0.002 | 0.0018 | | |
