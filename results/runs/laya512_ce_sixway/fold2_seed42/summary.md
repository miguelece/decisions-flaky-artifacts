| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_sixway / raw | 0.087 | -0.006 | 0.0339 | -0.0276 | -0.059 | 0.0003 | 0.003 [-0.020, 0.056] | -0.052 [-0.148, 0.022] |
| laya512_ce_sixway / ts | 0.090 | -0.008 | 0.0156 | -0.0061 | -0.029 | 0.0007 |  |  |
| laya512_ce_sixway / bcts | 0.101 | 0.027 | 0.0231 | -0.0006 | -0.176 | 0.0017 |  |  |
| laya512_ce_sixway / bcts_em | 0.103 | 0.038 | 0.0236 | 0.0030 | -0.231 | 0.0023 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.171 | 0.977 | 0.048 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.169 | 0.976 | 0.040 | 0.000 | 0.000 | 0.000 | 0.000 |
