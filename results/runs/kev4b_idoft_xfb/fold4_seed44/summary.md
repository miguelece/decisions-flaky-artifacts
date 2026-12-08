| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| kev4b_idoft_xfb / raw | 0.968 | 0.118 | 0.1404 | 0.1295 | 0.001 | 0.0409 | 0.072 [0.011, 0.133] | 0.075 [0.008, 0.144] |
| kev4b_idoft_xfb / ts | 0.968 | 0.118 | 0.1074 | 0.0901 | 0.112 | 0.0507 |  |  |
| kev4b_idoft_xfb / platt | 0.968 | 0.167 | 0.0962 | 0.0780 | 0.149 | 0.0516 |  |  |
| kev4b_idoft_xfb / platt_em | 0.968 | 0.141 | 0.1608 | 0.1604 | -0.119 | 0.0053 |  |  |
| kev4b_idoft_xfb / known_prior | 0.968 | 0.118 | 0.1328 | 0.1197 | 0.035 | 0.0514 |  |  |
| length | 0.896 | 0.000 | 0.0543 | 0.0389 | 0.001 | 0.0040 | | |
| length+boundary | 0.894 | 0.000 | 0.0507 | 0.0432 | -0.002 | 0.0018 | | |
