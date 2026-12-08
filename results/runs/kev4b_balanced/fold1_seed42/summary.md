| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| kev4b_balanced / raw | 0.118 | 0.147 | 0.2711 | 0.2711 | -4.705 | 0.0015 | 0.057 [0.014, 0.251] | 0.045 [-0.010, 0.238] |
| kev4b_balanced / ts | 0.118 | 0.147 | 0.3157 | 0.3157 | -4.363 | 0.0016 |  |  |
| kev4b_balanced / platt | 0.118 | 0.092 | 0.0306 | -0.0001 | -0.094 | 0.0019 |  |  |
| kev4b_balanced / platt_em | 0.118 | 0.103 | 0.0337 | 0.0054 | -0.133 | 0.0018 |  |  |
| kev4b_balanced / known_prior | 0.118 | 0.133 | 0.0660 | 0.0440 | -0.858 | 0.0016 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |
