| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_saved / raw | 0.108 | 0.000 | 0.0304 | -0.0304 | -0.010 | 0.0013 | 0.047 [-0.010, 0.233] | 0.035 [-0.031, 0.208] |
| codebert_ce_saved / ts | 0.108 | 0.000 | 0.0143 | -0.0070 | 0.013 | 0.0011 |  |  |
| codebert_ce_saved / platt | 0.108 | 0.138 | 0.0264 | -0.0019 | -0.042 | 0.0013 |  |  |
| codebert_ce_saved / platt_em | 0.108 | 0.153 | 0.0260 | -0.0026 | -0.040 | 0.0013 |  |  |
| codebert_ce_saved / known_prior | 0.108 | 0.000 | 0.0301 | -0.0301 | -0.009 | 0.0013 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |
