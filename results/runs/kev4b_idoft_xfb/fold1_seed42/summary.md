| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| kev4b_idoft_xfb / raw | 0.975 | 0.457 | 0.0898 | 0.0865 | 0.233 | 0.0422 | 0.079 [0.050, 0.137] | 0.078 [0.048, 0.139] |
| kev4b_idoft_xfb / ts | 0.975 | 0.457 | 0.0589 | -0.0017 | 0.313 | 0.0487 |  |  |
| kev4b_idoft_xfb / platt | 0.975 | 0.441 | 0.0593 | 0.0019 | 0.300 | 0.0466 |  |  |
| kev4b_idoft_xfb / platt_em | 0.975 | 0.560 | 0.2408 | -0.2313 | -0.098 | 0.0486 |  |  |
| kev4b_idoft_xfb / known_prior | 0.975 | 0.449 | 0.0942 | 0.0901 | 0.217 | 0.0422 |  |  |
| length | 0.896 | 0.000 | 0.0338 | -0.0301 | 0.002 | 0.0019 | | |
| length+boundary | 0.897 | 0.000 | 0.0281 | -0.0220 | 0.015 | 0.0030 | | |
