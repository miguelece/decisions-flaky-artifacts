| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone / raw | 0.094 | 0.000 | 0.0239 | -0.0237 | -0.004 | 0.0001 | 0.002 [-0.053, 0.062] | -0.055 [-0.157, 0.022] |
| laya512_rlcd_advnone / ts | 0.094 | 0.000 | 0.0029 | -0.0028 | 0.024 | 0.0003 |  |  |
| laya512_rlcd_advnone / platt | 0.094 | 0.046 | 0.0140 | 0.0035 | -0.012 | 0.0009 |  |  |
| laya512_rlcd_advnone / platt_em | 0.094 | 0.081 | 0.0527 | 0.0527 | -0.264 | 0.0015 |  |  |
| laya512_rlcd_advnone / known_prior | 0.094 | 0.000 | 0.0241 | -0.0241 | -0.005 | 0.0001 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |
