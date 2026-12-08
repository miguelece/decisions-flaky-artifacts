# Tests whose own method name reached the model

`python scripts/names_in_input.py`. Scored tests are the frozen folds' tests. Kinds:

- **declaration kept**: `model_input` found no top-level method declaration, so the test reached the model under its real name.
- **name still mentioned**: the declaration was renamed to `testMethod`, but the same name is still in the input as a call into other code (`super.test(...)`), or as an inner method that FlakeBench's metadata names (`run`). Both are kept by the 2026-10-13 naming rule.

## Cases by dataset and label

| Dataset | Label | declaration kept |
| --- | --- | ---: |
| flakebench | flaky (async wait) | 1 |
| flakebench | flaky (concurrency) | 1 |
| flakebench | non-flaky | 1 |
| reproflake | ID | 1 |

name still mentioned, per dataset (kept by the naming rule): flakebench 693, idoft 62, reproflake 21.

Scored tests: 12844. Every record without `testMethod` (the worked examples' count, scored or not):

- flakebench, not scored: 32 (empty)
- flakebench, scored: 3 (declaration kept)
- flakebench, scored: 1 (no top-level declaration, name absent)
- reproflake, scored: 1 (declaration kept)

### The declaration kept cases

| Dataset | Test | Label | Project | Fold | Class wrapper | Detail |
| --- | --- | --- | --- | ---: | --- | --- |
| flakebench | fb-00106 | flaky (concurrency) | apache_hadoop | 2 | yes | no top-level declaration; `testPendingAndInvalidate` kept |
| flakebench | fb-00238 | flaky (async wait) | androidx_androidx | 4 | yes | no top-level declaration; `onReceive` kept |
| flakebench | fb-03474 | non-flaky | strapdata_elassandra | 3 | no | no top-level declaration; `logTestNameBefore` kept |
| reproflake | reproflake-1080 | ID | apache/servicecomb-java-chassis | 4 | yes | no top-level declaration; `apiOperationThenResponse` kept |

## Detection, fold-averaged AUPRC (raw), with and without

### flakebench

| Model | all scored tests (n = 8210, flaky 276) | without "declaration kept" (n = 8207, flaky 274) |
| --- | --- | --- |
| Kev-4B (binary head) | 0.144 [0.106, 0.209]<br>− Length-only: +0.059 [+0.022, +0.124], 3/3<br>− Length + surface features: -0.003 [-0.072, +0.070], 0/3 | 0.141 [0.105, 0.205]<br>− Length-only: +0.057 [+0.020, +0.122], 3/3<br>− Length + surface features: -0.002 [-0.071, +0.072], 0/3 |
| Kev-4B (six-way head) | 0.161 [0.127, 0.231]<br>− Length-only: +0.076 [+0.041, +0.146], 3/3<br>− Length + surface features: +0.015 [-0.047, +0.083], 0/3 | 0.158 [0.126, 0.225]<br>− Length-only: +0.074 [+0.040, +0.141], 3/3<br>− Length + surface features: +0.015 [-0.048, +0.083], 0/3 |
| Clef (binary) | 0.126 [0.093, 0.186]<br>− Length-only: +0.041 [+0.008, +0.095]<br>− Length + surface features: -0.020 [-0.086, +0.039] | 0.124 [0.093, 0.184]<br>− Length-only: +0.040 [+0.008, +0.094]<br>− Length + surface features: -0.019 [-0.083, +0.041] |
| Clef (six-way P(flaky)) | 0.152 [0.110, 0.218]<br>− Length-only: +0.067 [+0.028, +0.127]<br>− Length + surface features: +0.006 [-0.065, +0.067] | 0.149 [0.108, 0.215]<br>− Length-only: +0.065 [+0.027, +0.125]<br>− Length + surface features: +0.006 [-0.065, +0.068] |
| Clef-flash (six-way P(flaky)) | 0.119 [0.092, 0.183]<br>− Length-only: +0.034 [+0.003, +0.102]<br>− Length + surface features: -0.028 [-0.084, +0.040] | 0.117 [0.091, 0.181]<br>− Length-only: +0.033 [+0.002, +0.101]<br>− Length + surface features: -0.026 [-0.083, +0.041] |
| Jev (six-way P(flaky)) | 0.137 [0.099, 0.212]<br>− Length-only: +0.053 [+0.018, +0.118]<br>− Length + surface features: -0.009 [-0.080, +0.058] | 0.135 [0.097, 0.208]<br>− Length-only: +0.051 [+0.017, +0.116]<br>− Length + surface features: -0.008 [-0.077, +0.061] |
| Length-only | 0.085 [0.059, 0.126]<br>− Length + surface features: -0.061 [-0.119, -0.028] | 0.084 [0.059, 0.124]<br>− Length + surface features: -0.059 [-0.120, -0.028] |
| Length + surface features | 0.146 [0.113, 0.207]<br>− Length-only: +0.061 [+0.028, +0.119] | 0.143 [0.110, 0.204]<br>− Length-only: +0.059 [+0.028, +0.120] |

### idoft

| Model | all scored tests (n = 3693, flaky 3128) | without "declaration kept" (n = 3693, flaky 3128) |
| --- | --- | --- |
| Kev-4B | 0.957 [0.934, 0.978]<br>− Length-only: +0.069 [+0.049, +0.094], 3/3<br>− Length + surface features: +0.078 [+0.051, +0.106], 3/3 | 0.957 [0.934, 0.978]<br>− Length-only: +0.069 [+0.049, +0.094], 3/3<br>− Length + surface features: +0.078 [+0.051, +0.106], 3/3 |
| Clef | 0.855 [0.813, 0.911]<br>− Length-only: -0.033 [-0.059, +0.010]<br>− Length + surface features: -0.024 [-0.059, +0.019] | 0.855 [0.813, 0.911]<br>− Length-only: -0.033 [-0.059, +0.010]<br>− Length + surface features: -0.024 [-0.059, +0.019] |
| Clef-flash | 0.891 [0.851, 0.930]<br>− Length-only: +0.004 [-0.021, +0.026]<br>− Length + surface features: +0.012 [-0.020, +0.040] | 0.891 [0.851, 0.930]<br>− Length-only: +0.004 [-0.021, +0.026]<br>− Length + surface features: +0.012 [-0.020, +0.040] |
| Jev | 0.889 [0.841, 0.932]<br>− Length-only: +0.001 [-0.031, +0.031]<br>− Length + surface features: +0.010 [-0.026, +0.042] | 0.889 [0.841, 0.932]<br>− Length-only: +0.001 [-0.031, +0.031]<br>− Length + surface features: +0.010 [-0.026, +0.042] |
| Length-only | 0.888 [0.846, 0.923]<br>− Length + surface features: +0.009 [-0.005, +0.018] | 0.888 [0.846, 0.923]<br>− Length + surface features: +0.009 [-0.005, +0.018] |
| Length + surface features | 0.879 [0.834, 0.922]<br>− Length-only: -0.009 [-0.018, +0.005] | 0.879 [0.834, 0.922]<br>− Length-only: -0.009 [-0.018, +0.005] |

## Categorization macro-F1, margins with and without

| Dataset | Metric | Model | Calibration | Minus | all scored tests | without "declaration kept" |
| --- | --- | --- | --- | --- | --- | --- |
| FlakeBench | flaky-only macro-F1 | CodeBERT CE | raw | floor | 0.221 [0.153, 0.284]; +0.040 [-0.022, +0.111], 0/3 | 0.223 [0.154, 0.286]; +0.042 [-0.021, +0.113], 0/3 |
| FlakeBench | flaky-only macro-F1 | CodeBERT CE | bcts | floor | 0.155 [0.105, 0.207]; -0.026 [-0.068, +0.034], 0/3 | 0.155 [0.105, 0.207]; -0.027 [-0.068, +0.034], 0/3 |
| FlakeBench | flaky-only macro-F1 | FlakyLens focal | raw | floor | 0.509 [0.419, 0.580]; +0.328 [+0.244, +0.404], 3/3 | 0.511 [0.421, 0.581]; +0.330 [+0.245, +0.405], 3/3 |
| FlakeBench | flaky-only macro-F1 | FlakyLens focal | bcts | floor | 0.449 [0.358, 0.553]; +0.267 [+0.189, +0.370], 3/3 | 0.449 [0.359, 0.554]; +0.268 [+0.188, +0.370], 3/3 |
| FlakeBench | flaky-only macro-F1 | RLCD Laya-512 | raw | floor | 0.411 [0.337, 0.483]; +0.230 [+0.152, +0.307], 3/3 | 0.412 [0.339, 0.483]; +0.231 [+0.153, +0.307], 3/3 |
| FlakeBench | flaky-only macro-F1 | RLCD Laya-512 | bcts | floor | 0.327 [0.245, 0.438]; +0.146 [+0.071, +0.264], 3/3 | 0.329 [0.247, 0.439]; +0.147 [+0.074, +0.264], 3/3 |
| FlakeBench | flaky-only macro-F1 | CE-only Laya-512 | raw | floor | 0.398 [0.341, 0.450]; +0.217 [+0.168, +0.271], 2/3 | 0.399 [0.341, 0.449]; +0.218 [+0.168, +0.271], 2/3 |
| FlakeBench | flaky-only macro-F1 | CE-only Laya-512 | bcts | floor | 0.277 [0.211, 0.358]; +0.096 [+0.036, +0.189], 2/3 | 0.277 [0.211, 0.357]; +0.096 [+0.036, +0.188], 2/3 |
| FlakeBench | flaky-only macro-F1 | Kev-4B | raw | floor | 0.640 [0.550, 0.716]; +0.459 [+0.369, +0.544], 3/3 | 0.641 [0.552, 0.717]; +0.460 [+0.373, +0.545], 3/3 |
| FlakeBench | flaky-only macro-F1 | Kev-4B | bcts | floor | 0.577 [0.485, 0.698]; +0.396 [+0.310, +0.521], 3/3 | 0.577 [0.485, 0.699]; +0.396 [+0.312, +0.521], 3/3 |
| FlakeBench | flaky-only macro-F1 | Clef | raw | floor | 0.688 [0.597, 0.759]; +0.507 [+0.416, +0.584] | 0.690 [0.600, 0.759]; +0.509 [+0.417, +0.583] |
| FlakeBench | flaky-only macro-F1 | Clef | bcts | floor | 0.553 [0.434, 0.666]; +0.371 [+0.263, +0.486] | 0.554 [0.434, 0.670]; +0.372 [+0.263, +0.489] |
| FlakeBench | flaky-only macro-F1 | Clef-flash | raw | floor | 0.589 [0.509, 0.666]; +0.408 [+0.331, +0.491] | 0.590 [0.512, 0.666]; +0.409 [+0.334, +0.491] |
| FlakeBench | flaky-only macro-F1 | Clef-flash | bcts | floor | 0.413 [0.308, 0.530]; +0.232 [+0.139, +0.340] | 0.413 [0.308, 0.533]; +0.232 [+0.139, +0.343] |
| FlakeBench | flaky-only macro-F1 | Jev | raw | floor | 0.659 [0.570, 0.727]; +0.478 [+0.388, +0.553] | 0.660 [0.573, 0.727]; +0.479 [+0.392, +0.553] |
| FlakeBench | flaky-only macro-F1 | Jev | bcts | floor | 0.576 [0.497, 0.661]; +0.395 [+0.323, +0.481] | 0.577 [0.498, 0.664]; +0.396 [+0.324, +0.482] |
| ReproFlake | four-way macro-F1 | CodeBERT CE | raw | floor | 0.251 [0.205, 0.274]; +0.041 [-0.003, +0.061], 0/3 | 0.251 [0.205, 0.274]; +0.041 [-0.003, +0.061], 0/3 |
| ReproFlake | four-way macro-F1 | CodeBERT CE | raw | length | 0.251 [0.205, 0.274]; +0.003 [-0.066, +0.042], 0/3 | 0.251 [0.205, 0.274]; +0.003 [-0.066, +0.042], 0/3 |
| ReproFlake | four-way macro-F1 | CodeBERT CE | bcts | floor | 0.246 [0.196, 0.360]; +0.037 [+0.003, +0.130], 1/3 | 0.246 [0.196, 0.360]; +0.037 [+0.003, +0.130], 1/3 |
| ReproFlake | four-way macro-F1 | CodeBERT CE | bcts | length | 0.246 [0.196, 0.360]; -0.001 [-0.048, +0.089], 0/3 | 0.246 [0.196, 0.360]; -0.001 [-0.048, +0.089], 0/3 |
| ReproFlake | four-way macro-F1 | FlakyLens focal | raw | floor | 0.323 [0.235, 0.398]; +0.114 [+0.027, +0.186], 2/3 | 0.323 [0.235, 0.398]; +0.114 [+0.027, +0.186], 2/3 |
| ReproFlake | four-way macro-F1 | FlakyLens focal | raw | length | 0.323 [0.235, 0.398]; +0.076 [-0.034, +0.157], 0/3 | 0.323 [0.235, 0.398]; +0.076 [-0.034, +0.157], 0/3 |
| ReproFlake | four-way macro-F1 | FlakyLens focal | bcts | floor | 0.300 [0.209, 0.387]; +0.091 [+0.008, +0.171], 0/3 | 0.300 [0.209, 0.387]; +0.091 [+0.008, +0.171], 0/3 |
| ReproFlake | four-way macro-F1 | FlakyLens focal | bcts | length | 0.300 [0.209, 0.387]; +0.053 [-0.046, +0.129], 0/3 | 0.300 [0.209, 0.387]; +0.053 [-0.046, +0.129], 0/3 |
| ReproFlake | four-way macro-F1 | RLCD Laya-512 | raw | floor | 0.266 [0.210, 0.331]; +0.057 [+0.014, +0.108], 2/3 | 0.266 [0.210, 0.331]; +0.057 [+0.014, +0.108], 2/3 |
| ReproFlake | four-way macro-F1 | RLCD Laya-512 | raw | length | 0.266 [0.210, 0.331]; +0.019 [-0.026, +0.061], 0/3 | 0.266 [0.210, 0.331]; +0.019 [-0.026, +0.061], 0/3 |
| ReproFlake | four-way macro-F1 | RLCD Laya-512 | bcts | floor | 0.292 [0.222, 0.386]; +0.083 [+0.026, +0.154], 3/3 | 0.292 [0.222, 0.386]; +0.083 [+0.026, +0.154], 3/3 |
| ReproFlake | four-way macro-F1 | RLCD Laya-512 | bcts | length | 0.292 [0.222, 0.386]; +0.045 [+0.005, +0.108], 1/3 | 0.292 [0.222, 0.386]; +0.045 [+0.005, +0.108], 1/3 |
| ReproFlake | four-way macro-F1 | CE-only Laya-512 | raw | floor | 0.302 [0.226, 0.380]; +0.093 [+0.028, +0.155], 2/3 | 0.302 [0.226, 0.380]; +0.093 [+0.028, +0.155], 2/3 |
| ReproFlake | four-way macro-F1 | CE-only Laya-512 | raw | length | 0.302 [0.226, 0.380]; +0.055 [-0.011, +0.114], 0/3 | 0.302 [0.226, 0.380]; +0.055 [-0.011, +0.114], 0/3 |
| ReproFlake | four-way macro-F1 | CE-only Laya-512 | bcts | floor | 0.320 [0.239, 0.405]; +0.111 [+0.046, +0.179], 3/3 | 0.320 [0.239, 0.405]; +0.111 [+0.046, +0.179], 3/3 |
| ReproFlake | four-way macro-F1 | CE-only Laya-512 | bcts | length | 0.320 [0.239, 0.405]; +0.073 [+0.017, +0.139], 2/3 | 0.320 [0.239, 0.405]; +0.073 [+0.017, +0.139], 2/3 |
| ReproFlake | four-way macro-F1 | Kev-4B | raw | floor | 0.394 [0.293, 0.512]; +0.185 [+0.087, +0.293], 3/3 | 0.394 [0.293, 0.512]; +0.185 [+0.087, +0.293], 3/3 |
| ReproFlake | four-way macro-F1 | Kev-4B | raw | length | 0.394 [0.293, 0.512]; +0.147 [+0.041, +0.262], 3/3 | 0.394 [0.293, 0.512]; +0.147 [+0.041, +0.262], 3/3 |
| ReproFlake | four-way macro-F1 | Kev-4B | bcts | floor | 0.418 [0.309, 0.540]; +0.208 [+0.105, +0.316], 3/3 | 0.417 [0.309, 0.540]; +0.208 [+0.105, +0.316], 3/3 |
| ReproFlake | four-way macro-F1 | Kev-4B | bcts | length | 0.418 [0.309, 0.540]; +0.170 [+0.065, +0.282], 3/3 | 0.417 [0.309, 0.540]; +0.170 [+0.065, +0.282], 3/3 |
| ReproFlake | four-way macro-F1 | Clef | raw | floor | 0.394 [0.297, 0.475]; +0.185 [+0.093, +0.261] | 0.394 [0.297, 0.475]; +0.185 [+0.093, +0.261] |
| ReproFlake | four-way macro-F1 | Clef | raw | length | 0.394 [0.297, 0.475]; +0.147 [+0.043, +0.234] | 0.394 [0.297, 0.475]; +0.147 [+0.043, +0.234] |
| ReproFlake | four-way macro-F1 | Clef | bcts | floor | 0.403 [0.289, 0.507]; +0.193 [+0.088, +0.285] | 0.403 [0.289, 0.507]; +0.193 [+0.088, +0.285] |
| ReproFlake | four-way macro-F1 | Clef | bcts | length | 0.403 [0.289, 0.507]; +0.155 [+0.049, +0.250] | 0.403 [0.289, 0.507]; +0.155 [+0.049, +0.250] |
| ReproFlake | four-way macro-F1 | Clef-flash | raw | floor | 0.404 [0.300, 0.489]; +0.195 [+0.083, +0.280] | 0.404 [0.300, 0.489]; +0.195 [+0.083, +0.280] |
| ReproFlake | four-way macro-F1 | Clef-flash | raw | length | 0.404 [0.300, 0.489]; +0.157 [+0.041, +0.245] | 0.404 [0.300, 0.489]; +0.157 [+0.041, +0.245] |
| ReproFlake | four-way macro-F1 | Clef-flash | bcts | floor | 0.452 [0.302, 0.549]; +0.243 [+0.083, +0.339] | 0.452 [0.302, 0.549]; +0.243 [+0.083, +0.339] |
| ReproFlake | four-way macro-F1 | Clef-flash | bcts | length | 0.452 [0.302, 0.549]; +0.205 [+0.042, +0.304] | 0.452 [0.302, 0.549]; +0.205 [+0.042, +0.304] |
| ReproFlake | four-way macro-F1 | Jev | raw | floor | 0.374 [0.276, 0.460]; +0.165 [+0.058, +0.254] | 0.374 [0.276, 0.460]; +0.165 [+0.058, +0.254] |
| ReproFlake | four-way macro-F1 | Jev | raw | length | 0.374 [0.276, 0.460]; +0.127 [+0.009, +0.223] | 0.374 [0.276, 0.460]; +0.127 [+0.009, +0.223] |
| ReproFlake | four-way macro-F1 | Jev | bcts | floor | 0.540 [0.360, 0.603]; +0.331 [+0.134, +0.399] | 0.540 [0.360, 0.603]; +0.331 [+0.134, +0.399] |
| ReproFlake | four-way macro-F1 | Jev | bcts | length | 0.540 [0.360, 0.603]; +0.293 [+0.095, +0.369] | 0.540 [0.360, 0.603]; +0.293 [+0.095, +0.369] |
| ReproFlake | ID/OD/TD macro-F1 | CodeBERT CE | raw | floor | 0.384 [0.318, 0.399]; +0.085 [-0.002, +0.109], 0/3 | 0.384 [0.318, 0.398]; +0.085 [-0.002, +0.109], 0/3 |
| ReproFlake | ID/OD/TD macro-F1 | CodeBERT CE | raw | length | 0.384 [0.318, 0.399]; +0.032 [-0.087, +0.084], 0/3 | 0.384 [0.318, 0.398]; +0.032 [-0.087, +0.084], 0/3 |
| ReproFlake | ID/OD/TD macro-F1 | CodeBERT CE | bcts | floor | 0.349 [0.295, 0.497]; +0.051 [+0.003, +0.187], 2/3 | 0.349 [0.295, 0.497]; +0.051 [+0.003, +0.187], 2/3 |
| ReproFlake | ID/OD/TD macro-F1 | CodeBERT CE | bcts | length | 0.349 [0.295, 0.497]; -0.003 [-0.064, +0.121], 0/3 | 0.349 [0.295, 0.497]; -0.003 [-0.064, +0.121], 0/3 |
| ReproFlake | ID/OD/TD macro-F1 | FlakyLens focal | raw | floor | 0.454 [0.331, 0.557]; +0.155 [+0.027, +0.261], 2/3 | 0.454 [0.331, 0.557]; +0.155 [+0.027, +0.261], 2/3 |
| ReproFlake | ID/OD/TD macro-F1 | FlakyLens focal | raw | length | 0.454 [0.331, 0.557]; +0.102 [-0.050, +0.216], 0/3 | 0.454 [0.331, 0.557]; +0.102 [-0.050, +0.216], 0/3 |
| ReproFlake | ID/OD/TD macro-F1 | FlakyLens focal | bcts | floor | 0.419 [0.302, 0.541]; +0.121 [+0.008, +0.233], 0/3 | 0.419 [0.302, 0.541]; +0.121 [+0.008, +0.233], 0/3 |
| ReproFlake | ID/OD/TD macro-F1 | FlakyLens focal | bcts | length | 0.419 [0.302, 0.541]; +0.067 [-0.063, +0.176], 0/3 | 0.419 [0.302, 0.541]; +0.067 [-0.063, +0.176], 0/3 |
| ReproFlake | ID/OD/TD macro-F1 | RLCD Laya-512 | raw | floor | 0.370 [0.300, 0.465]; +0.072 [+0.019, +0.152], 3/3 | 0.370 [0.300, 0.465]; +0.072 [+0.019, +0.152], 3/3 |
| ReproFlake | ID/OD/TD macro-F1 | RLCD Laya-512 | raw | length | 0.370 [0.300, 0.465]; +0.018 [-0.041, +0.085], 0/3 | 0.370 [0.300, 0.465]; +0.018 [-0.041, +0.085], 0/3 |
| ReproFlake | ID/OD/TD macro-F1 | RLCD Laya-512 | bcts | floor | 0.412 [0.322, 0.533]; +0.113 [+0.037, +0.216], 3/3 | 0.412 [0.322, 0.533]; +0.113 [+0.037, +0.216], 3/3 |
| ReproFlake | ID/OD/TD macro-F1 | RLCD Laya-512 | bcts | length | 0.412 [0.322, 0.533]; +0.060 [+0.006, +0.155], 2/3 | 0.412 [0.322, 0.533]; +0.060 [+0.006, +0.155], 2/3 |
| ReproFlake | ID/OD/TD macro-F1 | CE-only Laya-512 | raw | floor | 0.426 [0.328, 0.541]; +0.128 [+0.041, +0.223], 2/3 | 0.426 [0.328, 0.541]; +0.128 [+0.041, +0.223], 2/3 |
| ReproFlake | ID/OD/TD macro-F1 | CE-only Laya-512 | raw | length | 0.426 [0.328, 0.541]; +0.074 [-0.014, +0.170], 0/3 | 0.426 [0.328, 0.541]; +0.074 [-0.014, +0.170], 0/3 |
| ReproFlake | ID/OD/TD macro-F1 | CE-only Laya-512 | bcts | floor | 0.454 [0.348, 0.570]; +0.155 [+0.067, +0.257], 3/3 | 0.454 [0.348, 0.570]; +0.155 [+0.067, +0.257], 3/3 |
| ReproFlake | ID/OD/TD macro-F1 | CE-only Laya-512 | bcts | length | 0.454 [0.348, 0.570]; +0.102 [+0.026, +0.203], 2/3 | 0.454 [0.348, 0.570]; +0.102 [+0.026, +0.203], 2/3 |
| ReproFlake | ID/OD/TD macro-F1 | Kev-4B | raw | floor | 0.547 [0.414, 0.656]; +0.249 [+0.118, +0.360], 3/3 | 0.547 [0.414, 0.656]; +0.249 [+0.118, +0.360], 3/3 |
| ReproFlake | ID/OD/TD macro-F1 | Kev-4B | raw | length | 0.547 [0.414, 0.656]; +0.196 [+0.051, +0.315], 3/3 | 0.547 [0.414, 0.656]; +0.196 [+0.051, +0.315], 3/3 |
| ReproFlake | ID/OD/TD macro-F1 | Kev-4B | bcts | floor | 0.579 [0.442, 0.716]; +0.280 [+0.143, +0.404], 3/3 | 0.579 [0.442, 0.716]; +0.280 [+0.143, +0.404], 3/3 |
| ReproFlake | ID/OD/TD macro-F1 | Kev-4B | bcts | length | 0.579 [0.442, 0.716]; +0.227 [+0.088, +0.357], 3/3 | 0.579 [0.442, 0.716]; +0.227 [+0.088, +0.357], 3/3 |
| ReproFlake | ID/OD/TD macro-F1 | Clef | raw | floor | 0.576 [0.440, 0.676]; +0.277 [+0.126, +0.381] | 0.575 [0.440, 0.676]; +0.277 [+0.126, +0.381] |
| ReproFlake | ID/OD/TD macro-F1 | Clef | raw | length | 0.576 [0.440, 0.676]; +0.224 [+0.059, +0.338] | 0.575 [0.440, 0.676]; +0.224 [+0.059, +0.338] |
| ReproFlake | ID/OD/TD macro-F1 | Clef | bcts | floor | 0.549 [0.401, 0.683]; +0.251 [+0.110, +0.374] | 0.549 [0.401, 0.683]; +0.251 [+0.110, +0.374] |
| ReproFlake | ID/OD/TD macro-F1 | Clef | bcts | length | 0.549 [0.401, 0.683]; +0.197 [+0.056, +0.329] | 0.549 [0.401, 0.683]; +0.197 [+0.056, +0.329] |
| ReproFlake | ID/OD/TD macro-F1 | Clef-flash | raw | floor | 0.537 [0.400, 0.646]; +0.238 [+0.089, +0.363] | 0.537 [0.400, 0.646]; +0.238 [+0.089, +0.363] |
| ReproFlake | ID/OD/TD macro-F1 | Clef-flash | raw | length | 0.537 [0.400, 0.646]; +0.185 [+0.024, +0.314] | 0.537 [0.400, 0.646]; +0.185 [+0.023, +0.314] |
| ReproFlake | ID/OD/TD macro-F1 | Clef-flash | bcts | floor | 0.531 [0.385, 0.681]; +0.232 [+0.086, +0.372] | 0.530 [0.385, 0.681]; +0.232 [+0.086, +0.372] |
| ReproFlake | ID/OD/TD macro-F1 | Clef-flash | bcts | length | 0.531 [0.385, 0.681]; +0.179 [+0.031, +0.321] | 0.530 [0.385, 0.681]; +0.179 [+0.031, +0.321] |
| ReproFlake | ID/OD/TD macro-F1 | Jev | raw | floor | 0.526 [0.392, 0.642]; +0.228 [+0.077, +0.353] | 0.526 [0.392, 0.642]; +0.228 [+0.077, +0.352] |
| ReproFlake | ID/OD/TD macro-F1 | Jev | raw | length | 0.526 [0.392, 0.642]; +0.175 [+0.011, +0.309] | 0.526 [0.392, 0.642]; +0.174 [+0.011, +0.309] |
| ReproFlake | ID/OD/TD macro-F1 | Jev | bcts | floor | 0.578 [0.444, 0.681]; +0.280 [+0.139, +0.386] | 0.578 [0.444, 0.681]; +0.280 [+0.139, +0.386] |
| ReproFlake | ID/OD/TD macro-F1 | Jev | bcts | length | 0.578 [0.444, 0.681]; +0.227 [+0.080, +0.341] | 0.578 [0.444, 0.681]; +0.227 [+0.080, +0.341] |

Cells: value; minus the reference [95% interval], k/3. The FlakeBench floor is drawn at each test fold's training shares (as for the margins over the floor); the ReproFlake floor is always ID.

## Verdict changes

None: every comparison has the same verdict (seed-mean interval above zero, and k/3) in all 2 arms.
