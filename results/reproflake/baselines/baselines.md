# ReproFlake baselines

941 tests: ID 677, OD 123, NIO 105, TD 36. NIO: fold 1 tests 100 of 105 with 5 in training.

| Baseline | Macro-F1 four-way [95% CI] | Per-fold mean | Macro-F1 ID/OD/TD [95% CI] | Accuracy | AUPRC ID / OD / NIO / TD (base rate) |
|---|---|---|---|---|---|
| Floor: most common training category | 0.209 | — | 0.298 | 0.719 | base rates only |
| Floor: draws at training shares | 0.209 ± 0.011 | — | 0.315 ± 0.015 | — | — |
| length | 0.247 [0.197, 0.306] | 0.251 | 0.352 [0.293, 0.426] | 0.685 | 0.794 (0.719) / 0.183 (0.131) / 0.117 (0.112) / 0.119 (0.038) |
| length+boundary | 0.230 [0.183, 0.294] | 0.239 | 0.329 [0.273, 0.413] | 0.676 | 0.826 (0.719) / 0.200 (0.131) / 0.135 (0.112) / 0.082 (0.038) |
