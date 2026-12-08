| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_idoft / raw | 0.950 | 0.053 | 0.0976 | 0.0926 | 0.036 | 0.0194 | 0.083 [0.037, 0.129] | 0.094 [0.041, 0.148] |
| laya512_rlcd_advnone_idoft / ts | 0.950 | 0.053 | 0.0368 | 0.0082 | 0.128 | 0.0196 |  |  |
| laya512_rlcd_advnone_idoft / platt | 0.950 | 0.178 | 0.0248 | 0.0002 | 0.137 | 0.0203 |  |  |
| laya512_rlcd_advnone_idoft / platt_em | 0.950 | 0.043 | 0.0480 | 0.0443 | 0.109 | 0.0193 |  |  |
| laya512_rlcd_advnone_idoft / known_prior | 0.950 | 0.053 | 0.1008 | 0.0959 | 0.027 | 0.0199 |  |  |
| length | 0.867 | 0.000 | 0.0207 | -0.0076 | -0.011 | 0.0009 | | |
| length+boundary | 0.856 | 0.000 | 0.0453 | -0.0029 | -0.053 | 0.0014 | | |
