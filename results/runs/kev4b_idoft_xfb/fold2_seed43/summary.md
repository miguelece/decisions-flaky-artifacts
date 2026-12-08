| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| kev4b_idoft_xfb / raw | 0.969 | 0.320 | 0.1027 | 0.0925 | 0.074 | 0.0197 | 0.077 [0.033, 0.155] | 0.100 [0.030, 0.181] |
| kev4b_idoft_xfb / ts | 0.969 | 0.320 | 0.0750 | 0.0588 | 0.142 | 0.0368 |  |  |
| kev4b_idoft_xfb / platt | 0.969 | 0.351 | 0.0764 | 0.0361 | 0.164 | 0.0379 |  |  |
| kev4b_idoft_xfb / platt_em | 0.969 | 0.330 | 0.0884 | 0.0701 | 0.124 | 0.0241 |  |  |
| kev4b_idoft_xfb / known_prior | 0.969 | 0.310 | 0.1074 | 0.0954 | 0.065 | 0.0210 |  |  |
| length | 0.892 | 0.000 | 0.0449 | -0.0100 | 0.006 | 0.0021 | | |
| length+boundary | 0.869 | 0.000 | 0.0501 | -0.0011 | -0.003 | 0.0029 | | |
