| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| kev4b_balanced / raw | 0.132 | 0.130 | 0.3007 | 0.3007 | -5.618 | 0.0022 | 0.048 [0.022, 0.105] | -0.007 [-0.125, 0.080] |
| kev4b_balanced / ts | 0.132 | 0.130 | 0.3513 | 0.3513 | -4.799 | 0.0020 |  |  |
| kev4b_balanced / platt | 0.132 | 0.000 | 0.0179 | -0.0065 | 0.050 | 0.0025 |  |  |
| kev4b_balanced / platt_em | 0.132 | 0.000 | 0.0270 | -0.0270 | 0.003 | 0.0003 |  |  |
| kev4b_balanced / known_prior | 0.132 | 0.182 | 0.0464 | 0.0337 | -0.243 | 0.0029 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |
