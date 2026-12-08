| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_saved / raw | 0.133 | 0.000 | 0.0247 | -0.0247 | -0.004 | 0.0000 | 0.041 [-0.021, 0.137] | -0.016 [-0.122, 0.073] |
| codebert_ce_saved / ts | 0.134 | 0.000 | 0.0039 | -0.0039 | 0.030 | 0.0003 |  |  |
| codebert_ce_saved / platt | 0.133 | 0.000 | 0.0070 | -0.0002 | 0.043 | 0.0014 |  |  |
| codebert_ce_saved / platt_em | 0.133 | 0.000 | 0.0115 | 0.0093 | 0.029 | 0.0021 |  |  |
| codebert_ce_saved / known_prior | 0.133 | 0.000 | 0.0251 | -0.0251 | -0.005 | 0.0000 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |
