| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya8192_rlcd_advnone / raw | 0.067 | 0.000 | 0.0040 | 0.0021 | 0.006 | 0.0002 | 0.006 [-0.038, 0.035] | -0.006 [-0.098, 0.031] |
| laya8192_rlcd_advnone / ts | 0.067 | 0.000 | 0.0036 | 0.0003 | 0.007 | 0.0003 |  |  |
| laya8192_rlcd_advnone / platt | 0.067 | 0.000 | 0.0198 | 0.0055 | -0.013 | 0.0003 |  |  |
| laya8192_rlcd_advnone / platt_em | 0.067 | 0.060 | 0.1504 | 0.1504 | -1.322 | 0.0005 |  |  |
| laya8192_rlcd_advnone / known_prior | 0.067 | 0.000 | 0.0067 | 0.0046 | 0.004 | 0.0002 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |
