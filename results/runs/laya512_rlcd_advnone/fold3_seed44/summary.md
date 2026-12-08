| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone / raw | 0.078 | 0.000 | 0.0141 | -0.0141 | 0.012 | 0.0000 | -0.023 [-0.067, -0.001] | -0.145 [-0.274, -0.054] |
| laya512_rlcd_advnone / ts | 0.078 | 0.000 | 0.0023 | -0.0023 | 0.023 | 0.0001 |  |  |
| laya512_rlcd_advnone / platt | 0.078 | 0.000 | 0.0018 | -0.0018 | 0.024 | 0.0003 |  |  |
| laya512_rlcd_advnone / platt_em | 0.078 | 0.080 | 0.2625 | 0.2625 | -2.525 | 0.0010 |  |  |
| laya512_rlcd_advnone / known_prior | 0.078 | 0.000 | 0.0157 | -0.0157 | 0.009 | 0.0000 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |
