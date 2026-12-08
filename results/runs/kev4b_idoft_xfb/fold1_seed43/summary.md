| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| kev4b_idoft_xfb / raw | 0.976 | 0.489 | 0.0751 | 0.0692 | 0.345 | 0.0568 | 0.080 [0.051, 0.134] | 0.079 [0.048, 0.135] |
| kev4b_idoft_xfb / ts | 0.976 | 0.489 | 0.0492 | -0.0017 | 0.390 | 0.0552 |  |  |
| kev4b_idoft_xfb / platt | 0.976 | 0.589 | 0.0495 | -0.0097 | 0.408 | 0.0568 |  |  |
| kev4b_idoft_xfb / platt_em | 0.976 | 0.601 | 0.1535 | -0.1424 | 0.230 | 0.0582 |  |  |
| kev4b_idoft_xfb / known_prior | 0.976 | 0.444 | 0.0774 | 0.0740 | 0.326 | 0.0556 |  |  |
| length | 0.896 | 0.000 | 0.0338 | -0.0301 | 0.002 | 0.0019 | | |
| length+boundary | 0.897 | 0.000 | 0.0281 | -0.0220 | 0.015 | 0.0030 | | |
