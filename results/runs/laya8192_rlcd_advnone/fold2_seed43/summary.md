| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya8192_rlcd_advnone / raw | 0.070 | 0.000 | 0.0180 | -0.0176 | 0.005 | 0.0003 | -0.015 [-0.027, 0.016] | -0.069 [-0.183, -0.007] |
| laya8192_rlcd_advnone / ts | 0.070 | 0.000 | 0.0146 | 0.0013 | 0.006 | 0.0003 |  |  |
| laya8192_rlcd_advnone / platt | 0.070 | 0.000 | 0.0052 | -0.0026 | 0.017 | 0.0003 |  |  |
| laya8192_rlcd_advnone / platt_em | 0.070 | 0.000 | 0.0807 | 0.0807 | -0.328 | 0.0008 |  |  |
| laya8192_rlcd_advnone / known_prior | 0.070 | 0.000 | 0.0183 | -0.0180 | 0.005 | 0.0003 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |
