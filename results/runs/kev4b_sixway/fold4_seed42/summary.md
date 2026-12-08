| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| kev4b_sixway / raw | 0.196 | 0.104 | 0.0265 | -0.0207 | 0.039 | 0.0035 | 0.104 [0.005, 0.304] | 0.047 [-0.083, 0.217] |
| kev4b_sixway / ts | 0.187 | 0.093 | 0.0076 | 0.0017 | 0.066 | 0.0032 |  |  |
| kev4b_sixway / bcts | 0.190 | -0.004 | 0.0095 | -0.0074 | 0.089 | 0.0031 |  |  |
| kev4b_sixway / bcts_em | 0.110 | 0.140 | 0.1687 | 0.1687 | -1.235 | 0.0017 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.206 | 0.983 | 0.071 | 0.182 | 0.000 | 0.000 | 0.000 |
| ts | 0.206 | 0.983 | 0.071 | 0.182 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.193 | 0.975 | 0.000 | 0.000 | 0.182 | 0.000 | 0.000 |
