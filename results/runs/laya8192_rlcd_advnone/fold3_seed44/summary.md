| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya8192_rlcd_advnone / raw | 0.090 | 0.000 | 0.0252 | -0.0227 | -0.008 | 0.0000 | -0.011 [-0.032, 0.081] | -0.134 [-0.272, 0.020] |
| laya8192_rlcd_advnone / ts | 0.090 | 0.000 | 0.0077 | -0.0038 | 0.015 | 0.0004 |  |  |
| laya8192_rlcd_advnone / platt | 0.090 | 0.000 | 0.0063 | -0.0045 | 0.016 | 0.0004 |  |  |
| laya8192_rlcd_advnone / platt_em | 0.090 | 0.000 | 0.0409 | 0.0409 | -0.043 | 0.0010 |  |  |
| laya8192_rlcd_advnone / known_prior | 0.090 | 0.000 | 0.0255 | -0.0235 | -0.010 | 0.0000 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |
