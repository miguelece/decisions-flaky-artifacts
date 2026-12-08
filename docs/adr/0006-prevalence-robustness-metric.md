# ADR 0006: "Robust to prevalence" is judged on the flaky-class ECE over all tests

- Status: accepted (2026-10-19); amended 2026-11-03: Brier skill decides, see the amendment below
- Evidence: `results/prevalence/prevalence.{json,md}`; `scripts/prevalence.py`; `results/metric_definitions/metric_definitions.md`

## Context

The study design's prevalence rule ("Prevalence experiments") says a model is robust if its "flaky-only ECE stays within its 85%-share bootstrap interval across all shares". In this project's metrics, "flaky-only" means the flaky tests alone (`src/eval/metrics.py::report`, `flaky_only`; an early project decision).

The resampled test sets (`src/data/resample.py`) change only the class mix. For any calibration whose probabilities do not depend on the test set (raw, TS, Platt, BCTS), the flaky tests' probabilities are the same at every share, so ECE on the flaky tests alone moves only by resampling noise. In the prevalence experiment (natural training) every such method passed that check on every seed (for example CodeBERT CE with Platt: 0.926 at every share), while its ECE over all tests went from 0.008 at 3% to 0.78 at 85%. Only Platt/BCTS + EM, the one method that adapts to the test set, failed it. The literal rule therefore certifies exactly the methods that do not cope with a share shift and rejects the one that partly does.

## Decision

1. The robustness verdict uses the flaky-class ECE over all tests (`ece(P(flaky), y)` on each pooled draw): robust if its mean at every share lies inside the 2.5–97.5 percentile interval of the 200 draws at 85%.
2. The ECE on the flaky tests alone is still computed and reported, marked "reported only".
3. Brier skill is reported beside it, as for every calibration verdict (ADR 0002).

## Consequences

- Prevalence-experiment verdict: no model (natural-mix or balanced, trained or zero-shot) is robust under any correction.
- The design's wording conflicts with this reading; the design text is to be reworded to match.
- The all-tests ECE mixes calibration on both classes, so at extreme shares it is dominated by the majority class; signed gap and Brier skill are reported per share so that effect stays visible.

## Amendment: Brier skill decides (2026-11-03)

Superseding decision 1. Under the earlier rule, no draw-independent method could pass, and the design's literal wording passed them all by construction. Neither reading was a calibration verdict resting on Brier skill, as ADR 0002 asks.

1. A model and method is **robust at a share** when Brier skill has its 2.5–97.5 percentile draw interval above zero on every seed. The Brier skill is taken against a constant forecast at each test fold's own flaky share in the draw (the design's reference rule). It is **robust to prevalence** when that holds at every share.
2. Flaky-class ECE over all tests, its 85%-share check, the ECE on the flaky tests alone, and Brier skill at each fold's training share are reported beside it.
3. Result (`results/metric_definitions/metric_definitions.md`, "Prevalence: one criterion"): no model and no method is robust (0 of 30 rows). The verdict is unchanged. At 85% every row's Brier skill under the rule is below zero.
4. The design's robustness sentence and the prevalence figure's caption (`scripts/figures.py`) are to state this criterion.
