# One floor rule on both datasets

`python scripts/one_floor.py`.

## Floor names

- **drawn**: drawn floor (categories drawn at each test fold's training shares).
- **majority**: majority floor (always the fold's most common training category).

Rule: quote the higher of the two. Here it is the drawn floor on every dataset and metric.

## Both floors per dataset (macro-F1)

| Dataset and metric | Drawn | Majority | Higher |
|---|---|---|---|
| FlakeBench flaky-only macro-F1 | 0.181 | 0.098 | drawn |
| ReproFlake four-way macro-F1 | 0.209 | 0.209 | drawn |
| ReproFlake ID/OD/TD macro-F1 | 0.315 | 0.298 | drawn |
| FlakeBench, category transfer's mapped ID/OD/TD | 0.310 | 0.163 | drawn |
| ReproFlake, category transfer's mapped ID/OD/TD | 0.316 | 0.298 | drawn |

## Margins over the drawn floor, raw

Share lost = 1 − ReproFlake margin / FlakeBench margin (the margins' pairing), shown where FlakeBench's margin interval excludes zero. Old: four-way over always ID (the margins over the floor); ID/OD/TD over the drawn floor (the ReproFlake ID/OD/TD ranking).

| Model | FlakeBench margin | Four-way margin | Share lost, four-way (old: always ID) | ID/OD/TD margin | Share lost, ID/OD/TD (old: ID/OD/TD ranking) |
|---|---|---|---|---|---|
| CodeBERT CE | +0.040 [-0.022, +0.111] 0/3 | +0.041 [+0.009, +0.060] 2/3 | — (—) | +0.068 [-0.001, +0.094] 0/3 | — (—) |
| FlakyLens focal | +0.328 [+0.244, +0.404] 3/3 | +0.114 [+0.030, +0.186] 2/3 | 0.65 [0.36, 0.91] (0.65) | +0.138 [+0.018, +0.244] 2/3 | 0.58 [0.17, 0.94] (0.58) |
| RLCD Laya-512 | +0.230 [+0.152, +0.307] 3/3 | +0.057 [+0.016, +0.112] 1/3 | 0.75 [0.43, 0.93] (0.75) | +0.055 [-0.001, +0.146] 0/3 | 0.76 [0.30, 1.00] (0.76) |
| CE-only Laya-512 | +0.217 [+0.168, +0.271] 2/3 | +0.092 [+0.028, +0.163] 2/3 | 0.57 [0.23, 0.87] (0.57) | +0.110 [+0.023, +0.220] 2/3 | 0.49 [-0.02, 0.90] (0.49) |
| Kev-4B | +0.459 [+0.369, +0.544] 3/3 | +0.185 [+0.090, +0.295] 3/3 | 0.60 [0.32, 0.82] (0.60) | +0.232 [+0.105, +0.347] 3/3 | 0.49 [0.20, 0.78] (0.49) |
| Clef | +0.507 [+0.416, +0.584] | +0.185 [+0.099, +0.261] | 0.64 [0.45, 0.81] (0.64) | +0.260 [+0.128, +0.360] | 0.49 [0.23, 0.75] (0.49) |
| Clef-flash | +0.408 [+0.331, +0.491] | +0.195 [+0.091, +0.276] | 0.52 [0.28, 0.79] (0.52) | +0.221 [+0.084, +0.336] | 0.46 [0.12, 0.78] (0.46) |
| Jev | +0.478 [+0.388, +0.553] | +0.165 [+0.068, +0.248] | 0.65 [0.45, 0.86] (0.65) | +0.211 [+0.076, +0.328] | 0.56 [0.27, 0.84] (0.56) |

## Margins over the drawn floor, BCTS

Share lost = 1 − ReproFlake margin / FlakeBench margin (the margins' pairing), shown where FlakeBench's margin interval excludes zero. Old: four-way over always ID (the margins over the floor); ID/OD/TD over the drawn floor (the ReproFlake ID/OD/TD ranking).

| Model | FlakeBench margin | Four-way margin | Share lost, four-way (old: always ID) | ID/OD/TD margin | Share lost, ID/OD/TD (old: ID/OD/TD ranking) |
|---|---|---|---|---|---|
| CodeBERT CE | -0.026 [-0.068, +0.034] 0/3 | +0.037 [+0.003, +0.143] 1/3 | — (—) | +0.034 [-0.008, +0.175] 1/3 | — (—) |
| FlakyLens focal | +0.267 [+0.189, +0.370] 3/3 | +0.091 [+0.010, +0.164] 2/3 | 0.66 [0.32, 0.96] (0.66) | +0.104 [-0.001, +0.210] 0/3 | 0.61 [0.14, 1.00] (0.61) |
| RLCD Laya-512 | +0.146 [+0.071, +0.264] 3/3 | +0.083 [+0.027, +0.160] 3/3 | 0.43 [-0.58, 0.85] (0.43) | +0.096 [+0.019, +0.210] 3/3 | 0.34 [-0.98, 0.90] (0.34) |
| CE-only Laya-512 | +0.096 [+0.036, +0.189] 2/3 | +0.111 [+0.047, +0.184] 3/3 | -0.16 [-2.57, 0.64] (-0.16) | +0.138 [+0.051, +0.248] 2/3 | -0.44 [-3.68, 0.58] (-0.44) |
| Kev-4B | +0.396 [+0.310, +0.521] 3/3 | +0.208 [+0.108, +0.316] 3/3 | 0.47 [0.13, 0.74] (0.47) | +0.263 [+0.130, +0.391] 3/3 | 0.33 [-0.05, 0.69] (0.33) |
| Clef | +0.371 [+0.263, +0.486] | +0.193 [+0.091, +0.286] | 0.48 [0.13, 0.75] (0.48) | +0.234 [+0.099, +0.359] | 0.37 [-0.09, 0.73] (0.37) |
| Clef-flash | +0.232 [+0.139, +0.340] | +0.243 [+0.085, +0.340] | -0.05 [-0.78, 0.65] (-0.05) | +0.215 [+0.078, +0.351] | 0.07 [-0.77, 0.68] (0.07) |
| Jev | +0.395 [+0.323, +0.481] | +0.331 [+0.141, +0.396] | 0.16 [-0.08, 0.65] (0.16) | +0.263 [+0.134, +0.362] | 0.33 [0.05, 0.67] (0.33) |

## Category transfer's mapped ID/OD/TD, in-dataset margin over the prior-shares floor, raw

| Model | FlakeBench margin | ReproFlake margin | Share lost |
|---|---|---|---|
| Kev-4B | +0.493 (3/3) | +0.232 (3/3) | 0.53 |
| CodeBERT CE | +0.095 (1/3) | +0.068 (0/3) | 0.29 |
| CE-only Laya-512 | +0.121 (2/3) | +0.110 (2/3) | 0.09 |
| RLCD Laya-512 | +0.132 (2/3) | +0.054 (0/3) | 0.59 |
| Clef | +0.467 [+0.368, +0.542] | +0.260 [+0.126, +0.360] | 0.44 |
| Clef-flash | +0.430 [+0.338, +0.527] | +0.221 [+0.084, +0.335] | 0.49 |
| Jev | +0.509 [+0.407, +0.573] | +0.211 [+0.077, +0.328] | 0.59 |

## Category transfer's mapped ID/OD/TD, in-dataset margin over the prior-shares floor, BCTS (flagged, as in the category transfer)

| Model | FlakeBench margin | ReproFlake margin | Share lost |
|---|---|---|---|
| Kev-4B | +0.340 (3/3) | +0.265 (3/3) | 0.22 |
| CodeBERT CE | +0.083 (1/3) | +0.038 (1/3) | 0.54 |
| CE-only Laya-512 | +0.155 (2/3) | +0.138 (2/3) | 0.11 |
| RLCD Laya-512 | +0.096 (2/3) | +0.107 (3/3) | -0.11 |
| Clef | +0.338 [+0.252, +0.464] | +0.224 [+0.093, +0.353] | 0.34 |
| Clef-flash | +0.317 [+0.219, +0.481] | +0.217 [+0.080, +0.350] | 0.32 |
| Jev | +0.491 [+0.413, +0.547] | +0.286 [+0.151, +0.394] | 0.42 |
