| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| kev4b_sixway / raw | 0.249 | 0.191 | 0.0251 | -0.0196 | 0.071 | 0.0047 | 0.148 [0.028, 0.236] | 0.026 [-0.179, 0.162] |
| kev4b_sixway / ts | 0.258 | 0.240 | 0.0092 | 0.0081 | 0.106 | 0.0046 |  |  |
| kev4b_sixway / bcts | 0.266 | 0.119 | 0.0062 | -0.0035 | 0.113 | 0.0039 |  |  |
| kev4b_sixway / bcts_em | 0.080 | 0.083 | 0.2156 | 0.2156 | -2.231 | 0.0009 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.236 | 0.983 | 0.071 | 0.000 | 0.364 | 0.000 | 0.000 |
| ts | 0.236 | 0.983 | 0.071 | 0.000 | 0.364 | 0.000 | 0.000 |
| bcts | 0.201 | 0.984 | 0.000 | 0.000 | 0.222 | 0.000 | 0.000 |
| bcts_em | 0.238 | 0.936 | 0.000 | 0.074 | 0.364 | 0.056 | 0.000 |
