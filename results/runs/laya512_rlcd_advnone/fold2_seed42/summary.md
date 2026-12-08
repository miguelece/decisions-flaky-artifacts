| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone / raw | 0.089 | 0.119 | 0.0344 | -0.0210 | -0.062 | 0.0008 | 0.004 [-0.020, 0.063] | -0.050 [-0.165, 0.040] |
| laya512_rlcd_advnone / ts | 0.089 | 0.119 | 0.0162 | 0.0005 | -0.047 | 0.0009 |  |  |
| laya512_rlcd_advnone / platt | 0.089 | 0.000 | 0.0114 | -0.0050 | 0.012 | 0.0009 |  |  |
| laya512_rlcd_advnone / platt_em | 0.089 | 0.000 | 0.0121 | -0.0073 | 0.014 | 0.0007 |  |  |
| laya512_rlcd_advnone / known_prior | 0.089 | 0.119 | 0.0343 | -0.0212 | -0.060 | 0.0011 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |
