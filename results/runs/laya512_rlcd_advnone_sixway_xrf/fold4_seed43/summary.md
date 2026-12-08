| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_sixway_xrf / raw | 0.170 | 0.081 | 0.0217 | -0.0170 | 0.048 | 0.0028 | 0.078 [-0.016, 0.230] | 0.021 [-0.116, 0.155] |
| laya512_rlcd_advnone_sixway_xrf / ts | 0.171 | 0.040 | 0.0125 | -0.0029 | 0.063 | 0.0030 |  |  |
| laya512_rlcd_advnone_sixway_xrf / bcts | 0.173 | 0.000 | 0.0094 | -0.0078 | 0.072 | 0.0025 |  |  |
| laya512_rlcd_advnone_sixway_xrf / bcts_em | 0.104 | 0.133 | 0.2191 | 0.2191 | -1.753 | 0.0014 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.174 | 0.946 | 0.000 | 0.000 | 0.101 | 0.000 | 0.000 |
