# One Clef detection score

`python scripts/clef_score.py`.

## Definition line (for the second preliminary analysis)

Clef's FlakeBench detection score is P(flaky) = 1 − P(not flaky) from its six-way answer, the same score as Clef-flash and Jev and as the first preliminary analysis. On IDoFT every hosted model was asked only whether the test is flaky, so Clef, Clef-flash and Jev all use P(flaky) from that binary answer there.

## Checks

| Output | Uses the six-way score | Detail |
|---|---|---|
| Usefulness: FlakeBench detection row | yes | rows: ['Clef (six-way P(flaky))'] |
| Worked examples: FlakeBench detection examples carry a Clef score | yes | 9 examples |
| Decision analysis: Clef primary calibration | yes | primary: platt |
| Prevalence experiment: Clef question | yes | question: category |
| Report package tables.md: no binary Clef row | yes |  |
| Report package usefulness-detection.tex: no binary Clef row | yes |  |

## Clef on FlakeBench detection (six-way score)

- AUPRC, fold-averaged: 0.152 [0.110, 0.218] (the report package's detection table; the binary answer gave 0.126, `results/names_in_input`).
- AUPRC, pooled: 0.127 [0.084, 0.189] (the first preliminary analysis's 0.127 is this value, rounded).
- Flaky per 100 reviewed: top 1% 21.9 [11.0, 35.0], top 5% 18.8 [11.8, 25.8], top 10% 13.8 [9.4, 18.8] (usefulness tables).
- Risk-coverage AURC (decision analysis): raw 0.0666, Platt 0.0120.
