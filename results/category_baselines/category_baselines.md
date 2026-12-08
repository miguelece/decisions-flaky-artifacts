# A16: FlakeBench categorization baselines

Two multinomial logistic regressions on the five flakiness causes, fitted per test fold on the flaky tests of that fold's training portion (validation excluded), on standardized features of model input: **length-only** (4 length features) and **length + surface features** (those plus six hand-built surface features of the test code: how the snippet begins and ends). Raw probabilities, no calibration. Scored on the 276 flaky tests by the scorers behind the categorization tables, on the same 1,000 project resamples.

Loaded models checked against the published F4 macro-F1 and F6 top-1: largest difference 0.0e+00.

## Rows for the per-category table

Per-category AUPRC among flaky tests (fold-averaged) and flaky-only macro-F1; point [95% interval].

| Model | Method | async wait | concurrency | time | unordered collections | test order dependency | Flaky-only macro-F1 |
|---|---|---|---|---|---|---|---|
| Length-only | raw | 0.456 [0.364, 0.617] | 0.367 [0.269, 0.646] | 0.279 [0.163, 0.492] | 0.218 [0.167, 0.433] | 0.677 [0.361, 0.812] | 0.285 [0.198, 0.338] |
| Length + surface features | raw | 0.467 [0.377, 0.623] | 0.377 [0.280, 0.636] | 0.321 [0.178, 0.529] | 0.241 [0.185, 0.463] | 0.681 [0.360, 0.812] | 0.316 [0.233, 0.373] |

## Rows for the top-1 / top-2 table

| Model | Method | Top-1 | Top-2 |
|---|---|---|---|
| Length-only | raw | 0.402 [0.254, 0.513] | 0.591 [0.484, 0.676] |
| Length + surface features | raw | 0.424 [0.287, 0.525] | 0.612 [0.503, 0.696] |

## Each baseline against its floor

Macro-F1 against categories drawn at each test fold's training shares (S1's floor, 0.181); top-1 against always answering the most common training cause (0.326). Difference [95% interval].

| Baseline | Macro-F1 minus floor | Top-1 minus floor |
|---|---|---|
| Length-only | +0.103 [+0.031, +0.158] | +0.076 [-0.046, +0.215] |
| Length + surface features | +0.135 [+0.063, +0.192] | +0.098 [-0.028, +0.245] |

## Models minus each baseline

Paired on the same resamples. Kev-4B: mean over seeds 42-44, k/3 = seeds whose own 95% interval is above zero. A23's reading: the 90% interval against the SESOI (macro-F1 0.12, top-1 0.11; A14, signed off).

**Minus Length-only**

| Model | Method | Macro-F1 difference | k/3 | A23 | Top-1 difference | k/3 | A23 |
|---|---|---|---|---|---|---|---|
| Kev-4B | raw | +0.355 [+0.247, +0.465] | 3/3 | different | +0.269 [+0.150, +0.412] | 3/3 | different |
| Kev-4B | BCTS | +0.292 [+0.169, +0.469] | 3/3 | different | +0.192 [-0.028, +0.466] | 1/3 | inconclusive |
| Clef | raw | +0.404 [+0.283, +0.522] | — | different | +0.312 [+0.178, +0.477] | — | different |
| Clef | BCTS | +0.268 [+0.132, +0.413] | — | different | +0.159 [-0.056, +0.389] | — | inconclusive |
| Clef-flash | raw | +0.305 [+0.191, +0.441] | — | different | +0.250 [+0.117, +0.437] | — | different |
| Clef-flash | BCTS | +0.129 [+0.011, +0.272] | — | different | +0.043 [-0.159, +0.249] | — | inconclusive |
| Jev | raw | +0.374 [+0.260, +0.491] | — | different | +0.294 [+0.168, +0.448] | — | different |
| Jev | BCTS | +0.291 [+0.192, +0.414] | — | different | +0.210 [+0.073, +0.388] | — | different |

**Minus Length + surface features**

| Model | Method | Macro-F1 difference | k/3 | A23 | Top-1 difference | k/3 | A23 |
|---|---|---|---|---|---|---|---|
| Kev-4B | raw | +0.324 [+0.208, +0.442] | 3/3 | different | +0.248 [+0.133, +0.381] | 3/3 | different |
| Kev-4B | BCTS | +0.261 [+0.141, +0.432] | 3/3 | different | +0.170 [-0.041, +0.430] | 1/3 | inconclusive |
| Clef | raw | +0.372 [+0.250, +0.492] | — | different | +0.290 [+0.158, +0.455] | — | different |
| Clef | BCTS | +0.236 [+0.105, +0.377] | — | different | +0.138 [-0.070, +0.355] | — | inconclusive |
| Clef-flash | raw | +0.273 [+0.161, +0.408] | — | different | +0.228 [+0.100, +0.404] | — | different |
| Clef-flash | BCTS | +0.097 [-0.012, +0.242] | — | inconclusive | +0.022 [-0.168, +0.220] | — | inconclusive |
| Jev | raw | +0.343 [+0.226, +0.458] | — | different | +0.272 [+0.148, +0.425] | — | different |
| Jev | BCTS | +0.260 [+0.161, +0.384] | — | different | +0.188 [+0.061, +0.366] | — | different |

## Close to Kev-4B?

A baseline is close to Kev-4B unless Kev-4B is ahead of it on both statistics and both methods: 95% interval above zero, 3/3 seeds, and the 90% interval's lower bound at or above the SESOI.

- **Length-only:** Kev-4B is not clearly ahead on BCTS top-1, +0.192 [-0.028, +0.466], 1/3, 90% lower bound +0.001 against the SESOI 0.11. Under the rule this flags the "much better than guessing" sentence.
- **Length + surface features:** Kev-4B is not clearly ahead on BCTS top-1, +0.170 [-0.041, +0.430], 1/3, 90% lower bound -0.013 against the SESOI 0.11. Under the rule this flags the "much better than guessing" sentence.
