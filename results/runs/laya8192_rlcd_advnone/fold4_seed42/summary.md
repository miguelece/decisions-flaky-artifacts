| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya8192_rlcd_advnone / raw | 0.117 | 0.000 | 0.0281 | -0.0281 | -0.012 | 0.0001 | 0.025 [-0.032, 0.112] | -0.032 [-0.130, 0.066] |
| laya8192_rlcd_advnone / ts | 0.117 | 0.000 | 0.0048 | -0.0043 | 0.028 | 0.0011 |  |  |
| laya8192_rlcd_advnone / platt | 0.117 | 0.046 | 0.0113 | -0.0003 | 0.011 | 0.0013 |  |  |
| laya8192_rlcd_advnone / platt_em | 0.117 | 0.120 | 0.0116 | 0.0043 | 0.002 | 0.0015 |  |  |
| laya8192_rlcd_advnone / known_prior | 0.117 | 0.000 | 0.0283 | -0.0283 | -0.013 | 0.0001 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |
