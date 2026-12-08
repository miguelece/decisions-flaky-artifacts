| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_balanced / raw | 0.067 | 0.110 | 0.1517 | 0.1517 | -2.467 | 0.0007 | 0.005 [-0.025, 0.068] | -0.007 [-0.084, 0.054] |
| codebert_ce_balanced / ts | 0.067 | 0.110 | 0.1605 | 0.1605 | -2.425 | 0.0007 |  |  |
| codebert_ce_balanced / platt | 0.067 | 0.000 | 0.0202 | 0.0011 | -0.036 | 0.0004 |  |  |
| codebert_ce_balanced / platt_em | 0.067 | -0.004 | 0.0353 | 0.0353 | -0.204 | 0.0005 |  |  |
| codebert_ce_balanced / known_prior | 0.067 | -0.009 | 0.0405 | -0.0038 | -0.159 | 0.0006 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |
