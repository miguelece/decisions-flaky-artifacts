| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_balanced / raw | 0.241 | 0.236 | 0.1811 | 0.1809 | -1.255 | 0.0040 | 0.140 [0.043, 0.213] | 0.018 [-0.170, 0.162] |
| codebert_ce_balanced / ts | 0.241 | 0.236 | 0.0753 | 0.0753 | -0.620 | 0.0042 |  |  |
| codebert_ce_balanced / platt | 0.241 | 0.000 | 0.0062 | -0.0062 | 0.061 | 0.0028 |  |  |
| codebert_ce_balanced / platt_em | 0.241 | 0.000 | 0.0325 | -0.0325 | -0.034 | 0.0000 |  |  |
| codebert_ce_balanced / known_prior | 0.241 | 0.000 | 0.0216 | -0.0216 | 0.021 | 0.0015 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |
