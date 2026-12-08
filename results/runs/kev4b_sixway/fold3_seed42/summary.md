| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| kev4b_sixway / raw | 0.181 | 0.150 | 0.0280 | -0.0203 | -0.003 | 0.0022 | 0.080 [-0.029, 0.177] | -0.043 [-0.216, 0.103] |
| kev4b_sixway / ts | 0.192 | 0.170 | 0.0137 | 0.0119 | 0.033 | 0.0027 |  |  |
| kev4b_sixway / bcts | 0.209 | 0.000 | 0.0045 | -0.0027 | 0.090 | 0.0032 |  |  |
| kev4b_sixway / bcts_em | 0.078 | 0.082 | 0.2612 | 0.2612 | -3.034 | 0.0008 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.205 | 0.982 | 0.000 | 0.000 | 0.250 | 0.000 | 0.000 |
| ts | 0.205 | 0.982 | 0.000 | 0.000 | 0.250 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.174 | 0.912 | 0.000 | 0.083 | 0.000 | 0.051 | 0.000 |
