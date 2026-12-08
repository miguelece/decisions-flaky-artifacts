| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_focal_flakebench_sixway / raw | 0.118 | 0.175 | 0.2846 | 0.2846 | -3.237 | 0.0017 | 0.026 [-0.064, 0.198] | -0.031 [-0.157, 0.120] |
| codebert_focal_flakebench_sixway / ts | 0.103 | 0.143 | 0.1566 | 0.1566 | -2.066 | 0.0015 |  |  |
| codebert_focal_flakebench_sixway / bcts | 0.198 | 0.000 | 0.0137 | -0.0133 | 0.077 | 0.0025 |  |  |
| codebert_focal_flakebench_sixway / bcts_em | 0.044 | 0.056 | 0.4144 | 0.4144 | -6.006 | 0.0004 |  |  |
| length (T3) | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary (T3) | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.217 | 0.938 | 0.214 | 0.077 | 0.000 | 0.071 | 0.000 |
| ts | 0.217 | 0.938 | 0.214 | 0.077 | 0.000 | 0.071 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.167 | 0.893 | 0.000 | 0.000 | 0.000 | 0.093 | 0.018 |
