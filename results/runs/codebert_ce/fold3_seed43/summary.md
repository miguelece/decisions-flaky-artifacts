| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce / raw | 0.277 | 0.000 | 0.0304 | -0.0304 | -0.010 | 0.0004 | 0.176 [0.037, 0.318] | 0.053 [-0.142, 0.215] |
| codebert_ce / ts | 0.277 | 0.000 | 0.0111 | -0.0065 | 0.063 | 0.0038 |  |  |
| codebert_ce / platt | 0.277 | 0.000 | 0.0086 | -0.0050 | 0.108 | 0.0045 |  |  |
| codebert_ce / platt_em | 0.277 | 0.000 | 0.0087 | -0.0036 | 0.111 | 0.0042 |  |  |
| codebert_ce / known_prior | 0.277 | 0.000 | 0.0305 | -0.0305 | -0.012 | 0.0004 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |
