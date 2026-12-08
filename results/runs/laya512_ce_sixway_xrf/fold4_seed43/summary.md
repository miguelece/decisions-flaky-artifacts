| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_sixway_xrf / raw | 0.149 | 0.040 | 0.0245 | -0.0129 | 0.008 | 0.0023 | 0.057 [-0.040, 0.253] | 0.000 [-0.136, 0.179] |
| laya512_ce_sixway_xrf / ts | 0.154 | 0.098 | 0.0107 | 0.0029 | 0.018 | 0.0028 |  |  |
| laya512_ce_sixway_xrf / bcts | 0.176 | 0.000 | 0.0115 | -0.0058 | 0.060 | 0.0027 |  |  |
| laya512_ce_sixway_xrf / bcts_em | 0.118 | 0.120 | 0.1956 | 0.1956 | -1.400 | 0.0015 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.182 | 0.974 | 0.000 | 0.000 | 0.118 | 0.000 | 0.000 |
