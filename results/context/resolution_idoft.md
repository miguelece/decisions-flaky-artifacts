# Callee resolution, IDoFT

Calls in each test method, resolved one level deep (`src/data/callees.py`; rules in its docstring). A call matches on name and arity; up to 3 matches are kept and a call with more is a cap hit. Library calls (the JDK, test frameworks, other dependencies) are skipped. The resolved share is over the calls that are not library calls; "of them abstract" counts the unresolved calls whose receiver type declares the method without a body (an interface), so there is no code to add.

| Category | Tests | Calls | Resolved | Library | Unresolved | of them abstract | Resolved share | Multi-match (of resolved) | Cap hits | Tests with a callee | Callees per test, mean (median) | Tests with setup | Tests with field initializers |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| flaky | 3128 | 57560 | 20327 | 32484 | 4749 | 2704 | 81.1% | 1960 (9.6%) | 454 | 2889 | 4.5 (3) | 1356 | 1478 |
| non-flaky | 565 | 9847 | 3296 | 6024 | 527 | 243 | 86.2% | 320 (9.7%) | 157 | 510 | 4.8 (3) | 119 | 193 |
| all | 3693 | 67407 | 23623 | 38508 | 5276 | 2947 | 81.7% | 2280 (9.7%) | 611 | 3399 | 4.6 (3) | 1475 | 1671 |

Tests not resolved, or resolved with a flag: 27 (method not found: 5, repository gone: 16, test class not parsed: 6). Tests with setup inherited from a superclass (included after the class's own; project decision, 2026-10-27): 495 (295 with no setup of their own). Initializer blocks: 100.

Calls by rule (all categories):

- library: inherited by the receiver's class from outside the repository: 294
- library: inherited or statically imported from outside the repository: 13002
- library: java.lang.Object member on an unknown receiver: 125
- library: java.lang.Object or enum member: 404
- library: on the result of a library call: 6527
- library: receiver type outside the repository: 17681
- library: string literal or class literal receiver: 474
- library: supertype outside the repository: 1
- resolved: callee's declared return type: 1906
- resolved: class and supertypes: 4538
- resolved: constructed type: 624
- resolved: enum constant's type: 186
- resolved: name and arity in referenced classes: 479
- resolved: receiver's declared type: 14897
- resolved: static field's declared type: 38
- resolved: static import: 951
- resolved: supertypes: 4
- unresolved: abstract or interface method (no body): 2947
- unresolved: callee's declared return type: 37
- unresolved: constructed type: 8
- unresolved: enum constant's type: 4
- unresolved: name and arity in referenced classes: 2103
- unresolved: receiver's declared type: 140
- unresolved: static import: 36
- unresolved: supertypes: 1

Files: 591 commit trees, 8685 files read, 0 blobs fetched; clones 110 MB before, 110 MB after. Test method found by shown code placed 67, tokens 3599 (`pick_method`).

Commits (`idoft_tests`): detection 3132 (resolved: 3122, method not found: 5, test class not parsed: 5); fix 545 (resolved: 544, test class not parsed: 1); none 16 (repository gone: 16).
