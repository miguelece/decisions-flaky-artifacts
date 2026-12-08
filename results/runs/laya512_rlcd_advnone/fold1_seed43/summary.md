| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone / raw | 0.081 | 0.000 | 0.0246 | -0.0246 | -0.010 | 0.0000 | 0.020 [-0.023, 0.129] | 0.008 [-0.075, 0.111] |
| laya512_rlcd_advnone / ts | 0.082 | 0.000 | 0.0081 | -0.0030 | 0.004 | 0.0002 |  |  |
| laya512_rlcd_advnone / platt | 0.081 | 0.000 | 0.0210 | -0.0002 | -0.007 | 0.0002 |  |  |
| laya512_rlcd_advnone / platt_em | 0.081 | 0.000 | 0.0433 | 0.0319 | -0.119 | 0.0004 |  |  |
| laya512_rlcd_advnone / known_prior | 0.081 | 0.000 | 0.0239 | -0.0239 | -0.009 | 0.0000 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |
