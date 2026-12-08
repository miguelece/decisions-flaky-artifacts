| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce / raw | 0.127 | 0.000 | 0.0289 | -0.0288 | -0.014 | 0.0001 | 0.034 [-0.053, 0.195] | -0.023 [-0.146, 0.120] |
| codebert_ce / ts | 0.127 | 0.000 | 0.0081 | -0.0075 | 0.031 | 0.0009 |  |  |
| codebert_ce / platt | 0.127 | -0.006 | 0.0139 | -0.0066 | 0.025 | 0.0021 |  |  |
| codebert_ce / platt_em | 0.127 | 0.000 | 0.0329 | -0.0329 | -0.034 | 0.0000 |  |  |
| codebert_ce / known_prior | 0.127 | 0.000 | 0.0291 | -0.0290 | -0.014 | 0.0001 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |
