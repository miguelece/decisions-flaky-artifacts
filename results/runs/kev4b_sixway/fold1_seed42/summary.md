| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| kev4b_sixway / raw | 0.123 | 0.100 | 0.0307 | -0.0203 | -0.049 | 0.0020 | 0.061 [0.020, 0.124] | 0.049 [-0.030, 0.116] |
| kev4b_sixway / ts | 0.121 | 0.096 | 0.0150 | 0.0068 | -0.017 | 0.0021 |  |  |
| kev4b_sixway / bcts | 0.117 | 0.114 | 0.0148 | -0.0037 | 0.011 | 0.0017 |  |  |
| kev4b_sixway / bcts_em | 0.077 | 0.043 | 0.2250 | 0.2250 | -1.789 | 0.0009 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.176 | 0.980 | 0.074 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.176 | 0.980 | 0.074 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.177 | 0.980 | 0.080 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.189 | 0.965 | 0.000 | 0.000 | 0.000 | 0.167 | 0.000 |
