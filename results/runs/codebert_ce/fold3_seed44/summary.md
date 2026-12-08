| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce / raw | 0.218 | 0.000 | 0.0267 | -0.0267 | 0.030 | 0.0020 | 0.117 [0.021, 0.217] | -0.006 [-0.177, 0.122] |
| codebert_ce / ts | 0.218 | 0.000 | 0.0118 | -0.0011 | 0.096 | 0.0036 |  |  |
| codebert_ce / platt | 0.218 | 0.000 | 0.0083 | 0.0004 | 0.106 | 0.0037 |  |  |
| codebert_ce / platt_em | 0.218 | 0.335 | 0.1284 | 0.1284 | -0.584 | 0.0041 |  |  |
| codebert_ce / known_prior | 0.218 | 0.000 | 0.0272 | -0.0272 | 0.025 | 0.0018 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |
