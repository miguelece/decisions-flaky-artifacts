| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_sixway / raw | 0.100 | 0.039 | 0.0321 | -0.0196 | -0.061 | 0.0026 | 0.039 [0.006, 0.143] | 0.027 [-0.045, 0.130] |
| laya512_ce_sixway / ts | 0.101 | 0.032 | 0.0174 | 0.0019 | -0.043 | 0.0020 |  |  |
| laya512_ce_sixway / bcts | 0.100 | 0.033 | 0.0160 | 0.0009 | -0.034 | 0.0021 |  |  |
| laya512_ce_sixway / bcts_em | 0.067 | 0.073 | 0.2815 | 0.2815 | -2.743 | 0.0006 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.185 | 0.978 | 0.133 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.185 | 0.978 | 0.133 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.163 | 0.978 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.161 | 0.964 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
