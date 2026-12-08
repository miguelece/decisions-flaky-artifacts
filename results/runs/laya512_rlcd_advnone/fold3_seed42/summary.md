| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone / raw | 0.151 | 0.000 | 0.0283 | -0.0283 | -0.003 | 0.0010 | 0.050 [-0.083, 0.173] | -0.072 [-0.248, 0.088] |
| laya512_rlcd_advnone / ts | 0.151 | 0.000 | 0.0032 | -0.0020 | 0.042 | 0.0015 |  |  |
| laya512_rlcd_advnone / platt | 0.151 | 0.000 | 0.0023 | -0.0023 | 0.041 | 0.0011 |  |  |
| laya512_rlcd_advnone / platt_em | 0.151 | 0.130 | 0.1296 | 0.1290 | -0.640 | 0.0021 |  |  |
| laya512_rlcd_advnone / known_prior | 0.151 | 0.000 | 0.0287 | -0.0287 | -0.005 | 0.0011 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |
