| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce / raw | 0.115 | 0.000 | 0.0198 | -0.0198 | 0.002 | 0.0002 | 0.022 [-0.039, 0.111] | -0.035 [-0.091, 0.006] |
| laya512_ce / ts | 0.115 | 0.000 | 0.0038 | -0.0038 | 0.021 | 0.0003 |  |  |
| laya512_ce / platt | 0.115 | 0.076 | 0.0163 | 0.0026 | -0.019 | 0.0016 |  |  |
| laya512_ce / platt_em | 0.115 | 0.049 | 0.0293 | 0.0291 | -0.144 | 0.0021 |  |  |
| laya512_ce / known_prior | 0.115 | 0.000 | 0.0203 | -0.0203 | 0.000 | 0.0005 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |
