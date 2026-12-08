| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce / raw | 0.063 | 0.000 | 0.0243 | -0.0243 | -0.011 | 0.0000 | 0.002 [-0.025, 0.070] | -0.010 [-0.075, 0.051] |
| codebert_ce / ts | 0.064 | 0.000 | 0.0032 | -0.0031 | 0.009 | 0.0000 |  |  |
| codebert_ce / platt | 0.063 | 0.000 | 0.0270 | 0.0054 | -0.037 | 0.0002 |  |  |
| codebert_ce / platt_em | 0.063 | 0.051 | 0.1135 | 0.1055 | -0.938 | 0.0005 |  |  |
| codebert_ce / known_prior | 0.063 | 0.000 | 0.0235 | -0.0235 | -0.010 | 0.0000 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |
