| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| kev4b_sixway / raw | 0.116 | 0.062 | 0.0330 | -0.0301 | -0.025 | 0.0007 | 0.055 [0.018, 0.202] | 0.043 [-0.031, 0.191] |
| kev4b_sixway / ts | 0.113 | 0.045 | 0.0091 | -0.0033 | 0.016 | 0.0019 |  |  |
| kev4b_sixway / bcts | 0.106 | 0.063 | 0.0186 | -0.0045 | -0.031 | 0.0021 |  |  |
| kev4b_sixway / bcts_em | 0.099 | 0.082 | 0.3379 | 0.3378 | -3.572 | 0.0016 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.184 | 0.982 | 0.125 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.184 | 0.982 | 0.125 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.195 | 0.981 | 0.190 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.211 | 0.926 | 0.118 | 0.000 | 0.000 | 0.154 | 0.066 |
