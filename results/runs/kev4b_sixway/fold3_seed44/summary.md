| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| kev4b_sixway / raw | 0.263 | 0.248 | 0.0260 | -0.0178 | 0.082 | 0.0047 | 0.162 [0.033, 0.264] | 0.040 [-0.173, 0.181] |
| kev4b_sixway / ts | 0.278 | 0.216 | 0.0133 | 0.0096 | 0.104 | 0.0058 |  |  |
| kev4b_sixway / bcts | 0.277 | 0.000 | 0.0081 | -0.0036 | 0.121 | 0.0046 |  |  |
| kev4b_sixway / bcts_em | 0.098 | 0.109 | 0.2445 | 0.2445 | -2.559 | 0.0011 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.267 | 0.984 | 0.074 | 0.000 | 0.545 | 0.000 | 0.000 |
| ts | 0.267 | 0.984 | 0.074 | 0.000 | 0.545 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.184 | 0.921 | 0.000 | 0.118 | 0.000 | 0.067 | 0.000 |
