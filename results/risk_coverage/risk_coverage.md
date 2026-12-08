# A18: risk-coverage with random and oracle references

`python scripts/risk_coverage.py`. T9's rule on folds 1-4 pooled per seed, raw and after Platt refitted per fold on validation tests. Risk = share of the automatically labelled tests whose label is wrong (labelled flaky when P(flaky) >= 0.5, most confident max(p, 1 - p) first). Grey: Kev-4B's labels in random order (flat) and with every correct label first (oracle). Dotted: labelling every test with the majority class. Coverage at error e is the largest share labelled with risk <= e. Random and oracle use each model's own labels; fine-tuned rows are mean ± SD over seeds 42-44.

Figure: `risk_coverage.png`. Checks passed: FlakeBench reproduces T9's AURC, coverage at 1%, full-coverage error and curves (every model, seed and method, and length-only) to 1e-9; IDoFT raw fold-averaged AUPRC reproduces A9 for every model to 1e-9.

## FlakeBench (8,210 tests, 276 flaky; majority-class error 0.0336)

### Raw

| Model | Error at full coverage | AURC (oracle / random) | Coverage at 0.5% error: model (oracle / random) | Coverage at 1% error: model (oracle / random) | Coverage at 2% error: model (oracle / random) |
|---|---|---|---|---|---|
| CodeBERT CE | 0.0336 ± 0.0000 | 0.0144 ± 0.0025 (0.0006 / 0.0336) | 0.138 ± 0.121 (0.971 / 0.000) | 0.344 ± 0.193 (0.976 / 0.000) | 0.795 ± 0.008 (0.986 / 0.000) |
| RLCD Laya-512 | 0.0340 ± 0.0007 | 0.0180 ± 0.0022 (0.0006 / 0.0340) | 0.040 ± 0.038 (0.971 / 0.000) | 0.163 ± 0.199 (0.976 / 0.000) | 0.677 ± 0.076 (0.986 / 0.000) |
| CE-only Laya-512 | 0.0340 ± 0.0007 | 0.0175 ± 0.0034 (0.0006 / 0.0340) | 0.073 ± 0.051 (0.971 / 0.000) | 0.243 ± 0.177 (0.976 / 0.000) | 0.714 ± 0.006 (0.986 / 0.000) |
| Kev-4B | 0.0423 ± 0.0015 | 0.0114 ± 0.0001 (0.0009 / 0.0423) | 0.307 ± 0.014 (0.962 / 0.000) | 0.514 ± 0.046 (0.967 / 0.000) | 0.843 ± 0.041 (0.977 / 0.000) |
| Clef | 0.1469 | 0.0666 (0.0114 / 0.1469) | 0.001 (0.857 / 0.000) | 0.001 (0.862 / 0.000) | 0.091 (0.870 / 0.000) |
| Clef-flash | 0.3844 | 0.4292 (0.0858 / 0.3844) | 0.000 (0.619 / 0.000) | 0.000 (0.622 / 0.000) | 0.000 (0.628 / 0.000) |
| Jev | 0.1711 | 0.0953 (0.0156 / 0.1711) | 0.003 (0.833 / 0.000) | 0.003 (0.837 / 0.000) | 0.003 (0.846 / 0.000) |
| Length-only | 0.0336 | 0.0149 (0.0006 / 0.0336) | 0.152 (0.971 / 0.000) | 0.356 (0.976 / 0.000) | 0.725 (0.986 / 0.000) |

### Platt

| Model | Error at full coverage | AURC (oracle / random) | Coverage at 0.5% error: model (oracle / random) | Coverage at 1% error: model (oracle / random) | Coverage at 2% error: model (oracle / random) |
|---|---|---|---|---|---|
| CodeBERT CE | 0.0347 ± 0.0017 | 0.0176 ± 0.0061 (0.0006 / 0.0347) | 0.058 ± 0.072 (0.970 / 0.000) | 0.261 ± 0.227 (0.975 / 0.000) | 0.749 ± 0.099 (0.985 / 0.000) |
| RLCD Laya-512 | 0.0338 ± 0.0002 | 0.0158 ± 0.0011 (0.0006 / 0.0338) | 0.081 ± 0.046 (0.971 / 0.000) | 0.273 ± 0.091 (0.976 / 0.000) | 0.723 ± 0.004 (0.986 / 0.000) |
| CE-only Laya-512 | 0.0344 ± 0.0004 | 0.0143 ± 0.0011 (0.0006 / 0.0344) | 0.181 ± 0.102 (0.970 / 0.000) | 0.315 ± 0.087 (0.975 / 0.000) | 0.722 ± 0.040 (0.985 / 0.000) |
| Kev-4B | 0.0345 ± 0.0006 | 0.0125 ± 0.0018 (0.0006 / 0.0345) | 0.208 ± 0.096 (0.970 / 0.000) | 0.373 ± 0.124 (0.975 / 0.000) | 0.862 ± 0.025 (0.985 / 0.000) |
| Clef | 0.0345 | 0.0120 (0.0006 / 0.0345) | 0.251 (0.970 / 0.000) | 0.404 (0.975 / 0.000) | 0.860 (0.985 / 0.000) |
| Clef-flash | 0.0339 | 0.0128 (0.0006 / 0.0339) | 0.206 (0.971 / 0.000) | 0.418 (0.976 / 0.000) | 0.813 (0.986 / 0.000) |
| Jev | 0.0336 | 0.0103 (0.0006 / 0.0336) | 0.347 (0.971 / 0.000) | 0.628 (0.976 / 0.000) | 0.881 (0.986 / 0.000) |
| Length-only | 0.0336 | 0.0149 (0.0006 / 0.0336) | 0.152 (0.971 / 0.000) | 0.356 (0.976 / 0.000) | 0.725 (0.986 / 0.000) |

## IDoFT (binary subset) (3,693 tests, 3,128 flaky; majority-class error 0.1530)

### Raw

| Model | Error at full coverage | AURC (oracle / random) | Coverage at 5% error: model (oracle / random) | Coverage at 10% error: model (oracle / random) |
|---|---|---|---|---|
| CodeBERT CE | 0.1535 | 0.0869 (0.0125 / 0.1535) | 0.061 (0.891 / 0.000) | 0.750 (0.940 / 0.000) |
| FlakyLens focal | 0.3812 ± 0.1438 | 0.3389 ± 0.1535 (0.0960 / 0.3812) | 0.002 ± 0.001 (0.651 / 0.000) | 0.002 ± 0.001 (0.688 / 0.000) |
| RLCD Laya-512 | 0.1501 ± 0.0023 | 0.0748 ± 0.0116 (0.0119 / 0.1501) | 0.341 ± 0.186 (0.894 / 0.000) | 0.743 ± 0.028 (0.944 / 0.000) |
| CE-only Laya-512 | 0.1501 ± 0.0023 | 0.0851 ± 0.0159 (0.0119 / 0.1501) | 0.237 ± 0.174 (0.894 / 0.000) | 0.640 ± 0.194 (0.944 / 0.000) |
| Kev-4B | 0.1342 ± 0.0033 | 0.0489 ± 0.0029 (0.0095 / 0.1342) | 0.571 ± 0.007 (0.911 / 0.000) | 0.874 ± 0.034 (0.962 / 0.000) |
| Clef | 0.7677 | 0.8225 (0.4287 / 0.7677) | 0.000 (0.245 / 0.000) | 0.000 (0.258 / 0.000) |
| Clef-flash | 0.8015 | 0.8048 (0.4807 / 0.8015) | 0.000 (0.209 / 0.000) | 0.000 (0.220 / 0.000) |
| Jev | 0.7474 | 0.8049 (0.3999 / 0.7474) | 0.000 (0.266 / 0.000) | 0.000 (0.281 / 0.000) |
| Length-only | 0.1530 | 0.1205 (0.0124 / 0.1530) | 0.024 (0.891 / 0.000) | 0.272 (0.941 / 0.000) |

### Platt

| Model | Error at full coverage | AURC (oracle / random) | Coverage at 5% error: model (oracle / random) | Coverage at 10% error: model (oracle / random) |
|---|---|---|---|---|
| CodeBERT CE | 0.1497 | 0.0850 (0.0118 / 0.1497) | 0.061 (0.895 / 0.000) | 0.751 (0.944 / 0.000) |
| FlakyLens focal | 0.1489 ± 0.0021 | 0.0900 ± 0.0090 (0.0117 / 0.1489) | 0.092 ± 0.074 (0.896 / 0.000) | 0.726 ± 0.039 (0.945 / 0.000) |
| RLCD Laya-512 | 0.1508 ± 0.0023 | 0.0714 ± 0.0074 (0.0120 / 0.1508) | 0.364 ± 0.097 (0.894 / 0.000) | 0.742 ± 0.037 (0.943 / 0.000) |
| CE-only Laya-512 | 0.1508 ± 0.0017 | 0.0744 ± 0.0072 (0.0120 / 0.1508) | 0.269 ± 0.049 (0.894 / 0.000) | 0.740 ± 0.074 (0.943 / 0.000) |
| Kev-4B | 0.1334 ± 0.0059 | 0.0708 ± 0.0124 (0.0094 / 0.1334) | 0.291 ± 0.174 (0.912 / 0.000) | 0.851 ± 0.036 (0.963 / 0.000) |
| Clef | 0.1530 | 0.1504 (0.0124 / 0.1530) | 0.017 (0.891 / 0.000) | 0.026 (0.941 / 0.000) |
| Clef-flash | 0.1530 | 0.1178 (0.0124 / 0.1530) | 0.019 (0.891 / 0.000) | 0.415 (0.941 / 0.000) |
| Jev | 0.1600 | 0.1204 (0.0136 / 0.1600) | 0.034 (0.884 / 0.000) | 0.170 (0.933 / 0.000) |
| Length-only | 0.1530 | 0.1205 (0.0124 / 0.1530) | 0.024 (0.891 / 0.000) | 0.272 (0.941 / 0.000) |

Notes: on FlakeBench, Kev-4B is its binary head (T9's row). Labelling every test non-flaky already errs at the flaky share, so coverage at 5% and 10% error is near 1 for any model and is not reported. On IDoFT the majority class is flaky. Hosted models answer once (no SD). CodeBERT CE on IDoFT has seed 42 only.
