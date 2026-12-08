# ReproFlake four-way scores

941 tests (ID 677, OD 123, NIO 105, TD 36). NIO: fold 1 tests 100 of 105 with 5 in training. BCTS fitted per fold on validation ids, absent-class bias 0.

## Main table (BCTS; trained models mean ± SD over seeds)

| Model | Macro-F1 four-way | ID/OD/TD | Accuracy | AUPRC ID / OD / NIO / TD | Brier skill | Resolution | Class-wise ECE | 4-way vs length | 4-way vs floor | 3-way vs length | 3-way vs floor |
|---|---|---|---|---|---|---|---|---|---|---|---|
| CodeBERT CE | 0.246 ± 0.012 | 0.349 ± 0.017 | 0.670 ± 0.003 | 0.906 / 0.232 / 0.070 / 0.087 | 0.110 ± 0.035 | 0.0852 | 0.1038 | 0/3 | 1/3 | 0/3 | 2/3 |
| FlakyLens focal | 0.300 ± 0.018 | 0.419 ± 0.027 | 0.681 ± 0.022 | 0.929 / 0.158 / 0.201 / 0.302 | 0.080 ± 0.067 | 0.0908 | 0.1098 | 0/3 | 0/3 | 0/3 | 0/3 |
| RLCD Laya-512 | 0.292 ± 0.016 | 0.412 ± 0.022 | 0.710 ± 0.009 | 0.774 / 0.155 / 0.159 / 0.364 | 0.072 ± 0.049 | 0.0410 | 0.0951 | 1/3 | 3/3 | 2/3 | 3/3 |
| CE-only Laya-512 | 0.320 ± 0.036 | 0.454 ± 0.049 | 0.701 ± 0.023 | 0.732 / 0.171 / 0.082 / 0.334 | 0.031 ± 0.068 | 0.0343 | 0.0994 | 2/3 | 3/3 | 2/3 | 3/3 |
| Kev-4B | 0.418 ± 0.006 | 0.579 ± 0.011 | 0.725 ± 0.009 | 0.913 / 0.360 / 0.116 / 0.552 | 0.195 ± 0.019 | 0.1061 | 0.0909 | 3/3 | 3/3 | 3/3 | 3/3 |
| Clef | 0.403 | 0.549 | 0.710 | 0.884 / 0.243 / 0.227 / 0.443 | 0.139 | 0.0696 | 0.0809 | +0.155 [+0.049, +0.250] | +0.193 [+0.088, +0.285] | +0.197 [+0.056, +0.329] | +0.251 [+0.110, +0.374] |
| Clef-flash | 0.452 | 0.531 | 0.672 | 0.899 / 0.216 / 0.328 / 0.447 | 0.117 | 0.0726 | 0.0861 | +0.205 [+0.042, +0.304] | +0.243 [+0.083, +0.339] | +0.179 [+0.031, +0.321] | +0.232 [+0.086, +0.372] |
| Jev | 0.540 | 0.578 | 0.732 | 0.888 / 0.258 / 0.609 / 0.460 | 0.228 | 0.1115 | 0.0809 | +0.293 [+0.095, +0.369] | +0.331 [+0.134, +0.399] | +0.227 [+0.080, +0.341] | +0.280 [+0.139, +0.386] |
| length-only | 0.247 | 0.352 | 0.685 | 0.794 / 0.183 / 0.117 / 0.119 | -0.034 | 0.0482 | 0.1182 | | | | |
| floor: all ID | 0.209 | 0.298 | 0.719 | 0.719 / 0.131 / 0.112 / 0.038 | -0.096 | 0.0000 | 0.1403 | | | | |
| base rate | | | | 0.719 / 0.131 / 0.112 / 0.038 | | | | | | | |

Comparisons: trained models give k/3 seeds whose 95% project-cluster interval excludes zero with the model ahead; zero-shot models give the difference [95% CI].

## Raw (appendix for zero-shot models)

| Model | Macro-F1 four-way | ID/OD/TD | AUPRC ID / OD / NIO / TD |
|---|---|---|---|
| CodeBERT CE | 0.251 ± 0.035 | 0.384 ± 0.028 | 0.903 / 0.509 / 0.094 / 0.121 |
| FlakyLens focal | 0.323 ± 0.045 | 0.454 ± 0.073 | 0.911 / 0.213 / 0.244 / 0.255 |
| RLCD Laya-512 | 0.266 ± 0.041 | 0.370 ± 0.043 | 0.740 / 0.267 / 0.077 / 0.251 |
| CE-only Laya-512 | 0.302 ± 0.027 | 0.426 ± 0.034 | 0.773 / 0.259 / 0.116 / 0.296 |
| Kev-4B | 0.394 ± 0.022 | 0.547 ± 0.027 | 0.894 / 0.660 / 0.120 / 0.524 |
| Clef | 0.394 | 0.576 | 0.836 / 0.287 / 0.094 / 0.464 |
| Clef-flash | 0.404 | 0.537 | 0.857 / 0.230 / 0.115 / 0.501 |
| Jev | 0.374 | 0.526 | 0.910 / 0.286 / 0.317 / 0.504 |

## Sensitivities (BCTS; without IDoFT overlap: 323 tests; iDoFT-sourced ID/OD/NIO: 893 tests)

| Model | Macro-F1 four-way, all | Without IDoFT-overlap tests | iDoFT-sourced three-way (ID/OD/NIO) |
|---|---|---|---|
| CodeBERT CE | 0.246 | 0.375 | 0.332 |
| FlakyLens focal | 0.300 | 0.367 | 0.311 |
| RLCD Laya-512 | 0.292 | 0.348 | 0.307 |
| CE-only Laya-512 | 0.320 | 0.391 | 0.317 |
| Kev-4B | 0.418 | 0.446 | 0.376 |
| Clef | 0.403 | 0.469 | 0.346 |
| Clef-flash | 0.452 | 0.415 | 0.429 |
| Jev | 0.540 | 0.446 | 0.525 |
| length-only | 0.247 | 0.266 | 0.296 |
| floor: all ID | 0.209 | 0.232 | 0.286 |

## Across datasets (raw; margins over the better floor)

FlakeBench: flaky-only macro-F1 over five categories, floor 0.181 (the category tables, `results/category_metrics/`). ReproFlake: four-way macro-F1, floor 0.209.

| Model | FlakeBench (margin) | ReproFlake (margin) | FlakeBench rank | ReproFlake rank |
|---|---|---|---|---|
| CodeBERT CE | 0.221 (+0.040) | 0.251 (+0.041) | 7 | 7 |
| FlakyLens focal | — (—) | 0.323 (+0.114) | — | — |
| RLCD Laya-512 | 0.411 (+0.230) | 0.266 (+0.057) | 5 | 6 |
| CE-only Laya-512 | 0.398 (+0.217) | 0.302 (+0.093) | 6 | 5 |
| Kev-4B | 0.640 (+0.459) | 0.394 (+0.185) | 3 | 3 |
| Clef | 0.688 (+0.507) | 0.394 (+0.185) | 1 | 2 |
| Clef-flash | 0.589 (+0.408) | 0.404 (+0.195) | 4 | 1 |
| Jev | 0.659 (+0.478) | 0.374 (+0.165) | 2 | 4 |
