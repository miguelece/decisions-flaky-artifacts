# Figures

`python scripts/figures.py`. Every plotted value is in `figures.json` under the figure's key.

| Figure | Source |
|---|---|
| `margins.png` | margins, from `results/statistics/statistics.json` (write-up statistics) |
| `category_auprc.png` | category AUPRC, from `results/per_category/per_category.json` (per-category results) |
| `reliability.png` | reliability, from the saved predictions (the decision and ReproFlake loaders) |
| `prevalence.png` | prevalence, from `results/prevalence/prevalence.json` (prevalence experiment) |
| `risk_coverage.png` | risk-coverage, from `results/decisions/decisions.json` (decision analysis) |

## Reliability, every seed

| Task | Model | Seed | Calibration | ECE raw | ECE calibrated | Bins drawn raw / calibrated |
|---|---|---|---|---|---|---|
| FlakeBench detection, P(flaky) | Kev-4B | 42 | PLATT | 0.031 | 0.009 | 15 / 8 |
| FlakeBench detection, P(flaky) | Kev-4B | 43 | PLATT | 0.036 | 0.011 | 15 / 7 |
| FlakeBench detection, P(flaky) | Kev-4B | 44 | PLATT | 0.034 | 0.009 | 14 / 8 |
| FlakeBench detection, P(flaky) | Jev | zero-shot | PLATT | 0.197 | 0.013 | 15 / 7 |
| ReproFlake four-way, top-label confidence | Kev-4B | 42 | BCTS | 0.244 | 0.119 | 7 / 9 |
| ReproFlake four-way, top-label confidence | Kev-4B | 43 | BCTS | 0.258 | 0.121 | 5 / 10 |
| ReproFlake four-way, top-label confidence | Kev-4B | 44 | BCTS | 0.241 | 0.093 | 6 / 10 |
| ReproFlake four-way, top-label confidence | Jev | zero-shot | BCTS | 0.151 | 0.083 | 10 / 10 |
