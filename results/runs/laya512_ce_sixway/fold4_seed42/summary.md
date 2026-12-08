| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_sixway / raw | 0.154 | 0.000 | 0.0247 | -0.0247 | -0.001 | 0.0000 | 0.061 [-0.007, 0.213] | 0.005 [-0.105, 0.136] |
| laya512_ce_sixway / ts | 0.157 | 0.000 | 0.0106 | -0.0034 | 0.043 | 0.0018 |  |  |
| laya512_ce_sixway / bcts | 0.171 | 0.000 | 0.0115 | -0.0065 | 0.073 | 0.0033 |  |  |
| laya512_ce_sixway / bcts_em | 0.121 | 0.116 | 0.1274 | 0.1274 | -0.666 | 0.0018 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.164 | 0.981 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
