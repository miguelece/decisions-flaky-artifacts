| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_idoft_xfb / raw | 0.957 | 0.228 | 0.0426 | 0.0338 | 0.185 | 0.0264 | 0.090 [0.039, 0.144] | 0.101 [0.043, 0.163] |
| laya512_rlcd_advnone_idoft_xfb / ts | 0.957 | 0.228 | 0.0466 | -0.0223 | 0.186 | 0.0256 |  |  |
| laya512_rlcd_advnone_idoft_xfb / platt | 0.957 | 0.386 | 0.0502 | -0.0474 | 0.177 | 0.0261 |  |  |
| laya512_rlcd_advnone_idoft_xfb / platt_em | 0.957 | 0.378 | 0.2741 | -0.2741 | -0.427 | 0.0256 |  |  |
| laya512_rlcd_advnone_idoft_xfb / known_prior | 0.957 | 0.226 | 0.0403 | 0.0403 | 0.179 | 0.0255 |  |  |
| length | 0.867 | 0.000 | 0.0207 | -0.0076 | -0.011 | 0.0009 | | |
| length+boundary | 0.856 | 0.000 | 0.0453 | -0.0029 | -0.053 | 0.0014 | | |
