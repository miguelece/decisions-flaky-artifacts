| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_sixway / raw | 0.097 | 0.090 | 0.0349 | -0.0244 | -0.049 | 0.0013 | 0.036 [-0.030, 0.245] | 0.024 [-0.044, 0.220] |
| codebert_ce_sixway / ts | 0.097 | 0.103 | 0.0188 | -0.0032 | -0.069 | 0.0009 |  |  |
| codebert_ce_sixway / bcts | 0.098 | 0.092 | 0.0215 | -0.0025 | -0.090 | 0.0014 |  |  |
| codebert_ce_sixway / bcts_em | 0.097 | 0.090 | 0.0627 | 0.0626 | -0.198 | 0.0009 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.209 | 0.980 | 0.276 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.163 | 0.977 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
