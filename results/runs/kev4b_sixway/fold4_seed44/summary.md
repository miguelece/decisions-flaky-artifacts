| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| kev4b_sixway / raw | 0.186 | 0.088 | 0.0303 | -0.0205 | -0.021 | 0.0024 | 0.093 [-0.004, 0.275] | 0.037 [-0.090, 0.202] |
| kev4b_sixway / ts | 0.183 | 0.133 | 0.0112 | 0.0000 | 0.034 | 0.0038 |  |  |
| kev4b_sixway / bcts | 0.192 | 0.076 | 0.0135 | -0.0077 | 0.063 | 0.0032 |  |  |
| kev4b_sixway / bcts_em | 0.131 | 0.189 | 0.1652 | 0.1652 | -1.074 | 0.0020 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.189 | 0.981 | 0.154 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.189 | 0.981 | 0.154 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.200 | 0.973 | 0.000 | 0.000 | 0.225 | 0.000 | 0.000 |
