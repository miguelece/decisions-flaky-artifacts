| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce / raw | 0.202 | 0.000 | 0.0262 | -0.0262 | -0.004 | 0.0000 | 0.101 [0.006, 0.191] | -0.021 [-0.202, 0.101] |
| codebert_ce / ts | 0.202 | 0.000 | 0.0066 | -0.0066 | 0.038 | 0.0017 |  |  |
| codebert_ce / platt | 0.202 | 0.000 | 0.0101 | -0.0055 | 0.057 | 0.0020 |  |  |
| codebert_ce / platt_em | 0.202 | 0.000 | 0.0215 | -0.0215 | 0.015 | 0.0000 |  |  |
| codebert_ce / known_prior | 0.202 | 0.000 | 0.0267 | -0.0267 | -0.006 | 0.0000 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |
