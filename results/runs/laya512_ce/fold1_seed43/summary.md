| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce / raw | 0.114 | 0.000 | 0.0107 | -0.0107 | 0.014 | 0.0006 | 0.053 [0.005, 0.168] | 0.041 [-0.039, 0.141] |
| laya512_ce / ts | 0.114 | 0.000 | 0.0150 | -0.0004 | 0.012 | 0.0008 |  |  |
| laya512_ce / platt | 0.114 | 0.000 | 0.0175 | 0.0011 | 0.007 | 0.0009 |  |  |
| laya512_ce / platt_em | 0.114 | 0.000 | 0.0553 | 0.0536 | -0.233 | 0.0010 |  |  |
| laya512_ce / known_prior | 0.114 | 0.000 | 0.0127 | -0.0091 | 0.014 | 0.0006 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |
