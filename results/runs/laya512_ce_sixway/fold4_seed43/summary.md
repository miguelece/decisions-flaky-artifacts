| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_sixway / raw | 0.103 | -0.004 | 0.0242 | -0.0169 | -0.004 | 0.0013 | 0.010 [-0.064, 0.148] | -0.046 [-0.152, 0.086] |
| laya512_ce_sixway / ts | 0.103 | -0.004 | 0.0060 | 0.0035 | 0.006 | 0.0017 |  |  |
| laya512_ce_sixway / bcts | 0.123 | -0.004 | 0.0063 | -0.0017 | 0.033 | 0.0011 |  |  |
| laya512_ce_sixway / bcts_em | 0.087 | 0.116 | 0.1121 | 0.1121 | -0.920 | 0.0017 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.177 | 0.961 | 0.000 | 0.000 | 0.101 | 0.000 | 0.000 |
