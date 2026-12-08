| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone / raw | 0.140 | 0.000 | 0.0042 | -0.0042 | 0.042 | 0.0013 | 0.039 [-0.005, 0.089] | -0.083 [-0.234, 0.036] |
| laya512_rlcd_advnone / ts | 0.140 | 0.000 | 0.0074 | -0.0074 | 0.039 | 0.0012 |  |  |
| laya512_rlcd_advnone / platt | 0.140 | 0.000 | 0.0079 | -0.0079 | 0.034 | 0.0010 |  |  |
| laya512_rlcd_advnone / platt_em | 0.140 | 0.000 | 0.0325 | -0.0325 | -0.034 | 0.0000 |  |  |
| laya512_rlcd_advnone / known_prior | 0.140 | 0.000 | 0.0066 | -0.0066 | 0.040 | 0.0012 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |
