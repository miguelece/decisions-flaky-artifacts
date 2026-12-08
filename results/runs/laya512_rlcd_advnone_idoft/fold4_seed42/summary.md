| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_idoft / raw | 0.893 | 0.137 | 0.1341 | 0.1147 | -0.072 | 0.0088 | -0.003 [-0.041, 0.051] | -0.000 [-0.037, 0.038] |
| laya512_rlcd_advnone_idoft / ts | 0.893 | 0.137 | 0.1055 | 0.0659 | -0.033 | 0.0081 |  |  |
| laya512_rlcd_advnone_idoft / platt | 0.893 | 0.099 | 0.1024 | 0.0691 | -0.026 | 0.0077 |  |  |
| laya512_rlcd_advnone_idoft / platt_em | 0.893 | 0.000 | 0.1780 | 0.1780 | -0.217 | 0.0000 |  |  |
| laya512_rlcd_advnone_idoft / known_prior | 0.893 | 0.178 | 0.1315 | 0.1027 | -0.074 | 0.0082 |  |  |
| length | 0.896 | 0.000 | 0.0543 | 0.0389 | 0.001 | 0.0040 | | |
| length+boundary | 0.894 | 0.000 | 0.0507 | 0.0432 | -0.002 | 0.0018 | | |
