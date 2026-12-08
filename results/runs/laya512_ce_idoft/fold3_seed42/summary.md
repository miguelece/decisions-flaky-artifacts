| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_idoft / raw | 0.947 | 0.113 | 0.0907 | 0.0883 | 0.006 | 0.0085 | 0.080 [0.040, 0.119] | 0.091 [0.045, 0.139] |
| laya512_ce_idoft / ts | 0.947 | 0.113 | 0.0545 | 0.0089 | 0.080 | 0.0161 |  |  |
| laya512_ce_idoft / platt | 0.947 | 0.210 | 0.0763 | 0.0030 | 0.072 | 0.0180 |  |  |
| laya512_ce_idoft / platt_em | 0.947 | 0.113 | 0.0651 | 0.0616 | 0.045 | 0.0155 |  |  |
| laya512_ce_idoft / known_prior | 0.947 | 0.113 | 0.0936 | 0.0919 | 0.001 | 0.0094 |  |  |
| length | 0.867 | 0.000 | 0.0207 | -0.0076 | -0.011 | 0.0009 | | |
| length+boundary | 0.856 | 0.000 | 0.0453 | -0.0029 | -0.053 | 0.0014 | | |
