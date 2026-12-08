| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_idoft / raw | 0.948 | 0.000 | 0.0810 | 0.0802 | 0.028 | 0.0155 | 0.081 [0.036, 0.126] | 0.092 [0.039, 0.148] |
| codebert_ce_idoft / ts | 0.948 | 0.000 | 0.0451 | 0.0165 | 0.090 | 0.0159 |  |  |
| codebert_ce_idoft / platt | 0.948 | 0.115 | 0.0272 | 0.0101 | 0.120 | 0.0172 |  |  |
| codebert_ce_idoft / platt_em | 0.948 | 0.000 | 0.1457 | 0.1457 | -0.170 | 0.0000 |  |  |
| codebert_ce_idoft / known_prior | 0.948 | 0.000 | 0.0848 | 0.0848 | 0.019 | 0.0123 |  |  |
| length | 0.867 | 0.000 | 0.0207 | -0.0076 | -0.011 | 0.0009 | | |
| length+boundary | 0.856 | 0.000 | 0.0453 | -0.0029 | -0.053 | 0.0014 | | |
