# Hosted models' detection score

> **Superseded (2026-11-02).** Chose Clef's binary score on pooled AUPRC. Use results/clef_score/clef_score.md (one six-way score, project decision 2026-11-01) instead.

FlakeBench, 8210 tests (276 flaky), raw probabilities; difference = six-way P(flaky) minus binary P(flaky) AUPRC, project-clustered paired bootstrap, 1,000 resamples, 95% CI.

| Model | Dataset | AUPRC binary | AUPRC six-way P(flaky) | Difference [95% CI] | Score chosen |
|---|---|---|---|---|---|
| clef | FlakeBench | 0.116 | 0.127 | +0.011 [-0.020, +0.041] | binary |
| clef | IDoFT | — | not asked | — | binary |
| clef-flash | FlakeBench | 0.075 | 0.100 | +0.026 [+0.011, +0.051] | six-way |
| clef-flash | IDoFT | — | not asked | — | binary |
| jev | FlakeBench | 0.100 | 0.130 | +0.030 [+0.009, +0.053] | six-way |
| jev | IDoFT | — | not asked | — | binary |
