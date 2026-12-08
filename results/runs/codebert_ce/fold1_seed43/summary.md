| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce / raw | 0.104 | 0.000 | 0.0301 | -0.0301 | -0.021 | 0.0000 | 0.043 [-0.013, 0.217] | 0.031 [-0.045, 0.194] |
| codebert_ce / ts | 0.104 | 0.000 | 0.0055 | -0.0055 | 0.013 | 0.0003 |  |  |
| codebert_ce / platt | 0.104 | 0.138 | 0.0265 | -0.0006 | -0.032 | 0.0016 |  |  |
| codebert_ce / platt_em | 0.104 | 0.090 | 0.0271 | 0.0095 | -0.071 | 0.0018 |  |  |
| codebert_ce / known_prior | 0.104 | 0.000 | 0.0297 | -0.0297 | -0.020 | 0.0000 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |
