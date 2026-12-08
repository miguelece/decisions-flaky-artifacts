| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya1024_rlcd_advnone / raw | 0.084 | 0.000 | 0.0278 | -0.0275 | -0.014 | 0.0000 | -0.017 [-0.045, 0.007] | -0.139 [-0.262, -0.054] |
| laya1024_rlcd_advnone / ts | 0.084 | 0.000 | 0.0054 | -0.0047 | 0.024 | 0.0009 |  |  |
| laya1024_rlcd_advnone / platt | 0.084 | 0.000 | 0.0054 | -0.0045 | 0.025 | 0.0011 |  |  |
| laya1024_rlcd_advnone / platt_em | 0.084 | 0.000 | 0.0214 | 0.0214 | 0.002 | 0.0010 |  |  |
| laya1024_rlcd_advnone / known_prior | 0.084 | 0.000 | 0.0282 | -0.0280 | -0.015 | 0.0000 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |
