| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya8192_rlcd_advnone / raw | 0.080 | 0.000 | 0.0213 | -0.0213 | -0.003 | 0.0000 | -0.013 [-0.064, 0.036] | -0.070 [-0.169, -0.007] |
| laya8192_rlcd_advnone / ts | 0.080 | 0.000 | 0.0028 | -0.0028 | 0.018 | 0.0000 |  |  |
| laya8192_rlcd_advnone / platt | 0.080 | 0.000 | 0.0035 | -0.0009 | 0.024 | 0.0007 |  |  |
| laya8192_rlcd_advnone / platt_em | 0.080 | 0.000 | 0.0041 | -0.0030 | 0.024 | 0.0007 |  |  |
| laya8192_rlcd_advnone / known_prior | 0.080 | 0.000 | 0.0218 | -0.0218 | -0.004 | 0.0000 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |
