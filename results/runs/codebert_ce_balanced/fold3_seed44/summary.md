| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_balanced / raw | 0.120 | 0.124 | 0.2744 | 0.2742 | -3.141 | 0.0017 | 0.019 [-0.078, 0.096] | -0.103 [-0.267, 0.023] |
| codebert_ce_balanced / ts | 0.120 | 0.124 | 0.2009 | 0.2009 | -2.692 | 0.0016 |  |  |
| codebert_ce_balanced / platt | 0.120 | 0.000 | 0.0032 | -0.0017 | 0.028 | 0.0005 |  |  |
| codebert_ce_balanced / platt_em | 0.120 | 0.129 | 0.2358 | 0.2354 | -2.111 | 0.0016 |  |  |
| codebert_ce_balanced / known_prior | 0.120 | 0.000 | 0.0140 | -0.0140 | 0.019 | 0.0005 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |
