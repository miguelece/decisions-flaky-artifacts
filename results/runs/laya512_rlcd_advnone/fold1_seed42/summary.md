| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone / raw | 0.106 | 0.000 | 0.0315 | -0.0315 | -0.025 | 0.0000 | 0.045 [0.009, 0.171] | 0.033 [-0.023, 0.155] |
| laya512_rlcd_advnone / ts | 0.106 | 0.000 | 0.0032 | -0.0032 | 0.017 | 0.0001 |  |  |
| laya512_rlcd_advnone / platt | 0.106 | 0.000 | 0.0180 | 0.0049 | -0.006 | 0.0009 |  |  |
| laya512_rlcd_advnone / platt_em | 0.106 | 0.050 | 0.0987 | 0.0987 | -0.719 | 0.0010 |  |  |
| laya512_rlcd_advnone / known_prior | 0.106 | 0.000 | 0.0312 | -0.0312 | -0.024 | 0.0000 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |
