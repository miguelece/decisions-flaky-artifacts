| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_idoft / raw | 0.873 | 0.000 | 0.1228 | 0.0954 | -0.078 | 0.0069 | -0.023 [-0.068, 0.059] | -0.021 [-0.061, 0.042] |
| laya512_ce_idoft / ts | 0.873 | 0.000 | 0.1195 | 0.0551 | -0.060 | 0.0069 |  |  |
| laya512_ce_idoft / platt | 0.873 | 0.000 | 0.1208 | 0.0536 | -0.064 | 0.0057 |  |  |
| laya512_ce_idoft / platt_em | 0.873 | 0.000 | 0.1692 | 0.1692 | -0.188 | 0.0000 |  |  |
| laya512_ce_idoft / known_prior | 0.873 | 0.108 | 0.1326 | 0.0786 | -0.084 | 0.0079 |  |  |
| length | 0.896 | 0.000 | 0.0543 | 0.0389 | 0.001 | 0.0040 | | |
| length+boundary | 0.894 | 0.000 | 0.0507 | 0.0432 | -0.002 | 0.0018 | | |
