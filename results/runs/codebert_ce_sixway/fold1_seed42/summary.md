| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_sixway / raw | 0.095 | 0.000 | 0.0296 | -0.0296 | -0.011 | 0.0006 | 0.034 [-0.027, 0.215] | 0.022 [-0.046, 0.196] |
| codebert_ce_sixway / ts | 0.095 | 0.000 | 0.0135 | -0.0084 | 0.011 | 0.0008 |  |  |
| codebert_ce_sixway / bcts | 0.096 | 0.088 | 0.0217 | -0.0073 | -0.020 | 0.0011 |  |  |
| codebert_ce_sixway / bcts_em | 0.095 | 0.000 | 0.0318 | -0.0318 | -0.022 | 0.0005 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
