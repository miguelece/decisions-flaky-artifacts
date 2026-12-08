| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya8192_rlcd_advnone / raw | 0.097 | 0.000 | 0.0238 | -0.0208 | 0.004 | 0.0007 | -0.004 [-0.059, 0.038] | -0.126 [-0.280, -0.017] |
| laya8192_rlcd_advnone / ts | 0.097 | 0.000 | 0.0116 | -0.0055 | 0.017 | 0.0010 |  |  |
| laya8192_rlcd_advnone / platt | 0.097 | 0.000 | 0.0108 | -0.0069 | 0.025 | 0.0007 |  |  |
| laya8192_rlcd_advnone / platt_em | 0.097 | 0.000 | 0.0325 | -0.0325 | -0.034 | 0.0000 |  |  |
| laya8192_rlcd_advnone / known_prior | 0.097 | 0.000 | 0.0250 | -0.0217 | 0.003 | 0.0006 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |
