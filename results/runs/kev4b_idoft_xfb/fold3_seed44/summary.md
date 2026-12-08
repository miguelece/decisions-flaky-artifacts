| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| kev4b_idoft_xfb / raw | 0.964 | 0.379 | 0.1004 | 0.0904 | 0.128 | 0.0262 | 0.096 [0.043, 0.149] | 0.108 [0.049, 0.170] |
| kev4b_idoft_xfb / ts | 0.964 | 0.379 | 0.0417 | 0.0037 | 0.252 | 0.0343 |  |  |
| kev4b_idoft_xfb / platt | 0.964 | 0.404 | 0.0558 | -0.0486 | 0.194 | 0.0346 |  |  |
| kev4b_idoft_xfb / platt_em | 0.964 | 0.451 | 0.1281 | -0.1281 | 0.018 | 0.0331 |  |  |
| kev4b_idoft_xfb / known_prior | 0.964 | 0.386 | 0.1003 | 0.0920 | 0.125 | 0.0248 |  |  |
| length | 0.867 | 0.000 | 0.0207 | -0.0076 | -0.011 | 0.0009 | | |
| length+boundary | 0.856 | 0.000 | 0.0453 | -0.0029 | -0.053 | 0.0014 | | |
