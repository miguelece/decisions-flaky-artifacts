| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| kev4b_balanced / raw | 0.176 | 0.242 | 0.1531 | 0.1531 | -2.314 | 0.0029 | 0.075 [-0.015, 0.162] | -0.048 [-0.237, 0.106] |
| kev4b_balanced / ts | 0.176 | 0.242 | 0.1974 | 0.1974 | -2.300 | 0.0028 |  |  |
| kev4b_balanced / platt | 0.176 | 0.000 | 0.0067 | -0.0055 | 0.064 | 0.0023 |  |  |
| kev4b_balanced / platt_em | 0.176 | 0.000 | 0.0196 | -0.0196 | 0.026 | 0.0007 |  |  |
| kev4b_balanced / known_prior | 0.176 | 0.140 | 0.0255 | 0.0030 | -0.050 | 0.0030 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |
