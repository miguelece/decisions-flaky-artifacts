| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_idoft_xfb / raw | 0.947 | 0.048 | 0.0404 | 0.0335 | 0.092 | 0.0123 | 0.051 [0.025, 0.091] | 0.050 [0.020, 0.093] |
| laya512_rlcd_advnone_idoft_xfb / ts | 0.947 | 0.048 | 0.0315 | 0.0123 | 0.099 | 0.0141 |  |  |
| laya512_rlcd_advnone_idoft_xfb / platt | 0.947 | 0.048 | 0.0264 | 0.0142 | 0.100 | 0.0134 |  |  |
| laya512_rlcd_advnone_idoft_xfb / platt_em | 0.947 | 0.194 | 0.0475 | -0.0371 | 0.072 | 0.0138 |  |  |
| laya512_rlcd_advnone_idoft_xfb / known_prior | 0.947 | 0.081 | 0.0525 | 0.0478 | 0.083 | 0.0143 |  |  |
| length | 0.896 | 0.000 | 0.0338 | -0.0301 | 0.002 | 0.0019 | | |
| length+boundary | 0.897 | 0.000 | 0.0281 | -0.0220 | 0.015 | 0.0030 | | |
