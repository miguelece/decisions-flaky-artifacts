| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya1024_rlcd_advnone / raw | 0.146 | 0.000 | 0.0268 | -0.0268 | -0.013 | 0.0000 | 0.045 [-0.022, 0.105] | -0.077 [-0.248, 0.057] |
| laya1024_rlcd_advnone / ts | 0.147 | 0.000 | 0.0054 | -0.0054 | 0.026 | 0.0003 |  |  |
| laya1024_rlcd_advnone / platt | 0.146 | 0.000 | 0.0066 | -0.0027 | 0.053 | 0.0015 |  |  |
| laya1024_rlcd_advnone / platt_em | 0.146 | 0.064 | 0.0840 | 0.0840 | -0.244 | 0.0023 |  |  |
| laya1024_rlcd_advnone / known_prior | 0.146 | 0.000 | 0.0273 | -0.0273 | -0.015 | 0.0000 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |
