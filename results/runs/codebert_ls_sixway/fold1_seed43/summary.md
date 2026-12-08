| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ls_sixway / raw | 0.060 | 0.063 | 0.0486 | 0.0486 | -0.112 | 0.0006 | -0.001 [-0.032, 0.112] | -0.014 [-0.072, 0.092] |
| codebert_ls_sixway / ts | 0.060 | 0.062 | 0.0143 | -0.0065 | -0.022 | 0.0004 |  |  |
| codebert_ls_sixway / bcts | 0.059 | 0.048 | 0.0259 | -0.0022 | -0.153 | 0.0012 |  |  |
| codebert_ls_sixway / bcts_em | 0.063 | 0.051 | 0.1630 | 0.1630 | -0.944 | 0.0007 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.184 | 0.978 | 0.125 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.162 | 0.974 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
