| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ls_sixway / raw | 0.172 | 0.000 | 0.0474 | 0.0440 | -0.008 | 0.0017 | 0.071 [-0.007, 0.221] | -0.051 [-0.217, 0.120] |
| codebert_ls_sixway / ts | 0.170 | 0.000 | 0.0048 | -0.0044 | 0.034 | 0.0013 |  |  |
| codebert_ls_sixway / bcts | 0.168 | 0.123 | 0.0151 | 0.0105 | -0.103 | 0.0035 |  |  |
| codebert_ls_sixway / bcts_em | 0.155 | 0.000 | 0.8211 | 0.8211 | -21.368 | 0.0024 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.191 | 0.979 | 0.170 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.009 | 0.000 | 0.000 | 0.000 | 0.041 | 0.011 | 0.000 |
