# Category mapping, FlakeBench ↔ ReproFlake (approved 2026-10-29)

Status: **approved as drafted, 2026-10-29**, with the concurrency sensitivity added (see below).

Definitions are the ones every model was trained and prompted with: FlakeBench's `src/pipeline.py::CATEGORY_DEFINITIONS` (the original one-line definitions) and ReproFlake's `REPROFLAKE_DEFINITIONS` (approved 2026-10-20). Counts are the scored test sets: FlakeBench's 276 flaky tests of 8,210, ReproFlake's 941.

## The table

| FlakeBench category | n | ReproFlake category | n | Kind | Justification |
|---|---:|---|---:|---|---|
| test order dependency | 90 | OD | 123 | one-to-one | The definitions are the same: "state left behind by other tests" (ReproFlake adds "that ran before it"). |
| async wait | 76 | TD | 36 | **merge** (with concurrency) | TD names "fixed waits" and "timeouts" explicitly, which is FlakeBench's "asynchronous work finishing within a fixed wait". |
| concurrency | 37 | TD | | **merge** (with async wait) | TD names "thread scheduling". FlakeBench's "shared state between threads" is wider than timing (a data race is not a duration), so this row is the loosest fit of the four. |
| unordered collections | 40 | ID | 677 | one-to-one, **ID wider** | ID's own example is "the iteration order of a hash-based collection". ID also covers other unspecified behavior (reflection order and more), which has no FlakeBench counterpart. |
| time | 33 | (none) | | **left out** | Clock, dates and time zones. TD is about durations, not the clock, and ID is about library behavior, not the environment. |
| (none) | | NIO | 105 | **left out** | NIO is a test polluting *its own* rerun. FlakeBench's order dependency is defined by *other* tests. |
| non-flaky | 7,934 | (no class) | | **dropped** | ReproFlake has only flaky tests. In FlakeBench → ReproFlake, the non-flaky probability is dropped before renormalizing. |

**Many-to-one merges:** one. FlakeBench's async wait + concurrency → TD: the two probabilities are summed in FlakeBench → ReproFlake, and both are scored as TD's class in ReproFlake → FlakeBench.

**The mapped label space is three classes on both sides:** ID ≈ unordered collections, OD ≈ test order dependency, TD ≈ async wait + concurrency.

## What each direction scores

| Direction | Target tests | Class shares (base rates) | Dropped |
|---|---|---|---|
| FlakeBench six-way models → ReproFlake | 836 (941 − 105 NIO) | ID 677 (81.0%), OD 123 (14.7%), TD 36 (4.3%) | NIO 105 |
| ReproFlake four-way models → FlakeBench | 243 flaky (276 − 33 time) | test order dependency 90 (37.0%), async wait + concurrency 113 (46.5%), unordered collections 40 (16.5%) | time 33; the 7,934 non-flaky tests |

## Lossy by construction (stated in the report)

- **The base rates flip.** Unordered collections (ID) is 16.5% of FlakeBench but 81.0% of ReproFlake, and TD is 46.5% against 4.3%. Each direction's floor (the target's category prior) is very different from the source's training prior. This is the shift the transfer measures, but much of macro F1 will reflect it.
- **Category is close to project on ReproFlake.** OD is 69% ormlite-core (85 of 123), and TD's 36 tests come from 10 projects (33% hadoop). NIO, at 95% junit-quickcheck, is excluded anyway. On FlakeBench, test order dependency is 47% wildfly (42 of 90).
- **ID is wider than unordered collections.** ReproFlake's ID tests that do not involve a collection still count as the mapped class.
- **Concurrency → TD is the weakest row.** A sensitivity drops concurrency (async wait alone as TD) to show how much the result depends on it (approved 2026-10-29).

## Models and saved weights

| Model | FlakeBench six-way weights | ReproFlake four-way weights |
|---|---|---|
| Kev-4B | **saved** (`~/kev_runs/kev4b_sixway`, 12 runs) | **saved** (`~/kev_runs/kev4b_reproflake`, 12 runs) |
| CodeBERT CE | not saved (`codebert_ce_sixway`) | not saved (`codebert_ce_reproflake`) |
| CE-only Laya | not saved (`laya512_ce_sixway`) | not saved (`laya512_ce_reproflake`) |
| RLCD Laya | not saved (`laya512_rlcd_advnone_sixway`) | not saved (`laya512_rlcd_advnone_reproflake`) |
| FlakyLens focal | (not trained six-way) | not saved (`codebert_focal_reproflake`) |

`~/codebert_checkpoints/codebert_ce_saved` is the binary FlakeBench CodeBERT, not the six-way one, so it does not serve the category transfer.

**Kev can run both directions without retraining.** Every other model needs retraining with `save_weights: true`. A rough estimate from the earlier runs' per-epoch times: about 15 GPU-h for the three FlakeBench six-way configs (CodeBERT 3.3, CE-only Laya 5.7, RLCD Laya 5.7) and about 2 GPU-h for the four ReproFlake configs. Each FlakeBench block is over 2 hours, so it needs project approval. A firmer estimate comes with that request.

Hosted models are zero-shot, so they are not a transfer result. Their in-dataset scores on the mapped classes are the reference.
