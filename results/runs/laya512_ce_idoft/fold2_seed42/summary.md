| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_idoft / raw | 0.932 | 0.000 | 0.0502 | 0.0187 | 0.057 | 0.0106 | 0.040 [-0.007, 0.118] | 0.063 [-0.012, 0.150] |
| laya512_ce_idoft / ts | 0.932 | 0.000 | 0.0428 | 0.0037 | 0.060 | 0.0140 |  |  |
| laya512_ce_idoft / platt | 0.932 | 0.126 | 0.0610 | -0.0273 | 0.116 | 0.0233 |  |  |
| laya512_ce_idoft / platt_em | 0.932 | 0.171 | 0.4056 | -0.4056 | -1.258 | 0.0209 |  |  |
| laya512_ce_idoft / known_prior | 0.932 | 0.000 | 0.0539 | 0.0294 | 0.050 | 0.0125 |  |  |
| length | 0.892 | 0.000 | 0.0449 | -0.0100 | 0.006 | 0.0021 | | |
| length+boundary | 0.869 | 0.000 | 0.0501 | -0.0011 | -0.003 | 0.0029 | | |
