# ReproFlake ranked on ID/OD/TD macro-F1

`python scripts/reproflake_idodtd.py`. Point [95% project-clustered interval], 1,000 resamples, the write-up statistics' resamples and pairing; fine-tuned models: the mean over seeds 42-44, k/3 seeds whose own interval excludes zero with the model ahead. BCTS keeps an absent class's bias at 0.

Floors: four-way, always ID (0.209, the margins' floor); ID/OD/TD, categories drawn at each test fold's training shares (0.315, better than always ID), on the 836 non-NIO tests. Share lost = 1 − ReproFlake margin / FlakeBench margin, shown where FlakeBench's margin interval excludes zero.

## Revised ranking sentence

On ReproFlake's ID/OD/TD macro-F1 (NIO left out: 95% one project, tested almost only in fold 1), before calibration Clef 0.576 > Kev-4B 0.547 > Clef-flash 0.537 > Jev 0.526; after calibration Kev-4B 0.579 > Jev 0.578 > Clef 0.549 > Clef-flash 0.531. Kev-4B minus Jev after calibration is +0.000 [-0.044, +0.091] (0/3 seeds ahead, 0/3 behind), so among the leading models no model is ahead of the others; which model leads depends on the calibration and the metric.

## Margins and ranks, raw

| Model | FlakeBench margin | ID/OD/TD macro-F1 | ID/OD/TD margin | Share lost (ID/OD/TD) | Four-way macro-F1 | Four-way margin | Share lost (four-way) | Rank FB / ID/OD/TD / four-way |
|---|---|---|---|---|---|---|---|---|
| CodeBERT CE | +0.040 [-0.022, +0.111] 0/3 | 0.384 [0.318, 0.399] | +0.068 [-0.001, +0.094] 0/3 | — | 0.251 [0.205, 0.274] | +0.041 [-0.003, +0.061] 0/3 | — | 8 / 7 / 8 |
| FlakyLens focal | +0.328 [+0.244, +0.404] 3/3 | 0.454 [0.331, 0.557] | +0.138 [+0.018, +0.244] 2/3 | 0.58 [0.17, 0.94] | 0.323 [0.235, 0.398] | +0.114 [+0.027, +0.186] 2/3 | 0.65 [0.36, 0.93] | 5 / 5 / 5 |
| RLCD Laya-512 | +0.230 [+0.152, +0.307] 3/3 | 0.370 [0.300, 0.465] | +0.055 [-0.001, +0.146] 0/3 | 0.76 [0.30, 1.00] | 0.266 [0.210, 0.331] | +0.057 [+0.014, +0.108] 2/3 | 0.75 [0.46, 0.94] | 6 / 8 / 7 |
| CE-only Laya-512 | +0.217 [+0.168, +0.271] 2/3 | 0.426 [0.328, 0.541] | +0.110 [+0.023, +0.220] 2/3 | 0.49 [-0.02, 0.90] | 0.302 [0.226, 0.380] | +0.093 [+0.028, +0.155] 2/3 | 0.57 [0.24, 0.87] | 7 / 6 / 6 |
| Kev-4B | +0.459 [+0.369, +0.544] 3/3 | 0.547 [0.414, 0.656] | +0.232 [+0.105, +0.347] 3/3 | 0.49 [0.20, 0.78] | 0.394 [0.293, 0.512] | +0.185 [+0.087, +0.293] 3/3 | 0.60 [0.33, 0.82] | 3 / 2 / 3 |
| Clef | +0.507 [+0.416, +0.584] | 0.576 [0.440, 0.676] | +0.260 [+0.128, +0.360] | 0.49 [0.23, 0.75] | 0.394 [0.297, 0.475] | +0.185 [+0.093, +0.261] | 0.64 [0.44, 0.82] | 1 / 1 / 2 |
| Clef-flash | +0.408 [+0.331, +0.491] | 0.537 [0.400, 0.646] | +0.221 [+0.084, +0.336] | 0.46 [0.12, 0.78] | 0.404 [0.300, 0.489] | +0.195 [+0.083, +0.280] | 0.52 [0.26, 0.80] | 4 / 3 / 1 |
| Jev | +0.478 [+0.388, +0.553] | 0.526 [0.392, 0.642] | +0.211 [+0.076, +0.328] | 0.56 [0.27, 0.84] | 0.374 [0.276, 0.460] | +0.165 [+0.058, +0.254] | 0.65 [0.43, 0.88] | 2 / 4 / 4 |

## Margins and ranks, BCTS

| Model | FlakeBench margin | ID/OD/TD macro-F1 | ID/OD/TD margin | Share lost (ID/OD/TD) | Four-way macro-F1 | Four-way margin | Share lost (four-way) | Rank FB / ID/OD/TD / four-way |
|---|---|---|---|---|---|---|---|---|
| CodeBERT CE | -0.026 [-0.068, +0.034] 0/3 | 0.349 [0.295, 0.497] | +0.034 [-0.008, +0.175] 1/3 | — | 0.246 [0.196, 0.360] | +0.037 [+0.003, +0.130] 1/3 | — | 8 / 8 / 8 |
| FlakyLens focal | +0.267 [+0.189, +0.370] 3/3 | 0.419 [0.302, 0.541] | +0.104 [-0.001, +0.210] 0/3 | 0.61 [0.14, 1.00] | 0.300 [0.209, 0.387] | +0.091 [+0.008, +0.171] 0/3 | 0.66 [0.32, 0.97] | 4 / 6 / 6 |
| RLCD Laya-512 | +0.146 [+0.071, +0.264] 3/3 | 0.412 [0.322, 0.533] | +0.096 [+0.019, +0.210] 3/3 | 0.34 [-0.98, 0.90] | 0.292 [0.222, 0.386] | +0.083 [+0.026, +0.154] 3/3 | 0.43 [-0.54, 0.85] | 6 / 7 / 7 |
| CE-only Laya-512 | +0.096 [+0.036, +0.189] 2/3 | 0.454 [0.348, 0.570] | +0.138 [+0.051, +0.248] 2/3 | -0.44 [-3.68, 0.58] | 0.320 [0.239, 0.405] | +0.111 [+0.046, +0.179] 3/3 | -0.16 [-2.44, 0.65] | 7 / 5 / 5 |
| Kev-4B | +0.396 [+0.310, +0.521] 3/3 | 0.579 [0.442, 0.716] | +0.263 [+0.130, +0.391] 3/3 | 0.33 [-0.05, 0.69] | 0.418 [0.309, 0.540] | +0.208 [+0.105, +0.316] 3/3 | 0.47 [0.13, 0.75] | 1 / 1 / 3 |
| Clef | +0.371 [+0.263, +0.486] | 0.549 [0.401, 0.683] | +0.234 [+0.099, +0.359] | 0.37 [-0.09, 0.73] | 0.403 [0.289, 0.507] | +0.193 [+0.088, +0.285] | 0.48 [0.14, 0.77] | 3 / 3 / 4 |
| Clef-flash | +0.232 [+0.139, +0.340] | 0.531 [0.385, 0.681] | +0.215 [+0.078, +0.351] | 0.07 [-0.77, 0.68] | 0.452 [0.302, 0.549] | +0.243 [+0.083, +0.339] | -0.05 [-0.78, 0.67] | 5 / 4 / 2 |
| Jev | +0.395 [+0.323, +0.481] | 0.578 [0.444, 0.681] | +0.263 [+0.134, +0.362] | 0.33 [0.05, 0.67] | 0.540 [0.360, 0.603] | +0.331 [+0.134, +0.399] | 0.16 [-0.09, 0.66] | 2 / 2 / 1 |

## Kev-4B minus each hosted model (paired, same resamples)

| Method | Hosted model | ID/OD/TD: Kev-4B minus it | k/3 ahead / behind | Four-way: Kev-4B minus it | k/3 ahead / behind |
|---|---|---|---|---|---|
| raw | Clef | -0.028 [-0.103, +0.063] | 0 / 0 | -0.000 [-0.051, +0.110] | 0 / 0 |
| raw | Clef-flash | +0.011 [-0.071, +0.111] | 0 / 0 | -0.010 [-0.079, +0.124] | 0 / 0 |
| raw | Jev | +0.021 [-0.067, +0.121] | 0 / 0 | +0.020 [-0.039, +0.115] | 0 / 0 |
| BCTS | Clef | +0.030 [-0.057, +0.099] | 0 / 0 | +0.015 [-0.050, +0.093] | 0 / 0 |
| BCTS | Clef-flash | +0.048 [-0.012, +0.117] | 0 / 0 | -0.035 [-0.085, +0.120] | 0 / 0 |
| BCTS | Jev | +0.000 [-0.044, +0.091] | 0 / 0 | -0.123 [-0.166, +0.085] | 0 / 0 |

## NIO F1 per test fold (four-way prediction)

Seed mean; fold 1 holds 100 of NIO's 105 tests and no NIO validation test, so BCTS keeps NIO's bias at 0 there. Predicted = tests the model labels NIO in that fold (seed mean). — = no NIO test in the fold.

| Model | Method | Fold 1: F1 (NIO tests, predicted) | Fold 2: F1 (NIO tests, predicted) | Fold 3: F1 (NIO tests, predicted) | Fold 4: F1 (NIO tests, predicted) |
|---|---|---|---|---|---|
| CodeBERT CE | raw | 0.000 (100, 0.0) | — (0, 26.0) | 0.042 (1, 5.0) | 0.000 (4, 6.7) |
| CodeBERT CE | BCTS | 0.000 (100, 0.0) | — (0, 3.7) | 0.000 (1, 0.0) | 0.000 (4, 0.0) |
| FlakyLens focal | raw | 0.000 (100, 0.0) | — (0, 0.7) | 0.000 (1, 0.0) | 0.000 (4, 5.0) |
| FlakyLens focal | BCTS | 0.000 (100, 0.0) | — (0, 1.3) | 0.000 (1, 0.0) | 0.000 (4, 0.0) |
| RLCD Laya-512 | raw | 0.018 (100, 3.0) | — (0, 0.3) | 0.000 (1, 0.0) | 0.000 (4, 1.3) |
| RLCD Laya-512 | BCTS | 0.000 (100, 2.0) | — (0, 0.3) | 0.000 (1, 0.0) | 0.000 (4, 0.0) |
| CE-only Laya-512 | raw | 0.000 (100, 0.7) | — (0, 0.0) | 0.000 (1, 0.3) | 0.000 (4, 2.7) |
| CE-only Laya-512 | BCTS | 0.000 (100, 0.7) | — (0, 0.0) | 0.000 (1, 0.3) | 0.000 (4, 1.0) |
| Kev-4B | raw | 0.000 (100, 0.0) | — (0, 1.7) | 0.333 (1, 0.3) | 0.000 (4, 0.0) |
| Kev-4B | BCTS | 0.000 (100, 0.0) | — (0, 2.0) | 0.333 (1, 0.3) | 0.000 (4, 0.0) |
| Clef | raw | 0.035 (100, 13.0) | — (0, 36.0) | 0.000 (1, 27.0) | 0.162 (4, 33.0) |
| Clef | BCTS | 0.034 (100, 17.0) | — (0, 0.0) | 0.000 (1, 1.0) | 0.000 (4, 0.0) |
| Clef-flash | raw | 0.331 (100, 33.0) | — (0, 84.0) | 0.000 (1, 32.0) | 0.111 (4, 32.0) |
| Clef-flash | BCTS | 0.356 (100, 46.0) | — (0, 6.0) | 0.000 (1, 3.0) | 0.000 (4, 0.0) |
| Jev | raw | 0.000 (100, 0.0) | — (0, 2.0) | 0.000 (1, 1.0) | 0.000 (4, 1.0) |
| Jev | BCTS | 0.493 (100, 42.0) | — (0, 1.0) | 0.000 (1, 0.0) | 0.000 (4, 0.0) |
| Length-only | raw | 0.000 (100, 0.0) | — (0, 0.0) | 0.000 (1, 1.0) | 0.000 (4, 12.0) |
