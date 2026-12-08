| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| kev4b_sixway / raw | 0.111 | 0.053 | 0.0329 | -0.0192 | -0.076 | 0.0014 | 0.027 [-0.010, 0.172] | -0.028 [-0.108, 0.100] |
| kev4b_sixway / ts | 0.114 | 0.042 | 0.0185 | 0.0001 | -0.060 | 0.0017 |  |  |
| kev4b_sixway / bcts | 0.129 | 0.047 | 0.0214 | -0.0039 | -0.043 | 0.0026 |  |  |
| kev4b_sixway / bcts_em | 0.103 | 0.042 | 0.0386 | 0.0384 | -0.190 | 0.0018 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.177 | 0.981 | 0.080 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.177 | 0.981 | 0.080 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.177 | 0.980 | 0.083 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.178 | 0.977 | 0.091 | 0.000 | 0.000 | 0.000 | 0.000 |
