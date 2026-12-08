| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_sixway_xrf / raw | 0.177 | 0.000 | 0.0226 | -0.0218 | 0.059 | 0.0026 | 0.076 [-0.003, 0.157] | -0.047 [-0.204, 0.061] |
| laya512_rlcd_advnone_sixway_xrf / ts | 0.172 | -0.006 | 0.0087 | 0.0071 | 0.078 | 0.0033 |  |  |
| laya512_rlcd_advnone_sixway_xrf / bcts | 0.175 | 0.000 | 0.0085 | -0.0004 | 0.081 | 0.0030 |  |  |
| laya512_rlcd_advnone_sixway_xrf / bcts_em | 0.133 | 0.071 | 0.5638 | 0.5638 | -10.215 | 0.0023 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.058 | 0.340 | 0.000 | 0.000 | 0.010 | 0.000 | 0.000 |
