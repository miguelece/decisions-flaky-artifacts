| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_idoft / raw | 0.944 | 0.115 | 0.1111 | 0.1111 | -0.035 | 0.0088 | 0.048 [0.019, 0.098] | 0.047 [0.014, 0.098] |
| laya512_ce_idoft / ts | 0.944 | 0.115 | 0.0225 | 0.0138 | 0.082 | 0.0108 |  |  |
| laya512_ce_idoft / platt | 0.944 | 0.170 | 0.0286 | 0.0030 | 0.089 | 0.0133 |  |  |
| laya512_ce_idoft / platt_em | 0.944 | 0.202 | 0.2635 | -0.2634 | -0.492 | 0.0129 |  |  |
| laya512_ce_idoft / known_prior | 0.944 | 0.081 | 0.1155 | 0.1155 | -0.047 | 0.0086 |  |  |
| length | 0.896 | 0.000 | 0.0338 | -0.0301 | 0.002 | 0.0019 | | |
| length+boundary | 0.897 | 0.000 | 0.0281 | -0.0220 | 0.015 | 0.0030 | | |
