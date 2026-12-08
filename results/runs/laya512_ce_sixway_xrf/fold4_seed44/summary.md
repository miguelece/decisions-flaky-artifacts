| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_sixway_xrf / raw | 0.155 | 0.135 | 0.0286 | -0.0228 | 0.003 | 0.0016 | 0.063 [-0.053, 0.224] | 0.006 [-0.153, 0.165] |
| laya512_ce_sixway_xrf / ts | 0.157 | 0.129 | 0.0103 | -0.0006 | 0.027 | 0.0016 |  |  |
| laya512_ce_sixway_xrf / bcts | 0.168 | 0.000 | 0.0083 | -0.0048 | 0.047 | 0.0017 |  |  |
| laya512_ce_sixway_xrf / bcts_em | 0.093 | 0.079 | 0.1792 | 0.1792 | -1.206 | 0.0015 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.178 | 0.966 | 0.000 | 0.000 | 0.101 | 0.000 | 0.000 |
