| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_sixway_xrf / raw | 0.131 | 0.000 | 0.0249 | -0.0248 | -0.012 | 0.0000 | 0.038 [-0.019, 0.128] | -0.018 [-0.110, 0.070] |
| codebert_ce_sixway_xrf / ts | 0.131 | 0.000 | 0.0006 | 0.0006 | 0.020 | 0.0000 |  |  |
| codebert_ce_sixway_xrf / bcts | 0.125 | -0.004 | 0.0103 | 0.0001 | 0.028 | 0.0016 |  |  |
| codebert_ce_sixway_xrf / bcts_em | 0.033 | 0.000 | 0.9671 | 0.9671 | -29.382 | 0.0000 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.001 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.008 |
