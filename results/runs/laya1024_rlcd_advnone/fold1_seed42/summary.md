| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya1024_rlcd_advnone / raw | 0.093 | 0.000 | 0.0308 | -0.0308 | -0.025 | 0.0000 | 0.032 [-0.020, 0.101] | 0.019 [-0.081, 0.083] |
| laya1024_rlcd_advnone / ts | 0.093 | 0.000 | 0.0022 | -0.0022 | 0.010 | 0.0000 |  |  |
| laya1024_rlcd_advnone / platt | 0.093 | 0.000 | 0.0109 | 0.0035 | 0.011 | 0.0006 |  |  |
| laya1024_rlcd_advnone / platt_em | 0.093 | 0.108 | 0.1466 | 0.1466 | -1.049 | 0.0010 |  |  |
| laya1024_rlcd_advnone / known_prior | 0.093 | 0.000 | 0.0305 | -0.0305 | -0.025 | 0.0000 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |
