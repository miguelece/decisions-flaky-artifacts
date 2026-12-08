| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ls_sixway / raw | 0.051 | 0.066 | 0.0606 | 0.0602 | -0.432 | 0.0010 | -0.010 [-0.044, 0.148] | -0.022 [-0.078, 0.117] |
| codebert_ls_sixway / ts | 0.051 | 0.050 | 0.0283 | 0.0084 | -0.371 | 0.0014 |  |  |
| codebert_ls_sixway / bcts | 0.071 | 0.039 | 0.0184 | -0.0009 | -0.104 | 0.0014 |  |  |
| codebert_ls_sixway / bcts_em | 0.040 | 0.041 | 0.1919 | 0.1919 | -1.318 | 0.0003 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.184 | 0.973 | 0.129 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.184 | 0.973 | 0.129 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.195 | 0.981 | 0.190 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.162 | 0.972 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
