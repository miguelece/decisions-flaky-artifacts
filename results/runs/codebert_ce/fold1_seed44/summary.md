| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce / raw | 0.096 | 0.000 | 0.0310 | -0.0310 | -0.014 | 0.0010 | 0.035 [-0.018, 0.212] | 0.023 [-0.036, 0.193] |
| codebert_ce / ts | 0.096 | 0.000 | 0.0130 | -0.0077 | 0.014 | 0.0012 |  |  |
| codebert_ce / platt | 0.096 | 0.090 | 0.0268 | -0.0032 | -0.040 | 0.0020 |  |  |
| codebert_ce / platt_em | 0.096 | 0.080 | 0.0268 | -0.0110 | -0.016 | 0.0016 |  |  |
| codebert_ce / known_prior | 0.096 | 0.000 | 0.0307 | -0.0307 | -0.013 | 0.0012 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |
