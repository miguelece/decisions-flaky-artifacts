| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone / raw | 0.080 | 0.000 | 0.0247 | -0.0247 | -0.011 | 0.0000 | -0.004 [-0.021, 0.037] | -0.059 [-0.177, 0.016] |
| laya512_rlcd_advnone / ts | 0.080 | 0.000 | 0.0044 | -0.0044 | 0.014 | 0.0000 |  |  |
| laya512_rlcd_advnone / platt | 0.080 | 0.000 | 0.0022 | -0.0022 | 0.021 | 0.0005 |  |  |
| laya512_rlcd_advnone / platt_em | 0.080 | 0.000 | 0.1165 | 0.1165 | -0.593 | 0.0009 |  |  |
| laya512_rlcd_advnone / known_prior | 0.080 | 0.000 | 0.0249 | -0.0249 | -0.012 | 0.0000 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |
