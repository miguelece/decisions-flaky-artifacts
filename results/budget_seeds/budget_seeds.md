# Seed verdicts for the usefulness budget differences

`python scripts/budget_seeds.py`. FlakeBench detection, raw scores. Each cell: model minus baseline, flaky tests found per 100 reviewed at the budget (AUPRC fold-averaged in the last column), seed mean [95% project-clustered interval], then k/3 above / below for fine-tuned models. **Bold** = ahead by the rule (3/3 for fine-tuned models; the single interval for the hosted ones, which answer once).

## Minus Length-only

| Model | Top 1% | Top 5% | Top 10% | AUPRC (fold-avg) |
|---|---|---|---|---|
| CodeBERT CE | +13.3 [+2.1, +24.6] 2/0 | +6.6 [+1.7, +11.1] 2/0 | +1.4 [-0.5, +4.3] 0/0 | **+0.049 [+0.016, +0.107] 3/0** |
| FlakyLens focal | +3.7 [-7.5, +19.5] 0/0 | +5.6 [+0.6, +9.9] 2/0 | +1.7 [-0.2, +4.3] 1/0 | +0.041 [+0.008, +0.095] 2/0 |
| RLCD Laya-512 | +5.3 [-3.3, +14.1] 0/0 | +3.0 [-0.5, +6.0] 0/0 | -0.2 [-1.9, +1.9] 0/0 | +0.013 [-0.006, +0.044] 0/0 |
| CE-only Laya-512 | +6.5 [-2.8, +15.3] 1/0 | +4.1 [-0.1, +7.4] 1/0 | +0.1 [-1.5, +2.2] 0/0 | +0.022 [+0.005, +0.054] 1/0 |
| Kev-4B (binary head) | +13.0 [-0.8, +29.1] 1/0 | **+10.6 [+4.1, +17.4] 3/0** | **+4.6 [+2.0, +7.8] 3/0** | **+0.059 [+0.022, +0.124] 3/0** |
| Kev-4B (six-way head) | +14.6 [+1.7, +27.8] 1/0 | **+10.3 [+5.0, +16.0] 3/0** | **+5.0 [+2.3, +8.4] 3/0** | **+0.076 [+0.041, +0.146] 3/0** |
| Clef (six-way P(flaky)) | **+12.2 [+1.1, +25.2]** | **+10.0 [+3.9, +15.6]** | **+4.0 [+1.1, +7.8]** | **+0.067 [+0.028, +0.127]** |
| Clef-flash (six-way P(flaky)) | +3.7 [-9.2, +16.3] | **+7.1 [+0.7, +11.6]** | +2.7 [+0.0, +5.9] | **+0.034 [+0.003, +0.102]** |
| Jev (six-way P(flaky)) | +9.7 [-1.1, +24.1] | **+9.4 [+3.7, +15.7]** | **+4.9 [+2.1, +8.1]** | **+0.053 [+0.018, +0.118]** |

## Minus Length + surface features

| Model | Top 1% | Top 5% | Top 10% | AUPRC (fold-avg) |
|---|---|---|---|---|
| CodeBERT CE | -2.6 [-16.7, +10.7] 0/0 | +3.2 [-1.6, +7.9] 0/0 | +0.3 [-1.9, +3.1] 0/0 | -0.013 [-0.080, +0.052] 0/0 |
| FlakyLens focal | -12.2 [-25.1, +4.4] 0/0 | +2.2 [-2.8, +6.5] 0/0 | +0.6 [-1.6, +3.2] 0/0 | -0.021 [-0.092, +0.046] 0/0 |
| RLCD Laya-512 | -10.6 [-23.2, +1.6] 0/1 | -0.4 [-4.0, +3.2] 0/0 | -1.3 [-3.2, +0.8] 0/0 | -0.049 [-0.107, -0.005] 0/1 |
| CE-only Laya-512 | -9.3 [-20.7, +1.7] 0/1 | +0.7 [-3.5, +4.5] 0/0 | -1.0 [-2.8, +1.0] 0/0 | -0.040 [-0.090, +0.001] 0/2 |
| Kev-4B (binary head) | -2.8 [-18.6, +15.2] 0/0 | +7.2 [+0.6, +14.0] 1/0 | **+3.5 [+0.7, +6.6] 3/0** | -0.003 [-0.072, +0.070] 0/0 |
| Kev-4B (six-way head) | -1.2 [-14.7, +14.1] 0/0 | **+6.9 [+1.9, +12.9] 3/0** | **+3.9 [+1.1, +7.3] 3/0** | +0.015 [-0.047, +0.083] 0/0 |
| Clef (six-way P(flaky)) | -3.7 [-17.6, +11.1] | **+6.6 [+0.5, +12.2]** | +2.9 [-0.1, +6.4] | +0.006 [-0.065, +0.067] |
| Clef-flash (six-way P(flaky)) | -12.2 [-26.0, +1.2] | +3.7 [-2.7, +8.2] | +1.6 [-1.2, +4.5] | -0.028 [-0.084, +0.040] |
| Jev (six-way P(flaky)) | -6.1 [-20.2, +11.3] | **+6.0 [+0.4, +12.6]** | **+3.9 [+0.8, +6.9]** | -0.009 [-0.080, +0.058] |

## The usefulness sentence that names Jev (FlakeBench top-1, flaky tests, per 100)

| Model | Raw | BCTS |
|---|---|---|
| Kev-4B | 67 [58, 76] | 59 [46, 74] |
| Clef | 71 [63, 79] | 56 [42, 71] |
| Jev | 70 [61, 77] | 61 [54, 70] |

The usefulness sentence now reads with these intervals and says only that the paired differences with Kev-4B include zero (`top_pairs.py`), since "similar" would be an equivalence claim (`equivalence.py`).
