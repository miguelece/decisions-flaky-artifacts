| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya8192_rlcd_advnone / raw | 0.099 | -0.008 | 0.0300 | -0.0211 | -0.023 | 0.0010 | 0.015 [-0.010, 0.095] | -0.040 [-0.140, 0.044] |
| laya8192_rlcd_advnone / ts | 0.099 | -0.008 | 0.0209 | 0.0004 | -0.025 | 0.0010 |  |  |
| laya8192_rlcd_advnone / platt | 0.099 | 0.000 | 0.0107 | -0.0054 | 0.023 | 0.0010 |  |  |
| laya8192_rlcd_advnone / platt_em | 0.099 | 0.000 | 0.0148 | -0.0135 | 0.024 | 0.0009 |  |  |
| laya8192_rlcd_advnone / known_prior | 0.099 | -0.007 | 0.0304 | -0.0213 | -0.022 | 0.0008 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |
