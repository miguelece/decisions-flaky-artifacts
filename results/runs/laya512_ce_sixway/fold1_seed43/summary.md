| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_sixway / raw | 0.108 | 0.117 | 0.0197 | -0.0099 | 0.009 | 0.0013 | 0.047 [-0.000, 0.220] | 0.034 [-0.038, 0.202] |
| laya512_ce_sixway / ts | 0.108 | 0.117 | 0.0186 | -0.0048 | 0.003 | 0.0015 |  |  |
| laya512_ce_sixway / bcts | 0.105 | 0.117 | 0.0227 | -0.0028 | -0.012 | 0.0013 |  |  |
| laya512_ce_sixway / bcts_em | 0.055 | 0.022 | 0.0855 | 0.0855 | -0.676 | 0.0004 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.162 | 0.971 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
