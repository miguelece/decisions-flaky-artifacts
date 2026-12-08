| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya8192_rlcd_advnone / raw | 0.050 | -0.009 | 0.0298 | -0.0264 | -0.064 | 0.0000 | -0.011 [-0.039, 0.032] | -0.023 [-0.093, 0.023] |
| laya8192_rlcd_advnone / ts | 0.050 | -0.009 | 0.0161 | 0.0010 | -0.044 | 0.0001 |  |  |
| laya8192_rlcd_advnone / platt | 0.050 | -0.009 | 0.0374 | 0.0100 | -0.132 | 0.0001 |  |  |
| laya8192_rlcd_advnone / platt_em | 0.050 | 0.016 | 0.1318 | 0.1311 | -1.468 | 0.0003 |  |  |
| laya8192_rlcd_advnone / known_prior | 0.050 | -0.009 | 0.0293 | -0.0259 | -0.064 | 0.0000 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |
