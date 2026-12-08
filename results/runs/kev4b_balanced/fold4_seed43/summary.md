| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| kev4b_balanced / raw | 0.079 | 0.147 | 0.4120 | 0.4120 | -6.294 | 0.0011 | -0.013 [-0.077, 0.056] | -0.070 [-0.178, -0.002] |
| kev4b_balanced / ts | 0.079 | 0.147 | 0.4328 | 0.4328 | -6.222 | 0.0009 |  |  |
| kev4b_balanced / platt | 0.079 | -0.010 | 0.0176 | -0.0009 | -0.043 | 0.0008 |  |  |
| kev4b_balanced / platt_em | 0.079 | -0.010 | 0.0176 | -0.0011 | -0.042 | 0.0010 |  |  |
| kev4b_balanced / known_prior | 0.079 | 0.000 | 0.0082 | 0.0082 | -0.008 | 0.0008 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |
