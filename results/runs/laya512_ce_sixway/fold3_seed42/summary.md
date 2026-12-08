| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_sixway / raw | 0.132 | -0.006 | 0.0273 | -0.0220 | 0.001 | 0.0016 | 0.031 [-0.044, 0.111] | -0.091 [-0.258, 0.047] |
| laya512_ce_sixway / ts | 0.132 | -0.007 | 0.0088 | 0.0006 | 0.034 | 0.0028 |  |  |
| laya512_ce_sixway / bcts | 0.128 | 0.022 | 0.0078 | 0.0027 | -0.003 | 0.0024 |  |  |
| laya512_ce_sixway / bcts_em | 0.088 | 0.123 | 0.2845 | 0.2845 | -2.998 | 0.0011 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.180 | 0.981 | 0.000 | 0.000 | 0.100 | 0.000 | 0.000 |
| bcts_em | 0.166 | 0.940 | 0.000 | 0.000 | 0.054 | 0.000 | 0.000 |
