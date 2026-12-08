# Category transfer without the FlakeBench–ReproFlake overlap

`python scripts/transfer_overlap.py`. The category transfer's scoring (main mapping: ID, OD, TD), with the target's test set reduced; the models are the transfer's (trained with these tests). Mean ± SD over seeds; k/3 = seeds whose paired project-clustered interval excludes zero (above / below).

- **Overlap** (identical model input): ReproFlake 45 tests {'ID': 7, 'OD': 38}, FlakeBench 65 rows {'non-flaky': 33, 'test order dependency': 28, 'unordered collections': 4}.
- **Shared repositories** (by repository name, forks included): 30; ReproFlake 378 tests, FlakeBench 2910 tests.

## FlakeBench → ReproFlake

| Target set | n | Model | Method | Transfer macro-F1 | In-dataset macro-F1 | Transfer − floor | Transfer − in-dataset | OD F1 transfer / in-dataset |
|---|---|---|---|---|---|---|---|---|
| All tests (as in the category transfer) | 836 | Kev-4B | raw | 0.657 ± 0.020 | 0.547 ± 0.027 | +0.342 (3/3 above) | +0.110 (0/3) | 0.518 / 0.262 |
| All tests (as in the category transfer) | 836 | Kev-4B | BCTS (flagged) | 0.456 ± 0.038 | 0.581 ± 0.011 | +0.140 (3/3 above) | -0.125 (2/3 below) | 0.362 / 0.314 |
| All tests (as in the category transfer) | 836 | CodeBERT CE | raw | 0.292 ± 0.080 | 0.384 ± 0.028 | -0.023 (1/3 below) | -0.091 (1/3 below) | 0.195 / 0.250 |
| All tests (as in the category transfer) | 836 | CodeBERT CE | BCTS (flagged) | 0.295 ± 0.077 | 0.354 ± 0.019 | -0.020 (1/3 below) | -0.059 (1/3 below) | 0.146 / 0.094 |
| All tests (as in the category transfer) | 836 | CE-only Laya-512 | raw | 0.222 ± 0.023 | 0.426 ± 0.034 | -0.094 (3/3 below) | -0.204 (3/3 below) | 0.175 / 0.068 |
| All tests (as in the category transfer) | 836 | CE-only Laya-512 | BCTS (flagged) | 0.358 ± 0.082 | 0.453 ± 0.071 | +0.043 (0/3) | -0.095 (1/3 below) | 0.428 / 0.154 |
| All tests (as in the category transfer) | 836 | RLCD Laya-512 | raw | 0.292 ± 0.112 | 0.370 ± 0.043 | -0.023 (0/3) | -0.078 (0/3) | 0.308 / 0.033 |
| All tests (as in the category transfer) | 836 | RLCD Laya-512 | BCTS (flagged) | 0.317 ± 0.123 | 0.423 ± 0.014 | +0.001 (1/3 below) | -0.106 (1/3 below) | 0.285 / 0.111 |
| Without the overlap | 791 | Kev-4B | raw | 0.626 ± 0.020 | 0.538 ± 0.034 | +0.317 (3/3 above) | +0.088 (0/3) | 0.426 / 0.202 |
| Without the overlap | 791 | Kev-4B | BCTS (flagged) | 0.400 ± 0.058 | 0.547 ± 0.010 | +0.091 (0/3) | -0.147 (2/3 below) | 0.189 / 0.186 |
| Without the overlap | 791 | CodeBERT CE | raw | 0.259 ± 0.074 | 0.382 ± 0.047 | -0.050 (1/3 below) | -0.123 (1/3 below) | 0.093 / 0.227 |
| Without the overlap | 791 | CodeBERT CE | BCTS (flagged) | 0.260 ± 0.053 | 0.349 ± 0.012 | -0.049 (1/3 below) | -0.089 (2/3 below) | 0.028 / 0.059 |
| Without the overlap | 791 | CE-only Laya-512 | raw | 0.185 ± 0.031 | 0.430 ± 0.041 | -0.124 (3/3 below) | -0.245 (3/3 below) | 0.063 / 0.045 |
| Without the overlap | 791 | CE-only Laya-512 | BCTS (flagged) | 0.329 ± 0.091 | 0.428 ± 0.075 | +0.020 (1/3 below) | -0.099 (1/3 below) | 0.338 / 0.039 |
| Without the overlap | 791 | RLCD Laya-512 | raw | 0.265 ± 0.108 | 0.367 ± 0.041 | -0.044 (1/3 below) | -0.102 (2/3 below) | 0.224 / 0.000 |
| Without the overlap | 791 | RLCD Laya-512 | BCTS (flagged) | 0.274 ± 0.125 | 0.408 ± 0.022 | -0.035 (1/3 below) | -0.134 (2/3 below) | 0.150 / 0.045 |
| Without the shared repositories | 563 | Kev-4B | raw | 0.408 ± 0.013 | 0.429 ± 0.064 | +0.080 (0/3) | -0.021 (0/3) | 0.039 / 0.105 |
| Without the shared repositories | 563 | Kev-4B | BCTS (flagged) | 0.308 ± 0.006 | 0.512 ± 0.012 | -0.020 (0/3) | -0.204 (3/3 below) | 0.007 / 0.268 |
| Without the shared repositories | 563 | CodeBERT CE | raw | 0.260 ± 0.054 | 0.326 ± 0.002 | -0.067 (1/3 below) | -0.065 (1/3 below) | 0.032 / 0.000 |
| Without the shared repositories | 563 | CodeBERT CE | BCTS (flagged) | 0.243 ± 0.050 | 0.468 ± 0.048 | -0.085 (2/3 below) | -0.226 (3/3 below) | 0.000 / 0.163 |
| Without the shared repositories | 563 | CE-only Laya-512 | raw | 0.144 ± 0.015 | 0.478 ± 0.121 | -0.184 (3/3 below) | -0.334 (3/3 below) | 0.016 / 0.205 |
| Without the shared repositories | 563 | CE-only Laya-512 | BCTS (flagged) | 0.218 ± 0.028 | 0.438 ± 0.117 | -0.110 (2/3 below) | -0.220 (3/3 below) | 0.043 / 0.137 |
| Without the shared repositories | 563 | RLCD Laya-512 | raw | 0.151 ± 0.107 | 0.405 ± 0.036 | -0.177 (3/3 below) | -0.254 (3/3 below) | 0.021 / 0.000 |
| Without the shared repositories | 563 | RLCD Laya-512 | BCTS (flagged) | 0.212 ± 0.053 | 0.470 ± 0.074 | -0.116 (2/3 below) | -0.258 (3/3 below) | 0.000 / 0.236 |

## ReproFlake → FlakeBench

| Target set | n | Model | Method | Transfer macro-F1 | In-dataset macro-F1 | Transfer − floor | Transfer − in-dataset | OD F1 transfer / in-dataset |
|---|---|---|---|---|---|---|---|---|
| All tests (T) | 243 | Kev-4B | raw | 0.482 ± 0.053 | 0.803 ± 0.009 | +0.172 (3/3 above) | -0.321 (3/3 below) | 0.222 / 0.790 |
| All tests (T) | 243 | Kev-4B | BCTS (flagged) | 0.553 ± 0.008 | 0.650 ± 0.017 | +0.243 (3/3 above) | -0.098 (3/3 below) | 0.372 / 0.378 |
| All tests (T) | 243 | CodeBERT CE | raw | 0.123 ± 0.003 | 0.406 ± 0.058 | -0.187 (3/3 below) | -0.283 (3/3 below) | 0.070 / 0.469 |
| All tests (T) | 243 | CodeBERT CE | BCTS (flagged) | 0.207 ± 0.045 | 0.394 ± 0.007 | -0.103 (2/3 below) | -0.186 (3/3 below) | 0.175 / 0.095 |
| All tests (T) | 243 | CE-only Laya-512 | raw | 0.220 ± 0.046 | 0.431 ± 0.210 | -0.090 (2/3 below) | -0.211 (2/3 below) | 0.054 / 0.307 |
| All tests (T) | 243 | CE-only Laya-512 | BCTS (flagged) | 0.290 ± 0.048 | 0.465 ± 0.050 | -0.020 (0/3) | -0.175 (2/3 below) | 0.143 / 0.273 |
| All tests (T) | 243 | RLCD Laya-512 | raw | 0.168 ± 0.048 | 0.442 ± 0.107 | -0.143 (2/3 below) | -0.275 (3/3 below) | 0.071 / 0.259 |
| All tests (T) | 243 | RLCD Laya-512 | BCTS (flagged) | 0.215 ± 0.061 | 0.406 ± 0.028 | -0.095 (1/3 below) | -0.191 (2/3 below) | 0.127 / 0.033 |
| All tests (T) | 243 | FlakyLens focal | raw | 0.507 ± 0.013 | 0.707 ± 0.035 | +0.197 (2/3 above) | -0.199 (3/3 below) | 0.533 / 0.642 |
| All tests (T) | 243 | FlakyLens focal | BCTS (flagged) | 0.306 ± 0.018 | 0.643 ± 0.092 | -0.004 (0/3) | -0.337 (3/3 below) | 0.173 / 0.463 |
| Without the overlap | 211 | Kev-4B | raw | 0.487 ± 0.068 | 0.793 ± 0.015 | +0.182 (3/3 above) | -0.306 (2/3 below) | 0.192 / 0.752 |
| Without the overlap | 211 | Kev-4B | BCTS (flagged) | 0.525 ± 0.005 | 0.647 ± 0.031 | +0.220 (3/3 above) | -0.122 (3/3 below) | 0.259 / 0.328 |
| Without the overlap | 211 | CodeBERT CE | raw | 0.121 ± 0.001 | 0.376 ± 0.064 | -0.185 (3/3 below) | -0.256 (3/3 below) | 0.053 / 0.382 |
| Without the overlap | 211 | CodeBERT CE | BCTS (flagged) | 0.196 ± 0.041 | 0.392 ± 0.005 | -0.109 (2/3 below) | -0.196 (3/3 below) | 0.130 / 0.059 |
| Without the overlap | 211 | CE-only Laya-512 | raw | 0.226 ± 0.054 | 0.445 ± 0.199 | -0.079 (2/3 below) | -0.219 (2/3 below) | 0.056 / 0.304 |
| Without the overlap | 211 | CE-only Laya-512 | BCTS (flagged) | 0.285 ± 0.063 | 0.487 ± 0.043 | -0.020 (0/3) | -0.203 (2/3 below) | 0.109 / 0.271 |
| Without the overlap | 211 | RLCD Laya-512 | raw | 0.175 ± 0.053 | 0.437 ± 0.101 | -0.130 (2/3 below) | -0.262 (2/3 below) | 0.080 / 0.201 |
| Without the overlap | 211 | RLCD Laya-512 | BCTS (flagged) | 0.214 ± 0.054 | 0.428 ± 0.029 | -0.091 (1/3 below) | -0.213 (3/3 below) | 0.113 / 0.018 |
| Without the overlap | 211 | FlakyLens focal | raw | 0.498 ± 0.014 | 0.701 ± 0.039 | +0.192 (2/3 above) | -0.204 (3/3 below) | 0.488 / 0.587 |
| Without the overlap | 211 | FlakyLens focal | BCTS (flagged) | 0.292 ± 0.018 | 0.659 ± 0.106 | -0.013 (0/3) | -0.366 (3/3 below) | 0.116 / 0.429 |
| Without the shared repositories | 102 | Kev-4B | raw | 0.496 ± 0.069 | 0.743 ± 0.010 | +0.228 (3/3 above) | -0.247 (3/3 below) | 0.179 / 0.446 |
| Without the shared repositories | 102 | Kev-4B | BCTS (flagged) | 0.531 ± 0.000 | 0.725 ± 0.050 | +0.264 (3/3 above) | -0.194 (3/3 below) | 0.205 / 0.311 |
| Without the shared repositories | 102 | CodeBERT CE | raw | 0.108 ± 0.041 | 0.358 ± 0.055 | -0.159 (3/3 below) | -0.250 (3/3 below) | 0.067 / 0.184 |
| Without the shared repositories | 102 | CodeBERT CE | BCTS (flagged) | 0.132 ± 0.031 | 0.434 ± 0.051 | -0.136 (3/3 below) | -0.302 (3/3 below) | 0.033 / 0.000 |
| Without the shared repositories | 102 | CE-only Laya-512 | raw | 0.173 ± 0.030 | 0.521 ± 0.236 | -0.094 (2/3 below) | -0.348 (2/3 below) | 0.000 / 0.305 |
| Without the shared repositories | 102 | CE-only Laya-512 | BCTS (flagged) | 0.231 ± 0.044 | 0.526 ± 0.139 | -0.037 (0/3) | -0.296 (2/3 below) | 0.035 / 0.206 |
| Without the shared repositories | 102 | RLCD Laya-512 | raw | 0.161 ± 0.039 | 0.534 ± 0.178 | -0.107 (2/3 below) | -0.373 (3/3 below) | 0.058 / 0.320 |
| Without the shared repositories | 102 | RLCD Laya-512 | BCTS (flagged) | 0.208 ± 0.042 | 0.503 ± 0.045 | -0.059 (1/3 below) | -0.295 (3/3 below) | 0.164 / 0.000 |
| Without the shared repositories | 102 | FlakyLens focal | raw | 0.372 ± 0.049 | 0.579 ± 0.040 | +0.105 (1/3 above) | -0.206 (3/3 below) | 0.125 / 0.174 |
| Without the shared repositories | 102 | FlakyLens focal | BCTS (flagged) | 0.270 ± 0.035 | 0.610 ± 0.042 | +0.002 (0/3) | -0.340 (3/3 below) | 0.058 / 0.150 |
