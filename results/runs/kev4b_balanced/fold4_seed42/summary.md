| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| kev4b_balanced / raw | 0.147 | 0.176 | 0.2710 | 0.2710 | -4.339 | 0.0026 | 0.054 [-0.017, 0.169] | -0.003 [-0.113, 0.099] |
| kev4b_balanced / ts | 0.147 | 0.176 | 0.3131 | 0.3131 | -4.245 | 0.0029 |  |  |
| kev4b_balanced / platt | 0.147 | 0.000 | 0.0105 | -0.0033 | 0.062 | 0.0027 |  |  |
| kev4b_balanced / platt_em | 0.147 | 0.000 | 0.0233 | -0.0233 | 0.025 | 0.0017 |  |  |
| kev4b_balanced / known_prior | 0.147 | 0.188 | 0.0282 | 0.0173 | -0.103 | 0.0036 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |
