| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ls_sixway / raw | 0.072 | 0.000 | 0.0337 | 0.0332 | -0.027 | 0.0002 | 0.011 [-0.041, 0.142] | -0.001 [-0.078, 0.121] |
| codebert_ls_sixway / ts | 0.072 | 0.000 | 0.0068 | -0.0061 | 0.005 | 0.0005 |  |  |
| codebert_ls_sixway / bcts | 0.073 | 0.039 | 0.0190 | -0.0083 | -0.023 | 0.0005 |  |  |
| codebert_ls_sixway / bcts_em | 0.070 | 0.000 | 0.0352 | -0.0352 | -0.037 | 0.0000 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
