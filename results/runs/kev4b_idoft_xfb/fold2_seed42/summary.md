| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| kev4b_idoft_xfb / raw | 0.953 | 0.177 | 0.1213 | 0.1105 | -0.041 | 0.0111 | 0.061 [0.028, 0.120] | 0.084 [0.026, 0.144] |
| kev4b_idoft_xfb / ts | 0.953 | 0.177 | 0.0623 | 0.0561 | 0.068 | 0.0182 |  |  |
| kev4b_idoft_xfb / platt | 0.953 | 0.234 | 0.0718 | 0.0408 | 0.054 | 0.0152 |  |  |
| kev4b_idoft_xfb / platt_em | 0.953 | 0.196 | 0.1058 | 0.0886 | -0.004 | 0.0125 |  |  |
| kev4b_idoft_xfb / known_prior | 0.953 | 0.184 | 0.1220 | 0.1125 | -0.045 | 0.0105 |  |  |
| length | 0.892 | 0.000 | 0.0449 | -0.0100 | 0.006 | 0.0021 | | |
| length+boundary | 0.869 | 0.000 | 0.0501 | -0.0011 | -0.003 | 0.0029 | | |
