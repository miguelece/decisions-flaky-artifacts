| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya8192_rlcd_advnone / raw | 0.137 | 0.096 | 0.0323 | -0.0219 | -0.050 | 0.0008 | 0.036 [-0.045, 0.177] | -0.086 [-0.264, 0.131] |
| laya8192_rlcd_advnone / ts | 0.137 | 0.096 | 0.0112 | 0.0019 | -0.000 | 0.0026 |  |  |
| laya8192_rlcd_advnone / platt | 0.137 | 0.051 | 0.0107 | 0.0012 | 0.007 | 0.0022 |  |  |
| laya8192_rlcd_advnone / platt_em | 0.137 | 0.138 | 0.0688 | 0.0688 | -0.322 | 0.0027 |  |  |
| laya8192_rlcd_advnone / known_prior | 0.137 | 0.100 | 0.0324 | -0.0224 | -0.045 | 0.0012 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |
