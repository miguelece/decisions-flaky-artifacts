| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya8192_rlcd_advnone / raw | 0.098 | 0.000 | 0.0238 | -0.0238 | -0.004 | 0.0000 | 0.005 [-0.032, 0.041] | -0.051 [-0.134, -0.001] |
| laya8192_rlcd_advnone / ts | 0.098 | 0.000 | 0.0045 | -0.0045 | 0.025 | 0.0003 |  |  |
| laya8192_rlcd_advnone / platt | 0.098 | 0.000 | 0.0134 | -0.0008 | 0.023 | 0.0013 |  |  |
| laya8192_rlcd_advnone / platt_em | 0.098 | 0.000 | 0.0144 | -0.0004 | 0.023 | 0.0014 |  |  |
| laya8192_rlcd_advnone / known_prior | 0.098 | 0.000 | 0.0242 | -0.0242 | -0.005 | 0.0000 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |
