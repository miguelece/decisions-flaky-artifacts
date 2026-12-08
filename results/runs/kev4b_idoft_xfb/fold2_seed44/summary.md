| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| kev4b_idoft_xfb / raw | 0.967 | 0.268 | 0.1175 | 0.1058 | 0.017 | 0.0191 | 0.075 [0.034, 0.149] | 0.098 [0.031, 0.178] |
| kev4b_idoft_xfb / ts | 0.967 | 0.268 | 0.0745 | 0.0643 | 0.121 | 0.0247 |  |  |
| kev4b_idoft_xfb / platt | 0.967 | 0.370 | 0.0733 | 0.0399 | 0.130 | 0.0241 |  |  |
| kev4b_idoft_xfb / platt_em | 0.967 | 0.305 | 0.0937 | 0.0678 | 0.100 | 0.0240 |  |  |
| kev4b_idoft_xfb / known_prior | 0.967 | 0.275 | 0.1215 | 0.1073 | 0.013 | 0.0208 |  |  |
| length | 0.892 | 0.000 | 0.0449 | -0.0100 | 0.006 | 0.0021 | | |
| length+boundary | 0.869 | 0.000 | 0.0501 | -0.0011 | -0.003 | 0.0029 | | |
