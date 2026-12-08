# Information and cost per arm

`python scripts/information_cost.py`. Sources per column in the script's docstring; each row's run folder or request log is in the JSON. Training examples are per fold (folds 1–4). Truncated: share of scored test inputs cut at the budget, over all seeds and folds. GPU-hours: training, summed over folds and seeds (CodeBERT and Laya include their own scoring). Hosted models take the whole input; their mean input tokens per request are shown instead of a budget.

| Model | Dataset | Task | Arm | Training examples per fold | Definitions in input | Budget (tokens) | Truncated: all / flaky | Training GPU-h (per run) | Inference |
|---|---|---|---|---|---|---|---|---|---|
| CodeBERT CE | FlakeBench | detection | test only | 4,969, 4,967, 4,952, 4,897 | no | 512 | 8.9% / 19.6% | 2.4 (0.20) | inside training run |
| RLCD Laya-512 | FlakeBench | detection | test only | 4,969, 4,967, 4,952, 4,897 | no | 512 | 6.5% / 14.1% | 7.6 (0.63) | inside training run |
| CE-only Laya-512 | FlakeBench | detection | test only | 4,969, 4,967, 4,952, 4,897 | no | 512 | 6.5% / 14.1% | 2.7 (0.22) | inside training run |
| Kev-4B | FlakeBench | detection | test only | 4,969, 4,967, 4,952, 4,897 | no | 7,552 | 0.0% / 0.0% | 7.9 (0.66) | 92 GPU-s per 1,000 tests |
| CodeBERT CE | FlakeBench | six-way | test only | 4,969, 4,967, 4,952, 4,897 | no | 512 | 8.9% / 19.6% | 1.7 (0.14) | inside training run |
| RLCD Laya-512 | FlakeBench | six-way | test only | 4,969, 4,967, 4,952, 4,897 | yes | 512 | 9.6% / 20.3% | 3.0 (0.25) | inside training run |
| CE-only Laya-512 | FlakeBench | six-way | test only | 4,969, 4,967, 4,952, 4,897 | yes | 512 | 9.6% / 20.3% | 3.0 (0.25) | inside training run |
| Kev-4B | FlakeBench | six-way | test only | 4,969, 4,967, 4,952, 4,897 | yes | 7,552 | 0.0% / 0.0% | 10.0 (0.84) | 106 GPU-s per 1,000 tests |
| CodeBERT CE | IDoFT | detection | test only | 2,242, 2,198, 2,242, 2,209 | no | 512 | 15.8% / 16.2% | 0.3 (0.07) | inside training run |
| FlakyLens focal | IDoFT | detection | test only | 2,242, 2,198, 2,242, 2,209 | no | 512 | 15.8% / 16.2% | 0.9 (0.07) | inside training run |
| RLCD Laya-512 | IDoFT | detection | test only | 2,242, 2,198, 2,242, 2,209 | no | 512 | 12.4% / 12.7% | 1.7 (0.14) | inside training run |
| CE-only Laya-512 | IDoFT | detection | test only | 2,242, 2,198, 2,242, 2,209 | no | 512 | 12.4% / 12.7% | 1.8 (0.15) | inside training run |
| Kev-4B | IDoFT | detection | test only | 2,242, 2,198, 2,242, 2,209 | no | 7,552 | 0.0% / 0.0% | 4.6 (0.39) | 344 GPU-s per 1,000 tests |
| Kev-4B | IDoFT | detection | context | 2,242, 2,198, 2,242, 2,209 | no | 7,552 | 0.0% / 0.0% | 15.1 (1.26) | 243 GPU-s per 1,000 tests |
| CodeBERT CE | ReproFlake | four-way | test only | 534, 557, 589, 594 | no | 512 | 13.2% / 13.2% | 0.2 (0.01) | inside training run |
| FlakyLens focal | ReproFlake | four-way | test only | 534, 557, 589, 594 | no | 512 | 13.2% / 13.2% | 0.2 (0.02) | inside training run |
| RLCD Laya-512 | ReproFlake | four-way | test only | 534, 557, 589, 594 | yes | 512 | 13.9% / 13.9% | 0.4 (0.03) | inside training run |
| CE-only Laya-512 | ReproFlake | four-way | test only | 534, 557, 589, 594 | yes | 512 | 13.9% / 13.9% | 0.4 (0.03) | inside training run |
| Kev-4B | ReproFlake | four-way | test only | 534, 557, 589, 594 | yes | 7,552 | 0.0% / 0.0% | 1.4 (0.12) | 193 GPU-s per 1,000 tests |
| Kev-4B | ReproFlake | four-way | context (F7) | 534, 557, 589, 594 | yes | 7,552 | 0.0% / 0.0% | 3.6 (0.30) | 249 GPU-s per 1,000 tests |
| FlakyLens focal | FlakeBench | detection | test only | 4,969, 4,967, 4,952, 4,897 | no | 512 | 8.9% / 19.6% | 1.6 (0.13) | inside training run |
| FlakyLens focal | FlakeBench | six-way | test only | 4,969, 4,967, 4,952, 4,897 | no | 512 | 8.9% / 19.6% | 1.7 (0.14) | inside training run |
| Clef | FlakeBench | detection (six-way answer) | test only | 0, 0, 0, 0 | yes | whole input (mean 411 tokens) | 0.0% | 0 | $0.099 per 1,000 tests |
| Clef | FlakeBench | six-way | test only | 0, 0, 0, 0 | yes | whole input (mean 411 tokens) | 0.0% | 0 | $0.099 per 1,000 tests |
| Clef | IDoFT | detection | test only | 0, 0, 0, 0 | no | whole input (mean 381 tokens) | 0.0% | 0 | $0.092 per 1,000 tests |
| Clef | ReproFlake | four-way | test only | 0, 0, 0, 0 | yes | whole input (mean 442 tokens) | 0.0% | 0 | $0.106 per 1,000 tests |
| Clef-flash | FlakeBench | detection (six-way answer) | test only | 0, 0, 0, 0 | yes | whole input (mean 411 tokens) | 0.0% | 0 | $0.037 per 1,000 tests |
| Clef-flash | FlakeBench | six-way | test only | 0, 0, 0, 0 | yes | whole input (mean 411 tokens) | 0.0% | 0 | $0.037 per 1,000 tests |
| Clef-flash | IDoFT | detection | test only | 0, 0, 0, 0 | no | whole input (mean 381 tokens) | 0.0% | 0 | $0.034 per 1,000 tests |
| Clef-flash | ReproFlake | four-way | test only | 0, 0, 0, 0 | yes | whole input (mean 442 tokens) | 0.0% | 0 | $0.040 per 1,000 tests |
| Jev | FlakeBench | detection (six-way answer) | test only | 0, 0, 0, 0 | yes | whole input (mean 621 tokens) | 0.0% | 0 | $0.026 per 1,000 tests |
| Jev | FlakeBench | six-way | test only | 0, 0, 0, 0 | yes | whole input (mean 621 tokens) | 0.0% | 0 | $0.026 per 1,000 tests |
| Jev | IDoFT | detection | test only | 0, 0, 0, 0 | no | whole input (mean 600 tokens) | 0.0% | 0 | $0.025 per 1,000 tests |
| Jev | ReproFlake | four-way | test only | 0, 0, 0, 0 | yes | whole input (mean 666 tokens) | 0.0% | 0 | $0.028 per 1,000 tests |
| Jev | IDoFT | detection | context | 0, 0, 0, 0 | no | whole input (mean 1220 tokens) | 0.0% | 0 | $0.051 per 1,000 tests |
| Jev | IDoFT | detection | context + sentence | 0, 0, 0, 0 | no | whole input (mean 1256 tokens) | 0.0% | 0 | $0.053 per 1,000 tests |
| Jev | ReproFlake | four-way | context | 0, 0, 0, 0 | yes | whole input (mean 1186 tokens) | 0.0% | 0 | $0.050 per 1,000 tests |
| Jev | ReproFlake | four-way | context + sentence | 0, 0, 0, 0 | yes | whole input (mean 1222 tokens) | 0.0% | 0 | $0.051 per 1,000 tests |

## Truncation per category (multi-class tasks, local models)

| Model | Dataset | Arm | Per category |
|---|---|---|---|
| CodeBERT CE | FlakeBench | test only | test order dependency 4.4%, concurrency 29.7%, async wait 39.5%, unordered collections 10.0%, time 15.2%, non-flaky 8.5% |
| RLCD Laya-512 | FlakeBench | test only | test order dependency 4.4%, concurrency 32.4%, async wait 39.5%, unordered collections 10.0%, time 18.2%, non-flaky 9.3% |
| CE-only Laya-512 | FlakeBench | test only | test order dependency 4.4%, concurrency 32.4%, async wait 39.5%, unordered collections 10.0%, time 18.2%, non-flaky 9.3% |
| Kev-4B | FlakeBench | test only | test order dependency 0.0%, concurrency 0.0%, async wait 0.0%, unordered collections 0.0%, time 0.0%, non-flaky 0.0% |
| CodeBERT CE | ReproFlake | test only | ID 15.7%, OD 3.3%, NIO 1.0%, TD 36.1% |
| FlakyLens focal | ReproFlake | test only | ID 15.7%, OD 3.3%, NIO 1.0%, TD 36.1% |
| RLCD Laya-512 | ReproFlake | test only | ID 16.7%, OD 3.3%, NIO 1.0%, TD 36.1% |
| CE-only Laya-512 | ReproFlake | test only | ID 16.7%, OD 3.3%, NIO 1.0%, TD 36.1% |
| Kev-4B | ReproFlake | test only | ID 0.0%, OD 0.0%, NIO 0.0%, TD 0.0% |
| Kev-4B | ReproFlake | context (F7) | ID 0.0%, OD 0.0%, NIO 0.0%, TD 0.0% |
| FlakyLens focal | FlakeBench | test only | test order dependency 4.4%, concurrency 29.7%, async wait 39.5%, unordered collections 10.0%, time 15.2%, non-flaky 8.5% |

## Definitions: sources

- CE-only Laya-512, detection: no (binary question)
- CE-only Laya-512, four-way: yes (src/pipeline.py:60; used at src/pipeline.py:184)
- CE-only Laya-512, six-way: yes (src/pipeline.py:48; used at src/pipeline.py:184)
- Clef, detection (six-way answer): yes (src/pipeline.py:48; used at src/api/systemone.py:54)
- Clef, detection: no (binary question)
- Clef, four-way: yes (src/pipeline.py:60; used at src/api/systemone.py:57)
- Clef, six-way: yes (src/pipeline.py:48; used at src/api/systemone.py:54)
- Clef-flash, detection (six-way answer): yes (src/pipeline.py:48; used at src/api/systemone.py:54)
- Clef-flash, detection: no (binary question)
- Clef-flash, four-way: yes (src/pipeline.py:60; used at src/api/systemone.py:57)
- Clef-flash, six-way: yes (src/pipeline.py:48; used at src/api/systemone.py:54)
- CodeBERT CE, detection: no (code only (src/models/codebert.py))
- CodeBERT CE, four-way: no (code only (src/models/codebert.py))
- CodeBERT CE, six-way: no (code only (src/models/codebert.py))
- FlakyLens focal, detection: no (code only (src/models/codebert.py))
- FlakyLens focal, four-way: no (code only (src/models/codebert.py))
- FlakyLens focal, six-way: no (code only (src/models/codebert.py))
- Jev, detection (six-way answer): yes (src/pipeline.py:48; used at src/api/systemone.py:54)
- Jev, detection: no (binary question)
- Jev, four-way: yes (src/pipeline.py:60; used at src/api/systemone.py:57)
- Jev, six-way: yes (src/pipeline.py:48; used at src/api/systemone.py:54)
- Kev-4B, detection: no (binary question)
- Kev-4B, four-way: yes (src/pipeline.py:60; used at scripts/kev_data.py:38)
- Kev-4B, six-way: yes (src/pipeline.py:48; used at scripts/kev_data.py:40)
- RLCD Laya-512, detection: no (binary question)
- RLCD Laya-512, four-way: yes (src/pipeline.py:60; used at src/pipeline.py:184)
- RLCD Laya-512, six-way: yes (src/pipeline.py:48; used at src/pipeline.py:184)
