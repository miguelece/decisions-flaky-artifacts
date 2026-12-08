| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_balanced / raw | 0.107 | 0.146 | 0.3541 | 0.3541 | -5.104 | 0.0011 | 0.015 [-0.026, 0.068] | -0.042 [-0.146, 0.034] |
| codebert_ce_balanced / ts | 0.107 | 0.146 | 0.3507 | 0.3507 | -5.118 | 0.0012 |  |  |
| codebert_ce_balanced / platt | 0.107 | 0.000 | 0.0086 | 0.0006 | 0.031 | 0.0009 |  |  |
| codebert_ce_balanced / platt_em | 0.107 | 0.000 | 0.0301 | 0.0301 | -0.042 | 0.0010 |  |  |
| codebert_ce_balanced / known_prior | 0.107 | 0.000 | 0.0058 | 0.0004 | 0.032 | 0.0007 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |
