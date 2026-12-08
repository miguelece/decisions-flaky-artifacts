# ADR 0005: RLCD Laya without micro-batch advantage normalization is the Stage 2 Laya; CE-only Laya is its ablation

- Status: accepted (2026-10-14)
- Evidence: the RLCD collapse time box (`scripts/rlcd_diagnosis.py`) and the stage-1 detection table; `results/rlcd_diagnosis/summary.json`; `results/detection_stage1/flakebench.md`

## Context

The pilot found that Laya's upstream RLCD recipe (cross-entropy plus a REINFORCE term on noisy samples, group-mean baseline) collapses on FlakeBench's one-hot labels, so Stage 1 planned CE-only Laya unless a time-boxed diagnosis fixed it. The diagnosis reproduced the collapse on the dev fold: P(flaky) ≈ 6e-9 on both classes within the first optimizer update, validation AUPRC 0.078, below length-only (0.088).

The diagnostics point at the advantage normalization. Once predictions saturate, the group-centred advantages are float32 noise (about 1e-8). Upstream divides them by their standard deviation over the micro-batch, which rescales that noise to 0.01–0.2, so REINFORCE keeps pushing in a consistent direction and the rare flaky items' CE gradient never pulls the model back. The upstream recipe was built for soft teacher targets, where rewards rarely saturate.

## Decision

1. Laya's RLCD loss divides nothing: the group-centred advantage is used as is (`adv_norm: none` in `src/models/laya_rlcd.py::rlcd_terms`; `configs/laya512_rlcd_advnone.yaml`). The other options (`global`, the upstream default; `item`) stay in the code for the diagnosis record.
2. RLCD Laya with this fix is the Laya carried into Stage 2 and the Javadoc comparison. CE-only Laya (`configs/laya512_ce.yaml`) runs beside it as the ablation arm, so the RLCD gain is measured at each stage rather than assumed.

Among six candidate fixes tried in the diagnosis's 3 GPU-hour box (1.70 used), this was the only one that learned without collapsing on epochs where REINFORCE was active: dev-fold validation AUPRC 0.157 at its best RL-active epoch, against 0.104 for CE-only Laya. It was chosen by a rule fixed before the variants finished (highest validation AUPRC among counting fixes).

## Consequences

- On the four fresh FlakeBench folds (one seed), RLCD Laya's pooled test AUPRC is 0.090 against CE-only's 0.079, higher on three of four folds. Its interval against length-only includes zero (+0.015 [−0.009, +0.043]), so the gain is not established.
- Its raw probabilities are lower and slightly worse calibrated (raw Brier skill −0.026 against −0.017), so it ranks better without being better calibrated raw.
- The mechanism is inferred from diagnostics on one seed and one dev fold, not proven. If later seeds show RLCD Laya at or below CE-only, the ablation arm already holds the comparison.
- Stage 2 runs both Laya variants, which costs about twice the Laya GPU time of a single variant.
- `rlcd_loss` keeps the upstream defaults; `tests/test_training_pieces.py` tests both options.
