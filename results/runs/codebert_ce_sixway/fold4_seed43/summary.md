| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_sixway / raw | 0.170 | 0.000 | 0.0296 | -0.0296 | -0.017 | 0.0000 | 0.078 [-0.041, 0.244] | 0.021 [-0.125, 0.162] |
| codebert_ce_sixway / ts | 0.171 | 0.000 | 0.0044 | -0.0043 | 0.039 | 0.0013 |  |  |
| codebert_ce_sixway / bcts | 0.179 | 0.000 | 0.0106 | -0.0060 | 0.059 | 0.0020 |  |  |
| codebert_ce_sixway / bcts_em | 0.165 | 0.000 | 0.0276 | -0.0276 | -0.006 | 0.0000 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
