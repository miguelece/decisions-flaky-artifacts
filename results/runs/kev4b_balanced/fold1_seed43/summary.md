| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| kev4b_balanced / raw | 0.093 | 0.122 | 0.2279 | 0.2279 | -2.213 | 0.0016 | 0.032 [0.004, 0.146] | 0.020 [-0.025, 0.127] |
| kev4b_balanced / ts | 0.093 | 0.122 | 0.1417 | 0.1417 | -1.897 | 0.0014 |  |  |
| kev4b_balanced / platt | 0.093 | 0.039 | 0.0220 | -0.0062 | -0.020 | 0.0010 |  |  |
| kev4b_balanced / platt_em | 0.093 | 0.000 | 0.0277 | -0.0264 | -0.001 | 0.0005 |  |  |
| kev4b_balanced / known_prior | 0.093 | 0.000 | 0.0174 | -0.0170 | 0.015 | 0.0008 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |
