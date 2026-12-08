| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone / raw | 0.101 | 0.000 | 0.0141 | -0.0141 | 0.026 | 0.0010 | 0.008 [-0.042, 0.057] | -0.049 [-0.140, 0.007] |
| laya512_rlcd_advnone / ts | 0.101 | 0.000 | 0.0024 | -0.0022 | 0.037 | 0.0007 |  |  |
| laya512_rlcd_advnone / platt | 0.101 | 0.000 | 0.0101 | 0.0020 | 0.030 | 0.0012 |  |  |
| laya512_rlcd_advnone / platt_em | 0.101 | 0.000 | 0.0395 | 0.0395 | -0.129 | 0.0013 |  |  |
| laya512_rlcd_advnone / known_prior | 0.101 | 0.000 | 0.0149 | -0.0149 | 0.024 | 0.0008 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |
