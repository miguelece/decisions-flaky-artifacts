| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya1024_rlcd_advnone / raw | 0.086 | 0.000 | 0.0107 | -0.0107 | 0.007 | 0.0000 | -0.015 [-0.083, 0.021] | -0.137 [-0.284, -0.031] |
| laya1024_rlcd_advnone / ts | 0.086 | 0.000 | 0.0036 | -0.0036 | 0.012 | 0.0000 |  |  |
| laya1024_rlcd_advnone / platt | 0.086 | 0.000 | 0.0028 | -0.0028 | 0.014 | 0.0000 |  |  |
| laya1024_rlcd_advnone / platt_em | 0.086 | 0.000 | 0.2225 | 0.2225 | -1.872 | 0.0006 |  |  |
| laya1024_rlcd_advnone / known_prior | 0.086 | 0.000 | 0.0125 | -0.0125 | 0.005 | 0.0000 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |
