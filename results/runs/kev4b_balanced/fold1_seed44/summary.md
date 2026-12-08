| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| kev4b_balanced / raw | 0.104 | 0.110 | 0.2723 | 0.2723 | -3.106 | 0.0014 | 0.042 [0.011, 0.197] | 0.030 [-0.015, 0.170] |
| kev4b_balanced / ts | 0.104 | 0.110 | 0.2314 | 0.2314 | -2.915 | 0.0013 |  |  |
| kev4b_balanced / platt | 0.104 | 0.052 | 0.0244 | -0.0057 | -0.045 | 0.0011 |  |  |
| kev4b_balanced / platt_em | 0.104 | 0.079 | 0.0255 | -0.0198 | -0.003 | 0.0011 |  |  |
| kev4b_balanced / known_prior | 0.104 | 0.068 | 0.0230 | -0.0042 | -0.034 | 0.0010 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |
