| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_saved / raw | 0.152 | 0.132 | 0.0391 | -0.0125 | -0.178 | 0.0018 | 0.059 [-0.056, 0.227] | 0.002 [-0.144, 0.151] |
| codebert_ce_saved / ts | 0.152 | 0.132 | 0.0195 | 0.0047 | -0.102 | 0.0016 |  |  |
| codebert_ce_saved / platt | 0.152 | 0.000 | 0.0129 | -0.0091 | 0.032 | 0.0010 |  |  |
| codebert_ce_saved / platt_em | 0.152 | 0.000 | 0.0329 | -0.0329 | -0.034 | 0.0000 |  |  |
| codebert_ce_saved / known_prior | 0.152 | 0.132 | 0.0388 | -0.0128 | -0.173 | 0.0018 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |
