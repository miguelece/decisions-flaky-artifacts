| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_balanced / raw | 0.069 | 0.075 | 0.3640 | 0.3640 | -5.563 | 0.0007 | 0.008 [-0.019, 0.072] | -0.004 [-0.081, 0.064] |
| codebert_ce_balanced / ts | 0.069 | 0.075 | 0.3678 | 0.3678 | -5.473 | 0.0006 |  |  |
| codebert_ce_balanced / platt | 0.069 | 0.000 | 0.0238 | 0.0029 | -0.023 | 0.0002 |  |  |
| codebert_ce_balanced / platt_em | 0.069 | 0.052 | 0.0790 | 0.0775 | -0.535 | 0.0006 |  |  |
| codebert_ce_balanced / known_prior | 0.069 | 0.000 | 0.0187 | 0.0041 | -0.013 | 0.0002 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |
