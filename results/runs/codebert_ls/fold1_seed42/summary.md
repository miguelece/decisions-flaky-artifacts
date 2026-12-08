| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ls / raw | 0.096 | 0.000 | 0.0119 | 0.0099 | 0.011 | 0.0011 | 0.035 [-0.026, 0.215] | 0.023 [-0.040, 0.195] |
| codebert_ls / ts | 0.096 | 0.000 | 0.0091 | -0.0086 | 0.012 | 0.0009 |  |  |
| codebert_ls / platt | 0.096 | 0.165 | 0.0131 | -0.0092 | 0.009 | 0.0009 |  |  |
| codebert_ls / platt_em | 0.096 | 0.000 | 0.0352 | -0.0352 | -0.037 | 0.0000 |  |  |
| codebert_ls / known_prior | 0.096 | 0.000 | 0.0143 | 0.0128 | 0.010 | 0.0010 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |
