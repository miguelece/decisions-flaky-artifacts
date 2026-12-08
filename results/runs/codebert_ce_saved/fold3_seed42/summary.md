| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_saved / raw | 0.219 | 0.000 | 0.0255 | -0.0255 | 0.000 | 0.0000 | 0.118 [0.014, 0.236] | -0.005 [-0.197, 0.141] |
| codebert_ce_saved / ts | 0.219 | 0.000 | 0.0093 | -0.0068 | 0.041 | 0.0028 |  |  |
| codebert_ce_saved / platt | 0.219 | 0.000 | 0.0114 | -0.0060 | 0.062 | 0.0024 |  |  |
| codebert_ce_saved / platt_em | 0.219 | 0.000 | 0.0325 | -0.0325 | -0.034 | 0.0000 |  |  |
| codebert_ce_saved / known_prior | 0.219 | 0.000 | 0.0261 | -0.0261 | -0.002 | 0.0000 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |
