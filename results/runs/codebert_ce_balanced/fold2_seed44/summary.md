| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_balanced / raw | 0.107 | 0.103 | 0.0869 | 0.0787 | -1.615 | 0.0011 | 0.023 [-0.018, 0.078] | -0.032 [-0.171, 0.063] |
| codebert_ce_balanced / ts | 0.107 | 0.103 | 0.1117 | 0.1117 | -1.458 | 0.0014 |  |  |
| codebert_ce_balanced / platt | 0.107 | 0.000 | 0.0090 | -0.0063 | 0.024 | 0.0005 |  |  |
| codebert_ce_balanced / platt_em | 0.107 | 0.000 | 0.0339 | -0.0339 | -0.035 | 0.0000 |  |  |
| codebert_ce_balanced / known_prior | 0.107 | 0.110 | 0.0377 | -0.0078 | -0.154 | 0.0011 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |
