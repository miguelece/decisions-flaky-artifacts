| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_saved / raw | 0.198 | 0.000 | 0.0294 | -0.0294 | -0.023 | 0.0000 | 0.097 [0.007, 0.270] | -0.025 [-0.222, 0.214] |
| codebert_ce_saved / ts | 0.198 | 0.000 | 0.0058 | -0.0058 | 0.019 | 0.0000 |  |  |
| codebert_ce_saved / platt | 0.198 | 0.000 | 0.0108 | -0.0050 | 0.061 | 0.0028 |  |  |
| codebert_ce_saved / platt_em | 0.198 | 0.000 | 0.0159 | 0.0013 | 0.070 | 0.0027 |  |  |
| codebert_ce_saved / known_prior | 0.198 | 0.000 | 0.0297 | -0.0297 | -0.024 | 0.0000 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |
