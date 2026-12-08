| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_saved / raw | 0.097 | 0.000 | 0.0305 | -0.0305 | -0.023 | 0.0000 | 0.036 [-0.022, 0.207] | 0.023 [-0.052, 0.187] |
| codebert_ce_saved / ts | 0.097 | 0.000 | 0.0054 | -0.0054 | 0.010 | 0.0001 |  |  |
| codebert_ce_saved / platt | 0.097 | 0.165 | 0.0256 | -0.0023 | -0.017 | 0.0014 |  |  |
| codebert_ce_saved / platt_em | 0.097 | 0.117 | 0.0221 | -0.0082 | -0.006 | 0.0012 |  |  |
| codebert_ce_saved / known_prior | 0.097 | 0.000 | 0.0302 | -0.0302 | -0.022 | 0.0000 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |
