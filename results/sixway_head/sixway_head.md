# Kev-4B's six-way head against the surface baseline

`python scripts/sixway_head.py`. FlakeBench detection, raw P(flaky); each head is the mean over seeds 42-44; difference = head minus baseline, paired on the same 1,000 project resamples, 95% interval; k/3 = seeds whose own interval is above / below zero. The binary head stays primary unless the six-way head clears 3/3 against length + surface features (project decision, 2026-11-01).

## Kev-4B (six-way head)

| Statistic | Baseline | Head | Baseline value | Difference [95% CI] | k/3 above / below |
|---|---|---|---|---|---|
| AUPRC, fold-averaged (ranking) | Length-only | 0.161 | 0.085 | +0.076 [+0.041, +0.146] | 3 / 0 |
| AUPRC, pooled | Length-only | 0.152 | 0.075 | +0.077 [+0.042, +0.130] | 3 / 0 |
| Top 1%: flaky per 100 reviewed | Length-only | 24.4 | 9.7 | +14.6 [+1.7, +27.8] | 1 / 0 |
| Top 5%: flaky per 100 reviewed | Length-only | 19.1 | 8.8 | +10.3 [+5.0, +16.0] | 3 / 0 |
| Top 10%: flaky per 100 reviewed | Length-only | 14.7 | 9.7 | +5.0 [+2.3, +8.4] | 3 / 0 |
| AUPRC, fold-averaged (ranking) | Length + surface features | 0.161 | 0.146 | +0.015 [-0.047, +0.083] | 0 / 0 |
| AUPRC, pooled | Length + surface features | 0.152 | 0.133 | +0.019 [-0.047, +0.080] | 0 / 0 |
| Top 1%: flaky per 100 reviewed | Length + surface features | 24.4 | 25.6 | -1.2 [-14.7, +14.1] | 0 / 0 |
| Top 5%: flaky per 100 reviewed | Length + surface features | 19.1 | 12.2 | +6.9 [+1.9, +12.9] | 3 / 0 |
| Top 10%: flaky per 100 reviewed | Length + surface features | 14.7 | 10.8 | +3.9 [+1.1, +7.3] | 3 / 0 |

## Kev-4B (binary head)

| Statistic | Baseline | Head | Baseline value | Difference [95% CI] | k/3 above / below |
|---|---|---|---|---|---|
| AUPRC, fold-averaged (ranking) | Length-only | 0.144 | 0.085 | +0.059 [+0.022, +0.124] | 3 / 0 |
| AUPRC, pooled | Length-only | 0.136 | 0.075 | +0.062 [+0.024, +0.121] | 3 / 0 |
| Top 1%: flaky per 100 reviewed | Length-only | 22.8 | 9.7 | +13.0 [-0.8, +29.1] | 1 / 0 |
| Top 5%: flaky per 100 reviewed | Length-only | 19.4 | 8.8 | +10.6 [+4.1, +17.4] | 3 / 0 |
| Top 10%: flaky per 100 reviewed | Length-only | 14.3 | 9.7 | +4.6 [+2.0, +7.8] | 3 / 0 |
| AUPRC, fold-averaged (ranking) | Length + surface features | 0.144 | 0.146 | -0.003 [-0.072, +0.070] | 0 / 0 |
| AUPRC, pooled | Length + surface features | 0.136 | 0.133 | +0.003 [-0.071, +0.068] | 0 / 0 |
| Top 1%: flaky per 100 reviewed | Length + surface features | 22.8 | 25.6 | -2.8 [-18.6, +15.2] | 0 / 0 |
| Top 5%: flaky per 100 reviewed | Length + surface features | 19.4 | 12.2 | +7.2 [+0.6, +14.0] | 1 / 0 |
| Top 10%: flaky per 100 reviewed | Length + surface features | 14.3 | 10.8 | +3.5 [+0.7, +6.6] | 3 / 0 |

## Verdict

Six-way head against length + surface features, 3/3 seeds ahead: AUPRC, fold-averaged (ranking) no, AUPRC, pooled no, Top 1%: flaky per 100 reviewed no, Top 5%: flaky per 100 reviewed yes, Top 10%: flaky per 100 reviewed yes.
Ranking (fold-averaged AUPRC) clears 3/3: no; the binary head stays primary.
