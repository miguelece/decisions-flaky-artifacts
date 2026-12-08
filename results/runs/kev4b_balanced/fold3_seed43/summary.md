| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| kev4b_balanced / raw | 0.174 | 0.236 | 0.2552 | 0.2552 | -3.678 | 0.0031 | 0.073 [-0.021, 0.210] | -0.050 [-0.241, 0.156] |
| kev4b_balanced / ts | 0.174 | 0.236 | 0.2738 | 0.2738 | -3.645 | 0.0031 |  |  |
| kev4b_balanced / platt | 0.174 | 0.000 | 0.0096 | -0.0041 | 0.068 | 0.0021 |  |  |
| kev4b_balanced / platt_em | 0.174 | 0.000 | 0.0275 | 0.0253 | 0.058 | 0.0026 |  |  |
| kev4b_balanced / known_prior | 0.174 | 0.000 | 0.0066 | -0.0014 | 0.083 | 0.0028 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |
