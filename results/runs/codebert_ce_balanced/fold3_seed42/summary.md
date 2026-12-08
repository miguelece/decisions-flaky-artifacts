| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_balanced / raw | 0.141 | 0.150 | 0.1542 | 0.1542 | -2.025 | 0.0017 | 0.040 [-0.026, 0.110] | -0.082 [-0.226, 0.025] |
| codebert_ce_balanced / ts | 0.141 | 0.150 | 0.1455 | 0.1455 | -2.035 | 0.0017 |  |  |
| codebert_ce_balanced / platt | 0.141 | 0.000 | 0.0035 | -0.0035 | 0.042 | 0.0012 |  |  |
| codebert_ce_balanced / platt_em | 0.141 | 0.000 | 0.0475 | 0.0475 | -0.068 | 0.0015 |  |  |
| codebert_ce_balanced / known_prior | 0.141 | 0.064 | 0.0215 | -0.0092 | 0.013 | 0.0021 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |
