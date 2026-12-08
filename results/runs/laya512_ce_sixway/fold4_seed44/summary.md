| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_sixway / raw | 0.068 | 0.000 | 0.0243 | -0.0229 | -0.015 | 0.0000 | -0.024 [-0.072, 0.008] | -0.081 [-0.185, -0.023] |
| laya512_ce_sixway / ts | 0.069 | 0.000 | 0.0038 | 0.0004 | 0.008 | 0.0000 |  |  |
| laya512_ce_sixway / bcts | 0.083 | -0.006 | 0.0100 | 0.0010 | 0.012 | 0.0007 |  |  |
| laya512_ce_sixway / bcts_em | 0.033 | 0.000 | 0.9671 | 0.9671 | -29.382 | 0.0000 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.001 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.008 |
