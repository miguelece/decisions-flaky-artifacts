| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_idoft_xfb / raw | 0.953 | 0.000 | 0.0982 | 0.0963 | -0.010 | 0.0080 | 0.086 [0.039, 0.135] | 0.097 [0.043, 0.154] |
| laya512_rlcd_advnone_idoft_xfb / ts | 0.953 | 0.000 | 0.0382 | 0.0012 | 0.091 | 0.0129 |  |  |
| laya512_rlcd_advnone_idoft_xfb / platt | 0.953 | 0.043 | 0.0471 | -0.0082 | 0.085 | 0.0148 |  |  |
| laya512_rlcd_advnone_idoft_xfb / platt_em | 0.953 | 0.086 | 0.0458 | -0.0207 | 0.081 | 0.0148 |  |  |
| laya512_rlcd_advnone_idoft_xfb / known_prior | 0.953 | 0.000 | 0.1001 | 0.0995 | -0.016 | 0.0079 |  |  |
| length | 0.867 | 0.000 | 0.0207 | -0.0076 | -0.011 | 0.0009 | | |
| length+boundary | 0.856 | 0.000 | 0.0453 | -0.0029 | -0.053 | 0.0014 | | |
