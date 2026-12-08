| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_idoft_xfb / raw | 0.953 | 0.227 | 0.0703 | 0.0523 | 0.099 | 0.0213 | 0.086 [0.040, 0.130] | 0.097 [0.045, 0.151] |
| laya512_rlcd_advnone_idoft_xfb / ts | 0.953 | 0.227 | 0.0404 | 0.0034 | 0.126 | 0.0210 |  |  |
| laya512_rlcd_advnone_idoft_xfb / platt | 0.953 | 0.212 | 0.0396 | 0.0043 | 0.126 | 0.0210 |  |  |
| laya512_rlcd_advnone_idoft_xfb / platt_em | 0.953 | 0.000 | 0.0687 | 0.0687 | 0.071 | 0.0197 |  |  |
| laya512_rlcd_advnone_idoft_xfb / known_prior | 0.953 | 0.212 | 0.0733 | 0.0577 | 0.094 | 0.0204 |  |  |
| length | 0.867 | 0.000 | 0.0207 | -0.0076 | -0.011 | 0.0009 | | |
| length+boundary | 0.856 | 0.000 | 0.0453 | -0.0029 | -0.053 | 0.0014 | | |
