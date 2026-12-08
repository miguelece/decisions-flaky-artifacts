| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ls_sixway / raw | 0.132 | 0.000 | 0.0358 | 0.0358 | -0.024 | 0.0007 | 0.040 [-0.012, 0.133] | -0.017 [-0.109, 0.067] |
| codebert_ls_sixway / ts | 0.132 | 0.000 | 0.0021 | -0.0020 | 0.010 | 0.0000 |  |  |
| codebert_ls_sixway / bcts | 0.134 | -0.004 | 0.0129 | -0.0005 | 0.026 | 0.0014 |  |  |
| codebert_ls_sixway / bcts_em | 0.033 | 0.000 | 0.9671 | 0.9671 | -29.382 | 0.0000 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.001 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.008 |
