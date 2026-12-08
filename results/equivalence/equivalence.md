# Equivalence tests for the "no difference" claims

`python scripts/equivalence.py`. Each difference is bootstrapped once over project resamples and read twice: the 90% interval against ±SESOI (TOST at α = 0.05) and the 95% interval against zero. **Equivalent**: the 90% interval lies inside ±SESOI. **Different**: otherwise, and the 95% interval excludes zero. **Inconclusive**: neither. SESOI approved, 2026-11-02 (rerun noise, per metric and dataset): fb auprc 0.03, idoft auprc 0.02, fb macro f1 0.12, rf macro f1 0.05, brier skill 0.04, fb topk 0.11, rf topk 0.03, per 100 5.

Verdicts: 12 equivalent, 2 different, 30 inconclusive.

## Claim: "no model beats a slightly richer surface baseline (AUPRC)"

Source: the report, finding 1.

| Comparison | Difference | 90% interval | 95% interval | SESOI | Verdict |
|---|---|---|---|---|---|
| CodeBERT CE − Length + surface features, FlakeBench | -0.013 | [-0.068, +0.039] | [-0.080, +0.052] | ±0.03 | inconclusive |
| FlakyLens focal − Length + surface features, FlakeBench | -0.021 | [-0.077, +0.036] | [-0.092, +0.046] | ±0.03 | inconclusive |
| RLCD Laya-512 − Length + surface features, FlakeBench | -0.049 | [-0.094, -0.013] | [-0.107, -0.005] | ±0.03 | different |
| CE-only Laya-512 − Length + surface features, FlakeBench | -0.040 | [-0.081, -0.004] | [-0.090, +0.001] | ±0.03 | inconclusive |
| Kev-4B (binary head) − Length + surface features, FlakeBench | -0.003 | [-0.060, +0.059] | [-0.072, +0.070] | ±0.03 | inconclusive |
| Kev-4B (six-way head) − Length + surface features, FlakeBench | +0.015 | [-0.038, +0.072] | [-0.047, +0.083] | ±0.03 | inconclusive |
| Clef (six-way P(flaky)) − Length + surface features, FlakeBench | +0.006 | [-0.055, +0.058] | [-0.065, +0.067] | ±0.03 | inconclusive |
| Clef-flash (six-way P(flaky)) − Length + surface features, FlakeBench | -0.028 | [-0.077, +0.028] | [-0.084, +0.040] | ±0.03 | inconclusive |
| Jev (six-way P(flaky)) − Length + surface features, FlakeBench | -0.009 | [-0.067, +0.049] | [-0.080, +0.058] | ±0.03 | inconclusive |

Replacement sentences for the inconclusive comparisons:

- CodeBERT CE − Length + surface features, FlakeBench: The data rule out a difference below -0.068 or above +0.039 (90% interval), not one of the size that would matter (0.03).
- FlakyLens focal − Length + surface features, FlakeBench: The data rule out a difference below -0.077 or above +0.036 (90% interval), not one of the size that would matter (0.03).
- CE-only Laya-512 − Length + surface features, FlakeBench: The data rule out a difference below -0.081 or above -0.004 (90% interval), not one of the size that would matter (0.03).
- Kev-4B (binary head) − Length + surface features, FlakeBench: The data rule out a difference below -0.060 or above +0.059 (90% interval), not one of the size that would matter (0.03).
- Kev-4B (six-way head) − Length + surface features, FlakeBench: The data rule out a difference below -0.038 or above +0.072 (90% interval), not one of the size that would matter (0.03).
- Clef (six-way P(flaky)) − Length + surface features, FlakeBench: The data rule out a difference below -0.055 or above +0.058 (90% interval), not one of the size that would matter (0.03).
- Clef-flash (six-way P(flaky)) − Length + surface features, FlakeBench: The data rule out a difference below -0.077 or above +0.028 (90% interval), not one of the size that would matter (0.03).
- Jev (six-way P(flaky)) − Length + surface features, FlakeBench: The data rule out a difference below -0.067 or above +0.049 (90% interval), not one of the size that would matter (0.03).

## Claim: "at the top 1% no model can be told apart from the surface baseline"

Source: the report, usefulness in absolute terms.

| Comparison | Difference | 90% interval | 95% interval | SESOI | Verdict |
|---|---|---|---|---|---|
| CodeBERT CE − Length + surface features, FlakeBench | -2.6 | [-14.7, +9.1] | [-16.7, +10.7] | ±5 | inconclusive |
| FlakyLens focal − Length + surface features, FlakeBench | -12.2 | [-22.3, +1.3] | [-25.1, +4.4] | ±5 | inconclusive |
| RLCD Laya-512 − Length + surface features, FlakeBench | -10.6 | [-21.2, -0.7] | [-23.2, +1.6] | ±5 | inconclusive |
| CE-only Laya-512 − Length + surface features, FlakeBench | -9.3 | [-18.8, +0.4] | [-20.7, +1.7] | ±5 | inconclusive |
| Kev-4B (binary head) − Length + surface features, FlakeBench | -2.8 | [-16.2, +12.3] | [-18.6, +15.2] | ±5 | inconclusive |
| Kev-4B (six-way head) − Length + surface features, FlakeBench | -1.2 | [-12.7, +11.7] | [-14.7, +14.1] | ±5 | inconclusive |
| Clef (six-way P(flaky)) − Length + surface features, FlakeBench | -3.7 | [-15.8, +8.5] | [-17.6, +11.1] | ±5 | inconclusive |
| Clef-flash (six-way P(flaky)) − Length + surface features, FlakeBench | -12.2 | [-23.7, -0.8] | [-26.0, +1.2] | ±5 | inconclusive |
| Jev (six-way P(flaky)) − Length + surface features, FlakeBench | -6.1 | [-18.5, +7.5] | [-20.2, +11.3] | ±5 | inconclusive |

Replacement sentences for the inconclusive comparisons:

- CodeBERT CE − Length + surface features, FlakeBench: The data rule out a difference below -14.7 per 100 or above +9.1 per 100 (90% interval), not one of the size that would matter (5 per 100).
- FlakyLens focal − Length + surface features, FlakeBench: The data rule out a difference below -22.3 per 100 or above +1.3 per 100 (90% interval), not one of the size that would matter (5 per 100).
- RLCD Laya-512 − Length + surface features, FlakeBench: The data rule out a difference below -21.2 per 100 or above -0.7 per 100 (90% interval), not one of the size that would matter (5 per 100).
- CE-only Laya-512 − Length + surface features, FlakeBench: The data rule out a difference below -18.8 per 100 or above +0.4 per 100 (90% interval), not one of the size that would matter (5 per 100).
- Kev-4B (binary head) − Length + surface features, FlakeBench: The data rule out a difference below -16.2 per 100 or above +12.3 per 100 (90% interval), not one of the size that would matter (5 per 100).
- Kev-4B (six-way head) − Length + surface features, FlakeBench: The data rule out a difference below -12.7 per 100 or above +11.7 per 100 (90% interval), not one of the size that would matter (5 per 100).
- Clef (six-way P(flaky)) − Length + surface features, FlakeBench: The data rule out a difference below -15.8 per 100 or above +8.5 per 100 (90% interval), not one of the size that would matter (5 per 100).
- Clef-flash (six-way P(flaky)) − Length + surface features, FlakeBench: The data rule out a difference below -23.7 per 100 or above -0.8 per 100 (90% interval), not one of the size that would matter (5 per 100).
- Jev (six-way P(flaky)) − Length + surface features, FlakeBench: The data rule out a difference below -18.5 per 100 or above +7.5 per 100 (90% interval), not one of the size that would matter (5 per 100).

## Claim: "on ReproFlake no first guess clearly beats always naming the most common cause"

Source: the report, usefulness in absolute terms.

| Comparison | Difference | 90% interval | 95% interval | SESOI | Verdict |
|---|---|---|---|---|---|
| Kev-4B top-1 − always ID, raw | +0.007 | [-0.053, +0.059] | [-0.065, +0.068] | ±0.03 | inconclusive |
| Kev-4B top-1 − always ID, bcts | +0.006 | [-0.046, +0.054] | [-0.057, +0.063] | ±0.03 | inconclusive |

Replacement sentences for the inconclusive comparisons:

- Kev-4B top-1 − always ID, raw: The data rule out a difference below -0.053 or above +0.059 (90% interval), not one of the size that would matter (0.03).
- Kev-4B top-1 − always ID, bcts: The data rule out a difference below -0.046 or above +0.054 (90% interval), not one of the size that would matter (0.03).

## Claim: "Kev-4B, Jev and Clef cannot be told apart (FlakeBench flaky-only macro-F1)"

Source: the proposed wording for finding 2 (`top_pairs.py`).

| Comparison | Difference | 90% interval | 95% interval | SESOI | Verdict |
|---|---|---|---|---|---|
| Kev-4B − Jev, raw | -0.019 | [-0.058, +0.029] | [-0.063, +0.037] | ±0.12 | equivalent |
| Kev-4B − Clef, raw | -0.048 | [-0.088, +0.002] | [-0.096, +0.015] | ±0.12 | equivalent |
| Jev − Clef, raw | -0.029 | [-0.075, +0.012] | [-0.083, +0.022] | ±0.12 | equivalent |
| Kev-4B − Jev, BCTS | +0.001 | [-0.049, +0.078] | [-0.058, +0.089] | ±0.12 | equivalent |
| Kev-4B − Clef, BCTS | +0.024 | [-0.025, +0.097] | [-0.035, +0.110] | ±0.12 | equivalent |
| Jev − Clef, BCTS | +0.023 | [-0.041, +0.091] | [-0.052, +0.100] | ±0.12 | equivalent |

## Claim: "the zero-shot Clef and Jev are level with Kev-4B on the first guess (FlakeBench)"

Source: the report, usefulness in absolute terms (the sentence that names Jev).

| Comparison | Difference | 90% interval | 95% interval | SESOI | Verdict |
|---|---|---|---|---|---|
| Kev-4B − Clef, raw | -0.042 | [-0.088, +0.001] | [-0.096, +0.009] | ±0.11 | equivalent |
| Kev-4B − Jev, raw | -0.025 | [-0.065, +0.016] | [-0.072, +0.024] | ±0.11 | equivalent |
| Kev-4B − Clef, BCTS | +0.033 | [-0.032, +0.105] | [-0.044, +0.122] | ±0.11 | equivalent |
| Kev-4B − Jev, BCTS | -0.018 | [-0.102, +0.082] | [-0.120, +0.090] | ±0.11 | equivalent |

## Claim: "Kev-4B, Jev and Clef cannot be told apart (ReproFlake ID/OD/TD macro-F1)"

Source: the proposed wording for finding 2 (`top_pairs.py`).

| Comparison | Difference | 90% interval | 95% interval | SESOI | Verdict |
|---|---|---|---|---|---|
| Kev-4B − Jev, raw | +0.021 | [-0.053, +0.107] | [-0.067, +0.121] | ±0.05 | inconclusive |
| Kev-4B − Clef, raw | -0.028 | [-0.087, +0.043] | [-0.103, +0.063] | ±0.05 | inconclusive |
| Jev − Clef, raw | -0.049 | [-0.086, -0.004] | [-0.095, +0.004] | ±0.05 | inconclusive |
| Kev-4B − Jev, BCTS | +0.000 | [-0.040, +0.070] | [-0.044, +0.091] | ±0.05 | inconclusive |
| Kev-4B − Clef, BCTS | +0.030 | [-0.047, +0.091] | [-0.057, +0.099] | ±0.05 | inconclusive |
| Jev − Clef, BCTS | +0.029 | [-0.065, +0.087] | [-0.078, +0.097] | ±0.05 | inconclusive |

Replacement sentences for the inconclusive comparisons:

- Kev-4B − Jev, raw: The data rule out a difference below -0.053 or above +0.107 (90% interval), not one of the size that would matter (0.05).
- Kev-4B − Clef, raw: The data rule out a difference below -0.087 or above +0.043 (90% interval), not one of the size that would matter (0.05).
- Jev − Clef, raw: The data rule out a difference below -0.086 or above -0.004 (90% interval), not one of the size that would matter (0.05).
- Kev-4B − Jev, BCTS: The data rule out a difference below -0.040 or above +0.070 (90% interval), not one of the size that would matter (0.05).
- Kev-4B − Clef, BCTS: The data rule out a difference below -0.047 or above +0.091 (90% interval), not one of the size that would matter (0.05).
- Jev − Clef, BCTS: The data rule out a difference below -0.065 or above +0.087 (90% interval), not one of the size that would matter (0.05).

## Claim: "adding context: neither model improves in a way that holds across projects and seeds"

Source: the report, more context (the context experiment's summary).

| Comparison | Difference | 90% interval | 95% interval | SESOI | Verdict |
|---|---|---|---|---|---|
| Kev-4B: with context − test only, ReproFlake ID/OD/TD macro-F1 (bcts) | +0.134 | [-0.066, +0.223] | [-0.086, +0.234] | ±0.05 | inconclusive |
| Jev: with context − test only, ReproFlake ID/OD/TD macro-F1 (bcts) | +0.039 | [-0.021, +0.090] | [-0.032, +0.098] | ±0.05 | inconclusive |
| Kev-4B: with context − test only, ReproFlake Brier skill (bcts) | +0.093 | [-0.034, +0.205] | [-0.053, +0.219] | ±0.04 | inconclusive |
| Jev: with context − test only, ReproFlake Brier skill (bcts) | +0.099 | [-0.136, +0.382] | [-0.155, +0.406] | ±0.04 | inconclusive |
| Kev-4B: with context − test only, IDoFT AUPRC (raw) | +0.002 | [-0.006, +0.011] | [-0.008, +0.012] | ±0.02 | equivalent |
| Jev: with context − test only, IDoFT AUPRC (raw) | +0.000 | [-0.014, +0.012] | [-0.017, +0.015] | ±0.02 | equivalent |
| Kev-4B: with context − test only, IDoFT Brier skill (platt) | +0.047 | [-0.042, +0.124] | [-0.057, +0.142] | ±0.04 | inconclusive |
| Jev: with context − test only, IDoFT Brier skill (platt) | +0.054 | [+0.020, +0.102] | [+0.015, +0.115] | ±0.04 | different |

Replacement sentences for the inconclusive comparisons:

- Kev-4B: with context − test only, ReproFlake ID/OD/TD macro-F1 (bcts): The data rule out a difference below -0.066 or above +0.223 (90% interval), not one of the size that would matter (0.05).
- Jev: with context − test only, ReproFlake ID/OD/TD macro-F1 (bcts): The data rule out a difference below -0.021 or above +0.090 (90% interval), not one of the size that would matter (0.05).
- Kev-4B: with context − test only, ReproFlake Brier skill (bcts): The data rule out a difference below -0.034 or above +0.205 (90% interval), not one of the size that would matter (0.04).
- Jev: with context − test only, ReproFlake Brier skill (bcts): The data rule out a difference below -0.136 or above +0.382 (90% interval), not one of the size that would matter (0.04).
- Kev-4B: with context − test only, IDoFT Brier skill (platt): The data rule out a difference below -0.042 or above +0.124 (90% interval), not one of the size that would matter (0.04).
