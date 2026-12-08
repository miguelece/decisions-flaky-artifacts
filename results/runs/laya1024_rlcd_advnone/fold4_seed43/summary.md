| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya1024_rlcd_advnone / raw | 0.088 | 0.000 | 0.0212 | -0.0212 | -0.007 | 0.0000 | -0.005 [-0.056, 0.026] | -0.061 [-0.177, 0.004] |
| laya1024_rlcd_advnone / ts | 0.088 | 0.000 | 0.0026 | -0.0025 | 0.012 | 0.0000 |  |  |
| laya1024_rlcd_advnone / platt | 0.088 | -0.004 | 0.0149 | 0.0040 | -0.003 | 0.0009 |  |  |
| laya1024_rlcd_advnone / platt_em | 0.088 | 0.077 | 0.0688 | 0.0685 | -0.403 | 0.0012 |  |  |
| laya1024_rlcd_advnone / known_prior | 0.088 | 0.000 | 0.0216 | -0.0216 | -0.008 | 0.0000 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |
