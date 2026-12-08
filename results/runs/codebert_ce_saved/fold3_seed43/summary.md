| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_saved / raw | 0.123 | 0.000 | 0.0303 | -0.0303 | -0.026 | 0.0000 | 0.022 [-0.059, 0.094] | -0.100 [-0.272, 0.018] |
| codebert_ce_saved / ts | 0.123 | 0.000 | 0.0069 | -0.0069 | 0.015 | 0.0003 |  |  |
| codebert_ce_saved / platt | 0.123 | 0.000 | 0.0072 | -0.0072 | 0.028 | 0.0008 |  |  |
| codebert_ce_saved / platt_em | 0.123 | 0.000 | 0.0325 | -0.0325 | -0.034 | 0.0000 |  |  |
| codebert_ce_saved / known_prior | 0.123 | 0.000 | 0.0305 | -0.0305 | -0.027 | 0.0000 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |
