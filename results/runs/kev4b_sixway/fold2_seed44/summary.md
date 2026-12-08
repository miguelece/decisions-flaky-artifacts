| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| kev4b_sixway / raw | 0.120 | 0.000 | 0.0269 | -0.0212 | -0.000 | 0.0009 | 0.036 [0.005, 0.147] | -0.019 [-0.132, 0.107] |
| kev4b_sixway / ts | 0.124 | -0.004 | 0.0155 | -0.0048 | 0.021 | 0.0021 |  |  |
| kev4b_sixway / bcts | 0.138 | -0.009 | 0.0150 | -0.0055 | 0.030 | 0.0026 |  |  |
| kev4b_sixway / bcts_em | 0.128 | -0.009 | 0.0185 | -0.0025 | 0.012 | 0.0020 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
