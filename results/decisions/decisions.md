# Decision analysis

FlakeBench folds 1-4 pooled (8210 tests, 276 flaky). Mean ± SD over seeds for local models (one value when one seed); hosted models are zero-shot. Label = flaky iff P(flaky) >= 0.5; tests auto-labelled most confident first. AURC: lower is better; minus length-only by project-clustered paired bootstrap (1,000 resamples).

**Cost ratios are assumptions for illustration, not measurements.**

| Model | Variant | Seeds | AURC | AURC minus length-only | Coverage at 1% / 5% / 10% error | Error at full coverage | Cost per 1,000, 10x / 50x |
|---|---|---|---|---|---|---|---|
| codebert_ce | raw | 42, 43, 44 | 0.0144 ± 0.0025 | -0.0005 ± 0.0025 (0/3 with interval below zero) | 0.344 ± 0.193 / 1.000 ± 0.000 / 1.000 ± 0.000 | 0.0336 ± 0.0000 | 33.6 ± 0.0 / 33.6 ± 0.0 |
| codebert_ce | platt | 42, 43, 44 | 0.0176 ± 0.0061 | +0.0028 ± 0.0061 (0/3 with interval below zero) | 0.261 ± 0.227 / 1.000 ± 0.000 / 1.000 ± 0.000 | 0.0347 ± 0.0017 | 38.9 ± 9.1 / 47.8 ± 24.6 |
| codebert_focal_flakebench | raw | 42, 43, 44 | 0.0719 ± 0.0621 | +0.0570 ± 0.0621 (0/3 with interval below zero) | 0.008 ± 0.014 / 0.667 ± 0.577 / 1.000 ± 0.000 | 0.0611 ± 0.0237 | 140.5 ± 134.4 / 333.1 ± 377.1 |
| codebert_focal_flakebench | platt | 42, 43, 44 | 0.0161 ± 0.0009 | +0.0012 ± 0.0009 (0/3 with interval below zero) | 0.202 ± 0.074 / 1.000 ± 0.000 / 1.000 ± 0.000 | 0.0352 ± 0.0015 | 34.8 ± 2.1 / 33.6 ± 0.0 |
| laya512_rlcd_advnone | raw | 42, 43, 44 | 0.0180 ± 0.0022 | +0.0031 ± 0.0022 (0/3 with interval below zero) | 0.163 ± 0.199 / 1.000 ± 0.000 / 1.000 ± 0.000 | 0.0340 ± 0.0007 | 33.6 ± 0.0 / 33.6 ± 0.0 |
| laya512_rlcd_advnone | platt | 42, 43, 44 | 0.0158 ± 0.0011 | +0.0010 ± 0.0011 (0/3 with interval below zero) | 0.273 ± 0.091 / 1.000 ± 0.000 / 1.000 ± 0.000 | 0.0338 ± 0.0002 | 33.6 ± 0.0 / 33.6 ± 0.0 |
| laya512_ce | raw | 42, 43, 44 | 0.0175 ± 0.0034 | +0.0026 ± 0.0034 (0/3 with interval below zero) | 0.243 ± 0.177 / 1.000 ± 0.000 / 1.000 ± 0.000 | 0.0340 ± 0.0007 | 33.6 ± 0.0 / 33.6 ± 0.0 |
| laya512_ce | platt | 42, 43, 44 | 0.0143 ± 0.0011 | -0.0005 ± 0.0011 (0/3 with interval below zero) | 0.315 ± 0.087 / 1.000 ± 0.000 / 1.000 ± 0.000 | 0.0344 ± 0.0004 | 33.6 ± 0.0 / 33.6 ± 0.0 |
| kev4b | raw | 42, 43, 44 | 0.0114 ± 0.0001 | -0.0035 ± 0.0001 (3/3 with interval below zero) | 0.514 ± 0.046 / 1.000 ± 0.000 / 1.000 ± 0.000 | 0.0423 ± 0.0015 | 60.3 ± 9.4 / 51.7 ± 31.5 |
| kev4b | platt | 42, 43, 44 | 0.0125 ± 0.0018 | -0.0023 ± 0.0018 (1/3 with interval below zero) | 0.373 ± 0.124 / 1.000 ± 0.000 / 1.000 ± 0.000 | 0.0345 ± 0.0006 | 33.6 ± 0.0 / 33.6 ± 0.0 |
| clef | raw | zero-shot | 0.0666 | +0.0518 (0/1 with interval below zero) | 0.001 / 0.400 / 0.785 | 0.1469 | 188.1 / 39.7 |
| clef | platt | zero-shot | 0.0120 | -0.0029 (1/1 with interval below zero) | 0.404 / 1.000 / 1.000 | 0.0345 | 33.6 / 33.6 |
| clef-flash | raw | zero-shot | 0.4292 | +0.4143 (0/1 with interval below zero) | 0.000 / 0.000 / 0.000 | 0.3844 | 509.0 / 100.5 |
| clef-flash | platt | zero-shot | 0.0128 | -0.0021 (0/1 with interval below zero) | 0.418 / 1.000 / 1.000 | 0.0339 | 33.6 / 33.6 |
| jev | raw | zero-shot | 0.0953 | +0.0804 (0/1 with interval below zero) | 0.003 / 0.157 / 0.537 | 0.1711 | 584.0 / 1124.5 |
| jev | platt | zero-shot | 0.0103 | -0.0045 (1/1 with interval below zero) | 0.628 / 1.000 / 1.000 | 0.0336 | 33.6 / 33.6 |
| length-only | — | — | 0.0149 | — | 0.356 / 1.000 / 1.000 | 0.0336 | 33.6 / 33.6 |

Review every failure: 33.6 per 1,000 tests at either ratio (one unnecessary review per flaky test). Cost-minimising thresholds on P(flaky): 10x > 0.909, 50x > 0.980.
