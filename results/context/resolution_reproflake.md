# Callee resolution, ReproFlake

Calls in each test method, resolved one level deep (`src/data/callees.py`; rules in its docstring). A call matches on name and arity; up to 3 matches are kept and a call with more is a cap hit. Library calls (the JDK, test frameworks, other dependencies) are skipped. The resolved share is over the calls that are not library calls; "of them abstract" counts the unresolved calls whose receiver type declares the method without a body (an interface), so there is no code to add.

| Category | Tests | Calls | Resolved | Library | Unresolved | of them abstract | Resolved share | Multi-match (of resolved) | Cap hits | Tests with a callee | Callees per test, mean (median) | Tests with setup | Tests with field initializers |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ID | 677 | 12700 | 4103 | 7254 | 1343 | 648 | 75.3% | 455 (11.1%) | 185 | 660 | 4.3 (4) | 195 | 301 |
| OD | 123 | 1238 | 230 | 803 | 205 | 180 | 52.9% | 67 (29.1%) | 9 | 117 | 1.9 (1) | 32 | 21 |
| NIO | 105 | 749 | 78 | 664 | 7 | 0 | 91.8% | 0 (0.0%) | 0 | 68 | 0.7 (1) | 3 | 6 |
| TD | 36 | 882 | 435 | 389 | 58 | 47 | 88.2% | 20 (4.6%) | 2 | 32 | 8.7 (5) | 12 | 18 |
| all | 941 | 15569 | 4846 | 9110 | 1613 | 875 | 75.0% | 542 (11.2%) | 196 | 877 | 3.7 (3) | 242 | 346 |

Tests not resolved, or resolved with a flag: 0 (none). Tests with setup inherited from a superclass (included after the class's own; project decision, 2026-10-27): 193 (126 with no setup of their own). Initializer blocks: 15.

Calls by rule (all categories):

- library: inherited by the receiver's class from outside the repository: 49
- library: inherited or statically imported from outside the repository: 3584
- library: java.lang.Object member on an unknown receiver: 36
- library: java.lang.Object or enum member: 29
- library: on the result of a library call: 1657
- library: receiver type outside the repository: 3639
- library: string literal or class literal receiver: 116
- resolved: callee's declared return type: 275
- resolved: class and supertypes: 1116
- resolved: constructed type: 62
- resolved: enum constant's type: 33
- resolved: name and arity in referenced classes: 113
- resolved: receiver's declared type: 3118
- resolved: static field's declared type: 15
- resolved: static import: 113
- resolved: supertypes: 1
- unresolved: abstract or interface method (no body): 875
- unresolved: callee's declared return type: 18
- unresolved: name and arity in referenced classes: 679
- unresolved: receiver's declared type: 33
- unresolved: static import: 8

Files: 279 commit trees, 2652 files read, 0 blobs fetched; clones 2085 MB before, 2085 MB after. Test method found by code 934, located in file 5, tokens 2 (`pick_method`).
