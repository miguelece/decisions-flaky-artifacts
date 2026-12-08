| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ls_sixway / raw | 0.102 | 0.000 | 0.0383 | 0.0383 | -0.038 | 0.0003 | 0.009 [-0.078, 0.164] | -0.048 [-0.170, 0.100] |
| codebert_ls_sixway / ts | 0.102 | 0.000 | 0.0053 | -0.0034 | 0.004 | 0.0000 |  |  |
| codebert_ls_sixway / bcts | 0.109 | 0.000 | 0.0069 | -0.0048 | 0.006 | 0.0002 |  |  |
| codebert_ls_sixway / bcts_em | 0.091 | 0.000 | 0.0329 | -0.0329 | -0.034 | 0.0000 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
