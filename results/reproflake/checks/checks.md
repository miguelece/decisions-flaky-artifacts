# ReproFlake validity checks

Tests: 1082 extracted; 141 canonical duplicates dropped; 941 kept (0 conflicting groups).

## Source by category

| Category | iDoFT | Jira | Repositories |
|---|---|---|---|
| ID | 786 | 14 | 123 |
| OD | 121 | 4 | 8 |
| NIO | 121 | 0 | 3 |
| TD | 0 | 36 | 10 |

## Duplicates

| Category | Dropped | Kept |
|---|---|---|
| ID | 123 | 677 |
| OD | 2 | 123 |
| NIO | 16 | 105 |
| TD | 0 | 36 |

## Overlap

| Other dataset | Same model input | Same repository + class + method | Either | Shared repositories | ReproFlake tests in shared repositories |
|---|---|---|---|---|---|
| idoft | 502 {'ID': 356, 'OD': 60, 'NIO': 86} | 649 {'ID': 411, 'OD': 119, 'NIO': 119} | 651 | 83 | 726 |
| flakebench | 47 {'ID': 9, 'OD': 38} | 56 {'ID': 22, 'OD': 30, 'NIO': 3, 'TD': 1} | 66 | 30 | 413 |

## Surface-feature probes (per category vs rest, leave-one-project-out)

| Probe | ID AUPRC (null p95) | OD AUPRC (null p95) | NIO AUPRC (null p95) | TD AUPRC (null p95) |
|---|---|---|---|---|
| whitespace-only | 0.604 (0.747) | 0.154 (0.157) | 0.145 (0.138) **>** | 0.039 (0.065) |
| length-only | 0.730 (0.739) | 0.110 (0.153) | 0.091 (0.135) | 0.087 (0.056) **>** |
| length+boundary | 0.771 (0.740) **>** | 0.121 (0.160) | 0.104 (0.138) | 0.075 (0.060) **>** |
| base rate | 0.719 | 0.131 | 0.112 | 0.038 |

## Tokens and truncation at 512

| Model | ID median / truncated | OD median / truncated | NIO median / truncated | TD median / truncated |
|---|---|---|---|---|
| codebert | 230 / 106 of 677 | 180 / 4 of 123 | 82 / 1 of 105 | 418 / 13 of 36 |
| laya-512 | 201 / 83 of 677 | 150 / 3 of 123 | 72 / 0 of 105 | 328 / 8 of 36 |
