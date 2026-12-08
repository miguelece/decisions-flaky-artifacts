| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| kev4b_idoft_xfb / raw | 0.926 | 0.148 | 0.1368 | 0.1217 | -0.050 | 0.0127 | 0.030 [0.005, 0.066] | 0.032 [0.006, 0.059] |
| kev4b_idoft_xfb / ts | 0.926 | 0.148 | 0.0932 | 0.0826 | 0.030 | 0.0177 |  |  |
| kev4b_idoft_xfb / platt | 0.926 | 0.178 | 0.0956 | 0.0745 | 0.031 | 0.0176 |  |  |
| kev4b_idoft_xfb / platt_em | 0.926 | 0.196 | 0.1485 | 0.1426 | -0.078 | 0.0117 |  |  |
| kev4b_idoft_xfb / known_prior | 0.926 | 0.180 | 0.1350 | 0.1126 | -0.037 | 0.0137 |  |  |
| length | 0.896 | 0.000 | 0.0543 | 0.0389 | 0.001 | 0.0040 | | |
| length+boundary | 0.894 | 0.000 | 0.0507 | 0.0432 | -0.002 | 0.0018 | | |
