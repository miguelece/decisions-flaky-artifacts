| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_idoft_xfb / raw | 0.958 | 0.084 | 0.0794 | 0.0702 | 0.104 | 0.0272 | 0.066 [0.025, 0.133] | 0.089 [0.021, 0.168] |
| laya512_ce_idoft_xfb / ts | 0.958 | 0.084 | 0.0458 | 0.0089 | 0.170 | 0.0289 |  |  |
| laya512_ce_idoft_xfb / platt | 0.958 | 0.110 | 0.0386 | -0.0000 | 0.178 | 0.0272 |  |  |
| laya512_ce_idoft_xfb / platt_em | 0.958 | 0.157 | 0.0444 | -0.0171 | 0.178 | 0.0293 |  |  |
| laya512_ce_idoft_xfb / known_prior | 0.958 | 0.084 | 0.0846 | 0.0757 | 0.091 | 0.0304 |  |  |
| length | 0.892 | 0.000 | 0.0449 | -0.0100 | 0.006 | 0.0021 | | |
| length+boundary | 0.869 | 0.000 | 0.0501 | -0.0011 | -0.003 | 0.0029 | | |
