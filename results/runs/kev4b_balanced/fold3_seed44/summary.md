| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| kev4b_balanced / raw | 0.193 | 0.189 | 0.3175 | 0.3175 | -5.789 | 0.0028 | 0.092 [-0.017, 0.212] | -0.030 [-0.234, 0.156] |
| kev4b_balanced / ts | 0.193 | 0.189 | 0.3564 | 0.3564 | -5.124 | 0.0029 |  |  |
| kev4b_balanced / platt | 0.193 | 0.000 | 0.0100 | -0.0029 | 0.075 | 0.0027 |  |  |
| kev4b_balanced / platt_em | 0.193 | 0.119 | 0.0617 | 0.0617 | -0.084 | 0.0030 |  |  |
| kev4b_balanced / known_prior | 0.193 | 0.222 | 0.0353 | 0.0353 | -0.170 | 0.0032 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |
