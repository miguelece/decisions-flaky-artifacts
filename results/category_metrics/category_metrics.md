# Category metrics on saved six-way outputs

> **Superseded (2026-11-02).** BCTS default fit; pooled category AUPRC. Use results/per_category/per_category.md (fix-absent BCTS; pooled and fold-averaged AUPRC) instead.

FlakeBench, pooled over the listed folds; mean ± SD over seeds where there are several. Per-category AUPRC: P(category) with that category's flaky tests against all other tests. Flaky-only macro-F1: argmax over the five flaky categories, flaky tests only. BCTS fitted per fold on validation ids only.

| Model | Seeds / folds | Method | Macro-F1 | Flaky-only macro-F1 | AUPRC async wait | AUPRC concurrency | AUPRC time | AUPRC unordered collections | AUPRC test order dependency | Mean category AUPRC |
|---|---|---|---|---|---|---|---|---|---|---|
| codebert_ce_sixway | 42,43,44 / 1-4 | raw | 0.164 ± 0.000 | 0.221 ± 0.021 | 0.094 ± 0.030 | 0.042 ± 0.014 | 0.007 ± 0.001 | 0.006 ± 0.001 | 0.011 ± 0.002 | 0.032 ± 0.008 |
| codebert_ce_sixway | 42,43,44 / 1-4 | bcts | 0.173 ± 0.006 | 0.144 ± 0.037 | 0.107 ± 0.028 | 0.028 ± 0.008 | 0.006 ± 0.001 | 0.006 ± 0.001 | 0.010 ± 0.001 | 0.031 ± 0.005 |
| codebert_ls_sixway | 42,43,44 / 1-4 | raw | 0.173 ± 0.002 | 0.357 ± 0.046 | 0.070 ± 0.009 | 0.027 ± 0.002 | 0.009 ± 0.001 | 0.009 ± 0.003 | 0.011 ± 0.003 | 0.025 ± 0.002 |
| codebert_ls_sixway | 42,43,44 / 1-4 | bcts | 0.176 ± 0.007 | 0.205 ± 0.041 | 0.085 ± 0.027 | 0.020 ± 0.007 | 0.009 ± 0.001 | 0.008 ± 0.001 | 0.011 ± 0.000 | 0.027 ± 0.007 |
| laya512_ce_sixway | 42 / 1 | raw | 0.185 | 0.594 | 0.122 | 0.045 | 0.005 | 0.006 | 0.030 | 0.042 |
| laya512_ce_sixway | 42 / 1 | bcts | 0.163 | 0.282 | 0.120 | 0.047 | 0.005 | 0.006 | 0.030 | 0.042 |
| clef | zero-shot / 1-4 | raw | 0.254 | 0.688 | 0.126 | 0.137 | 0.058 | 0.089 | 0.033 | 0.089 |
| clef | zero-shot / 1-4 | bcts | 0.179 | 0.490 | 0.121 | 0.061 | 0.071 | 0.073 | 0.019 | 0.069 |
| clef-flash | zero-shot / 1-4 | raw | 0.208 | 0.589 | 0.098 | 0.066 | 0.042 | 0.040 | 0.030 | 0.055 |
| clef-flash | zero-shot / 1-4 | bcts | 0.164 | 0.401 | 0.112 | 0.043 | 0.028 | 0.044 | 0.026 | 0.051 |
| jev | zero-shot / 1-4 | raw | 0.248 | 0.659 | 0.116 | 0.052 | 0.099 | 0.056 | 0.033 | 0.071 |
| jev | zero-shot / 1-4 | bcts | 0.174 | 0.531 | 0.109 | 0.054 | 0.079 | 0.040 | 0.022 | 0.061 |
| base rate | — / 1-4 | — | — | — | 0.0093 | 0.0045 | 0.0040 | 0.0049 | 0.0110 | 0.0067 |
| base rate | — / 1 | — | — | — | 0.0065 | 0.0010 | 0.0020 | 0.0045 | 0.0213 | 0.0070 |

Floors for flaky-only macro-F1 (each test fold uses its own training set):

| Folds | Most common training category | Drawn at training shares (mean ± SD over 1,000 draws) |
|---|---|---|
| folds 1-4 | 0.098 (test order dependency) | 0.181 ± 0.023 |
| fold 1 | 0.151 (test order dependency) | 0.170 ± 0.043 |
