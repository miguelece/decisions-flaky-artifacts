| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_sixway / raw | 0.148 | 0.000 | 0.0159 | -0.0142 | 0.059 | 0.0023 | 0.047 [-0.017, 0.112] | -0.076 [-0.239, 0.048] |
| laya512_rlcd_advnone_sixway / ts | 0.150 | 0.000 | 0.0080 | 0.0044 | 0.066 | 0.0029 |  |  |
| laya512_rlcd_advnone_sixway / bcts | 0.157 | 0.000 | 0.0085 | -0.0033 | 0.070 | 0.0025 |  |  |
| laya512_rlcd_advnone_sixway / bcts_em | 0.092 | 0.032 | 0.5522 | 0.5522 | -9.725 | 0.0010 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.073 | 0.250 | 0.000 | 0.174 | 0.000 | 0.012 | 0.000 |
