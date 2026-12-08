| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_sixway / raw | 0.104 | 0.000 | 0.0314 | -0.0314 | -0.021 | 0.0009 | 0.043 [-0.027, 0.248] | 0.030 [-0.041, 0.227] |
| codebert_ce_sixway / ts | 0.104 | 0.000 | 0.0056 | -0.0055 | 0.016 | 0.0011 |  |  |
| codebert_ce_sixway / bcts | 0.106 | 0.108 | 0.0234 | -0.0038 | -0.022 | 0.0018 |  |  |
| codebert_ce_sixway / bcts_em | 0.101 | 0.125 | 0.0684 | 0.0677 | -0.179 | 0.0017 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.219 | 0.982 | 0.333 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.163 | 0.981 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
