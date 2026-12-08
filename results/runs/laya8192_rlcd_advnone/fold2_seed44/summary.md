| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya8192_rlcd_advnone / raw | 0.102 | 0.000 | 0.0256 | -0.0256 | -0.015 | 0.0000 | 0.018 [-0.007, 0.051] | -0.037 [-0.161, 0.025] |
| laya8192_rlcd_advnone / ts | 0.103 | 0.000 | 0.0068 | -0.0068 | 0.009 | 0.0000 |  |  |
| laya8192_rlcd_advnone / platt | 0.102 | 0.000 | 0.0078 | -0.0078 | 0.018 | 0.0006 |  |  |
| laya8192_rlcd_advnone / platt_em | 0.102 | 0.000 | 0.0339 | -0.0339 | -0.035 | 0.0000 |  |  |
| laya8192_rlcd_advnone / known_prior | 0.102 | 0.000 | 0.0258 | -0.0258 | -0.016 | 0.0000 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |
