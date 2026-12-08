| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_balanced / raw | 0.092 | 0.146 | 0.2262 | 0.2262 | -3.686 | 0.0011 | -0.001 [-0.056, 0.095] | -0.057 [-0.154, 0.029] |
| codebert_ce_balanced / ts | 0.092 | 0.146 | 0.2365 | 0.2365 | -3.593 | 0.0013 |  |  |
| codebert_ce_balanced / platt | 0.092 | 0.000 | 0.0181 | 0.0032 | -0.004 | 0.0006 |  |  |
| codebert_ce_balanced / platt_em | 0.092 | -0.004 | 0.0438 | 0.0438 | -0.251 | 0.0009 |  |  |
| codebert_ce_balanced / known_prior | 0.092 | 0.000 | 0.0222 | -0.0006 | -0.019 | 0.0007 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |
