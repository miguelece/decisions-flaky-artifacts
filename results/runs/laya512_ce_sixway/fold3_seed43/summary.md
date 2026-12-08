| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_sixway / raw | 0.193 | -0.004 | 0.0221 | -0.0152 | 0.082 | 0.0035 | 0.092 [-0.018, 0.201] | -0.031 [-0.233, 0.145] |
| laya512_ce_sixway / ts | 0.191 | 0.101 | 0.0082 | 0.0077 | 0.076 | 0.0030 |  |  |
| laya512_ce_sixway / bcts | 0.206 | 0.000 | 0.0050 | -0.0003 | 0.095 | 0.0031 |  |  |
| laya512_ce_sixway / bcts_em | 0.125 | 0.182 | 0.3767 | 0.3767 | -4.740 | 0.0023 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.151 | 0.884 | 0.000 | 0.000 | 0.000 | 0.022 | 0.000 |
