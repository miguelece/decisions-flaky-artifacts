| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_saved / raw | 0.068 | 0.000 | 0.0267 | -0.0267 | -0.018 | 0.0000 | 0.007 [-0.025, 0.122] | -0.005 [-0.063, 0.102] |
| codebert_ce_saved / ts | 0.068 | 0.000 | 0.0084 | -0.0037 | 0.000 | 0.0000 |  |  |
| codebert_ce_saved / platt | 0.068 | 0.000 | 0.0340 | 0.0059 | -0.068 | 0.0003 |  |  |
| codebert_ce_saved / platt_em | 0.068 | 0.072 | 0.1059 | 0.0871 | -0.856 | 0.0007 |  |  |
| codebert_ce_saved / known_prior | 0.068 | 0.000 | 0.0261 | -0.0261 | -0.017 | 0.0000 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |
