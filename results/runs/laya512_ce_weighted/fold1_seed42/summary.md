| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_weighted / raw | 0.065 | 0.000 | 0.0213 | -0.0194 | -0.007 | 0.0000 | 0.004 [-0.027, 0.073] | -0.008 [-0.077, 0.054] |
| laya512_ce_weighted / ts | 0.065 | 0.000 | 0.0057 | -0.0034 | 0.004 | 0.0004 |  |  |
| laya512_ce_weighted / platt | 0.065 | -0.015 | 0.0264 | 0.0059 | -0.109 | 0.0006 |  |  |
| laya512_ce_weighted / platt_em | 0.065 | 0.045 | 0.0761 | 0.0758 | -0.617 | 0.0012 |  |  |
| laya512_ce_weighted / known_prior | 0.065 | 0.000 | 0.0346 | -0.0346 | -0.035 | 0.0000 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |
