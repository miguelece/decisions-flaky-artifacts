| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_sixway / raw | 0.095 | 0.000 | 0.0293 | -0.0293 | -0.020 | 0.0000 | -0.006 [-0.081, 0.031] | -0.128 [-0.273, -0.026] |
| laya512_rlcd_advnone_sixway / ts | 0.101 | 0.000 | 0.0117 | -0.0089 | 0.024 | 0.0010 |  |  |
| laya512_rlcd_advnone_sixway / bcts | 0.095 | 0.000 | 0.0129 | -0.0072 | 0.013 | 0.0008 |  |  |
| laya512_rlcd_advnone_sixway / bcts_em | 0.083 | 0.005 | 0.0186 | 0.0117 | -0.154 | 0.0005 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.173 | 0.978 | 0.000 | 0.000 | 0.061 | 0.000 | 0.000 |
