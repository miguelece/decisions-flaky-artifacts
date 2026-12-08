| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_sixway / raw | 0.123 | 0.000 | 0.0277 | -0.0274 | 0.007 | 0.0014 | 0.039 [0.011, 0.139] | -0.016 [-0.109, 0.074] |
| laya512_ce_sixway / ts | 0.124 | 0.000 | 0.0151 | -0.0097 | 0.037 | 0.0014 |  |  |
| laya512_ce_sixway / bcts | 0.123 | 0.100 | 0.0171 | -0.0078 | 0.033 | 0.0016 |  |  |
| laya512_ce_sixway / bcts_em | 0.124 | 0.000 | 0.0268 | -0.0247 | 0.019 | 0.0018 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.181 | 0.983 | 0.105 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
