| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_balanced / raw | 0.085 | 0.128 | 0.1608 | 0.1608 | -2.546 | 0.0013 | -0.007 [-0.052, 0.031] | -0.064 [-0.166, -0.005] |
| codebert_ce_balanced / ts | 0.085 | 0.128 | 0.1747 | 0.1747 | -2.505 | 0.0011 |  |  |
| codebert_ce_balanced / platt | 0.085 | 0.000 | 0.0182 | 0.0002 | -0.014 | 0.0005 |  |  |
| codebert_ce_balanced / platt_em | 0.085 | 0.000 | 0.0198 | 0.0099 | -0.049 | 0.0006 |  |  |
| codebert_ce_balanced / known_prior | 0.085 | 0.057 | 0.0337 | -0.0024 | -0.113 | 0.0006 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |
