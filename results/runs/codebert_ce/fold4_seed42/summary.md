| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce / raw | 0.125 | 0.000 | 0.0244 | -0.0244 | -0.002 | 0.0000 | 0.032 [-0.028, 0.154] | -0.024 [-0.123, 0.089] |
| codebert_ce / ts | 0.125 | 0.000 | 0.0064 | -0.0027 | 0.033 | 0.0009 |  |  |
| codebert_ce / platt | 0.125 | 0.000 | 0.0080 | 0.0020 | 0.045 | 0.0014 |  |  |
| codebert_ce / platt_em | 0.125 | 0.000 | 0.0493 | 0.0493 | -0.142 | 0.0016 |  |  |
| codebert_ce / known_prior | 0.125 | 0.000 | 0.0248 | -0.0248 | -0.003 | 0.0000 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |
