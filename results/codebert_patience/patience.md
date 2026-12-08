# CodeBERT patience check

| Run | Seed | Fold | Best (restored) epoch p5 / p20 | Epochs run p5 / p20 | AUPRC p5 / p20 | Change | Seed SD of fold AUPRC (p5) | Brier skill p5 / p20 (primary) | Replay on the p20 history: restored p5 / p20 |
|---|---|---|---|---|---|---|---|---|---|
| codebert_ce_idoft | 42 | 4 | 5 / 5 | 10 / 25 | 0.916 / 0.922 | +0.006 | — | 0.055 / 0.019 (platt) | 5 / 5 |
| codebert_ce_idoft_comments | 42 | 4 | 5 / 5 | 10 / 25 | 0.937 / 0.938 | +0.001 | — | 0.112 / 0.119 (platt) | 5 / 5 |
| codebert_ls | 42 | 2 | 5 / 7 | 10 / 27 | 0.043 / 0.051 | +0.008 | 0.030 | -0.199 / -0.354 (platt) | 7 / 7 |
| codebert_ls_sixway | 42 | 2 | 5 / 5 | 10 / 25 | 0.064 / 0.057 | -0.007 | 0.008 | -0.304 / -0.267 (bcts) | 5 / 5 |
| codebert_ls_sixway | 43 | 2 | 5 / 5 | 10 / 25 | 0.066 / 0.067 | +0.000 | 0.008 | -0.193 / -0.317 (bcts) | 5 / 5 |
| codebert_ls_sixway | 44 | 2 | 6 / 14 | 11 / 34 | 0.052 / 0.057 | +0.005 | 0.008 | -0.493 / -0.295 (bcts) | 7 / 14 |

IDoFT detection release rule (CodeBERT CE, canonical IDoFT, folds 1-4, seed 42; raw AUPRC minus length-only):

| Fold 4 | AUPRC | vs length-only [95% CI] | Rule met | Brier skill Platt |
|---|---|---|---|---|
| patience 5 (as run) | 0.915 | +0.034 [+0.006, +0.066] | yes | 0.077 |
| fold 4 at patience 20 | 0.914 | +0.033 [+0.004, +0.066] | yes | 0.066 |

Javadoc kept minus stripped (reported only), CodeBERT CE:

| Fold 4 | AUPRC difference [95% CI] | Brier skill Platt difference [95% CI] |
|---|---|---|
| patience 5 (as run) | +0.012 [-0.003, +0.025] | +0.018 [-0.025, +0.052] |
| fold 4 of both arms at patience 20 | +0.010 [-0.003, +0.023] | +0.030 [-0.019, +0.073] |
