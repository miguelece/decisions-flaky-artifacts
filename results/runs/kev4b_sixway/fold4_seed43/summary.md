| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| kev4b_sixway / raw | 0.153 | 0.117 | 0.0283 | -0.0141 | -0.009 | 0.0031 | 0.060 [-0.030, 0.234] | 0.004 [-0.118, 0.157] |
| kev4b_sixway / ts | 0.153 | 0.093 | 0.0138 | 0.0056 | -0.007 | 0.0035 |  |  |
| kev4b_sixway / bcts | 0.158 | 0.000 | 0.0113 | -0.0078 | 0.060 | 0.0025 |  |  |
| kev4b_sixway / bcts_em | 0.104 | 0.070 | 0.1170 | 0.1170 | -0.921 | 0.0016 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.256 | 0.982 | 0.108 | 0.444 | 0.000 | 0.000 | 0.000 |
| ts | 0.256 | 0.982 | 0.108 | 0.444 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.177 | 0.955 | 0.000 | 0.000 | 0.108 | 0.000 | 0.000 |
