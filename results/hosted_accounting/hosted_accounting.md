# Hosted answer accounting

`python scripts/hosted_accounting.py`. One row per saved answer file, question and arm. Requests: the (test, question) pairs the file must answer, which are the frozen folds' tests for scored rows and the ids asked for the version controls (not scored). POSTs: requests sent, one saved answer or one logged failed attempt each. Failed: pairs without an answer after every attempt. Retried: answered after more than one attempt. Sum off: probabilities summing to 1 by more than 1e-6 (all within Jev's 2-decimal rounding: column 'within 0.01').

| Exp. | Model | Dataset | Question | Arm | Requests | Answered | Failed | Retried | POSTs | Failed attempts (HTTP status) | Parse errors | Bad options / out of range | Sum off (within 0.01) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| zero-shot | Clef | FlakeBench | flaky | test only | 8,210 | 8,210 | 0 | 0 | 8,210 | — | 0 | 0 / 0 | 0 (0) |
| zero-shot | Clef | FlakeBench | category | test only | 8,210 | 8,210 | 0 | 1 | 8,211 | connection/timeout: 1 | 0 | 0 / 0 | 0 (0) |
| zero-shot | Clef | IDoFT | flaky | test only | 3,693 | 3,693 | 0 | 0 | 3,693 | — | 0 | 0 / 0 | 0 (0) |
| zero-shot | Clef-flash | FlakeBench | flaky | test only | 8,210 | 8,210 | 0 | 1 | 8,211 | 429: 1 | 0 | 0 / 0 | 0 (0) |
| zero-shot | Clef-flash | FlakeBench | category | test only | 8,210 | 8,210 | 0 | 0 | 8,210 | — | 0 | 0 / 0 | 0 (0) |
| zero-shot | Clef-flash | IDoFT | flaky | test only | 3,693 | 3,693 | 0 | 0 | 3,693 | — | 0 | 0 / 0 | 0 (0) |
| zero-shot | Jev | FlakeBench | flaky | test only | 8,210 | 8,210 | 0 | 0 | 8,210 | — | 0 | 0 / 0 | 0 (0) |
| zero-shot | Jev | FlakeBench | category | test only | 8,210 | 8,210 | 0 | 0 | 8,210 | — | 0 | 0 / 0 | 112 (112) |
| zero-shot | Jev | IDoFT | flaky | test only | 3,693 | 3,693 | 0 | 0 | 3,693 | — | 0 | 0 / 0 | 0 (0) |
| ReproFlake | Clef | ReproFlake | fourway | test only | 941 | 941 | 0 | 0 | 941 | — | 0 | 0 / 0 | 0 (0) |
| ReproFlake | Clef-flash | ReproFlake | fourway | test only | 941 | 941 | 0 | 0 | 941 | — | 0 | 0 / 0 | 0 (0) |
| ReproFlake | Jev | ReproFlake | fourway | test only | 941 | 941 | 0 | 0 | 941 | — | 0 | 0 / 0 | 15 (15) |
| context | Jev | IDoFT | flaky | context | 3,693 | 3,693 | 0 | 2 | 3,695 | connection/timeout: 2 | 0 | 0 / 0 | 0 (0) |
| context | Jev | IDoFT | flaky | context + sentence | 3,693 | 3,693 | 0 | 0 | 3,693 | — | 0 | 0 / 0 | 0 (0) |
| context | Jev | IDoFT | flaky | version control (not scored) | 20 | 20 | 0 | 0 | 20 | — | 0 | 0 / 0 | 0 (0) |
| context | Jev | ReproFlake | fourway | context | 941 | 941 | 0 | 0 | 941 | — | 0 | 0 / 0 | 14 (14) |
| context | Jev | ReproFlake | fourway | context + sentence | 941 | 941 | 0 | 0 | 941 | — | 0 | 0 / 0 | 17 (17) |
| context | Jev | ReproFlake | fourway | version control (not scored) | 10 | 10 | 0 | 0 | 10 | — | 0 | 0 / 0 | 0 (0) |
| context repeat | Jev | IDoFT | flaky | test only (run 2) | 3,693 | 3,693 | 0 | 0 | 3,693 | — | 0 | 0 / 0 | 0 (0) |
| context repeat | Jev | IDoFT | flaky | context (run 2) | 3,693 | 3,693 | 0 | 0 | 3,693 | — | 0 | 0 / 0 | 0 (0) |
| context repeat | Jev | IDoFT | flaky | context + sentence (run 2) | 3,693 | 3,693 | 0 | 0 | 3,693 | — | 0 | 0 / 0 | 0 (0) |
| context repeat | Jev | IDoFT | flaky | version control (not scored) | 20 | 20 | 0 | 0 | 20 | — | 0 | 0 / 0 | 0 (0) |
| context repeat | Jev | ReproFlake | fourway | test only (run 2) | 941 | 941 | 0 | 0 | 941 | — | 0 | 0 / 0 | 0 (0) |
| context repeat | Jev | ReproFlake | fourway | context (run 2) | 941 | 941 | 0 | 0 | 941 | — | 0 | 0 / 0 | 0 (0) |
| context repeat | Jev | ReproFlake | fourway | context + sentence (run 2) | 941 | 941 | 0 | 0 | 941 | — | 0 | 0 / 0 | 0 (0) |
| context repeat | Jev | ReproFlake | fourway | version control (not scored) | 10 | 10 | 0 | 0 | 10 | — | 0 | 0 / 0 | 0 (0) |

**Scored rows, total:** 86,332 requests, 86,332 answered, 0 failed, 4 retried, 86,336 POSTs, 0 parse errors, 0 answers with other options, 0 out of range, 158 sums off by more than 1e-6 (all 158 within 0.01), 0 duplicates, 0 answers outside the scored tests.

**Recomputed rows (missing answers scored as wrong):** none; no scored row has a failed request.

## How each scorer treats a missing or unparseable answer

| Scorer | Reads | Missing or unparseable answer | Code |
|---|---|---|---|
| Harness (all four experiments) | every request | an answer that does not parse is logged to failures.jsonl and never written to the answer file, so downstream it is a missing answer | `src/api/systemone.py:264` |
| Harness (all four experiments) | every request | probabilities are saved as returned: no renormalization, no clipping | `src/api/systemone.py:109` |
| scripts/hosted_zeroshot_score.py::answers, pooled | E13 six-way and binary heads | a missing (test, question) raises KeyError and the run stops | `scripts/hosted_zeroshot_score.py:69` |
| scripts/hosted_zeroshot_score.py::pooled_detection | E13 detection (Platt) | a missing (test, question) raises KeyError and the run stops | `scripts/hosted_zeroshot_score.py:109` |
| scripts/reproflake_scores.py::hosted_logits | E17 four-way | any missing test returns None; the model is then listed under 'Missing (not scored yet)' and gets no row | `scripts/reproflake_scores.py:116` |
| scripts/context_score.py::jev_rows | F7 Jev arms (and E13/E17 files as F7's test-only arm) | any missing or duplicated test stops the run (SystemExit) | `scripts/context_score.py:334` |
| scripts/jev_repeat.py | J run-2 arms | reads through context_score.py::jev_rows: stops the run | `scripts/jev_repeat.py:142` |
| scripts/usefulness.py::hosted_scores | F6 review budgets (E13 answers) | a test without a score raises ValueError in score_detection and the run stops | `scripts/usefulness.py:219` |
| src/calibration/posthoc.py::BiasCorrectedTS | every BCTS row | softmax of the log probabilities: a row's sum off 1 shifts its logits equally and changes nothing | `src/calibration/posthoc.py:150` |

## Jev's rounded sums

Renormalizing an answer changes neither its argmax (macro-F1, accuracy) nor a softmax calibrator's output (BCTS, TS: a row's log-probabilities shift by one constant). It changes the raw P(flaky) = 1 - P(non-flaky) behind FlakeBench detection, in 112 of Jev's 8,210 answers. Fold-averaged detection AUPRC, as saved / renormalized: raw 0.1374 / 0.1377; platt 0.1374 / 0.1377.

## Setup sentence

0 of 86,332 hosted answers failed to parse or never arrived (they would be scored as wrong); 4 were answered after a retried transient error. Jev rounds its probabilities to two decimals, so 158 of its multi-class answers sum to 1 only within 0.01; they are scored as returned.
