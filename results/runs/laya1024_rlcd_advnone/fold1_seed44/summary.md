| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya1024_rlcd_advnone / raw | 0.050 | 0.000 | 0.0147 | -0.0147 | 0.000 | 0.0000 | -0.011 [-0.053, 0.003] | -0.023 [-0.117, 0.003] |
| laya1024_rlcd_advnone / ts | 0.050 | 0.000 | 0.0020 | -0.0019 | 0.008 | 0.0000 |  |  |
| laya1024_rlcd_advnone / platt | 0.050 | 0.000 | 0.0104 | 0.0013 | 0.001 | 0.0000 |  |  |
| laya1024_rlcd_advnone / platt_em | 0.050 | -0.004 | 0.1307 | 0.1307 | -0.773 | 0.0003 |  |  |
| laya1024_rlcd_advnone / known_prior | 0.050 | 0.000 | 0.0133 | -0.0133 | 0.002 | 0.0000 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |
