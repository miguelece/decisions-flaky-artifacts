| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_idoft_xfb / raw | 0.917 | 0.197 | 0.1390 | 0.1190 | -0.080 | 0.0091 | 0.021 [-0.004, 0.061] | 0.024 [-0.001, 0.059] |
| laya512_ce_idoft_xfb / ts | 0.917 | 0.197 | 0.1121 | 0.0698 | -0.026 | 0.0079 |  |  |
| laya512_ce_idoft_xfb / platt | 0.917 | 0.204 | 0.1109 | 0.0704 | -0.025 | 0.0077 |  |  |
| laya512_ce_idoft_xfb / platt_em | 0.917 | 0.000 | 0.1780 | 0.1780 | -0.217 | 0.0000 |  |  |
| laya512_ce_idoft_xfb / known_prior | 0.917 | 0.164 | 0.1397 | 0.1086 | -0.083 | 0.0090 |  |  |
| length | 0.896 | 0.000 | 0.0543 | 0.0389 | 0.001 | 0.0040 | | |
| length+boundary | 0.894 | 0.000 | 0.0507 | 0.0432 | -0.002 | 0.0018 | | |
