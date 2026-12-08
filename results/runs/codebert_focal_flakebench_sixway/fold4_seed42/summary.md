| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_focal_flakebench_sixway / raw | 0.138 | 0.149 | 0.2489 | 0.2489 | -2.629 | 0.0014 | 0.045 [-0.069, 0.171] | -0.012 [-0.149, 0.114] |
| codebert_focal_flakebench_sixway / ts | 0.129 | 0.114 | 0.1309 | 0.1309 | -1.695 | 0.0012 |  |  |
| codebert_focal_flakebench_sixway / bcts | 0.173 | 0.000 | 0.0140 | -0.0106 | 0.058 | 0.0021 |  |  |
| codebert_focal_flakebench_sixway / bcts_em | 0.057 | 0.094 | 0.4630 | 0.4630 | -7.161 | 0.0007 |  |  |
| length (T3) | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary (T3) | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.195 | 0.940 | 0.057 | 0.107 | 0.000 | 0.068 | 0.000 |
| ts | 0.195 | 0.940 | 0.057 | 0.107 | 0.000 | 0.068 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.166 | 0.842 | 0.000 | 0.000 | 0.000 | 0.148 | 0.008 |
