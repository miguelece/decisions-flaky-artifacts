| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya8192_rlcd_advnone / raw | 0.052 | 0.000 | 0.0144 | -0.0144 | -0.002 | 0.0000 | -0.009 [-0.041, 0.024] | -0.021 [-0.099, 0.020] |
| laya8192_rlcd_advnone / ts | 0.052 | 0.000 | 0.0038 | -0.0038 | 0.005 | 0.0000 |  |  |
| laya8192_rlcd_advnone / platt | 0.052 | 0.000 | 0.0327 | 0.0068 | -0.089 | 0.0002 |  |  |
| laya8192_rlcd_advnone / platt_em | 0.052 | 0.022 | 0.0940 | 0.0850 | -0.846 | 0.0003 |  |  |
| laya8192_rlcd_advnone / known_prior | 0.052 | 0.000 | 0.0130 | -0.0130 | -0.000 | 0.0000 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |
