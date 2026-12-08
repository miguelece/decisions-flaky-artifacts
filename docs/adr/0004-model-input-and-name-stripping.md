# ADR 0004: `model_input` is the only path to model text; test names are stripped

- Status: accepted (2026-10-13)
- Evidence: measurements on both datasets (below); `tests/test_inputs.py`

## Context

Requirement: every model input must be canonical, comment-free and free of the test's name, enforced in code. IDoFT's names carry the label (`[non_flaky]` ends `test_case_name` and `method_name` on all 587 non-flaky rows and no flaky row), and the `code` field includes the method signature, so dropping the name field is not enough.

Two facts shape the stripping rule (measured on both datasets):
- FlakeBench's metadata method name disagrees with the method the code declares in 516 tests, often because the metadata names an inner method (`run`, `call`, `answer`). The disagreement is uneven by class: 511 of 8,262 non-flaky tests vs 5 of 280 flaky ones.
- A test's name also appears as a member access into other code (`x.close()` in a test named `close`) in 287 FlakeBench and 62 IDoFT tests.

## Decision

- Records keep the upstream text in `raw_code`. Models get `src/data/inputs.py::model_input(record)`, which returns a `ModelInput` string; `codebert.encode`, `laya_rlcd.build_item` and `SystemOneClient.decide` refuse anything else (`require_model_inputs`).
- The method the code declares at top level is renamed `testMethod`, and the test class `TestClass`, wherever they appear unqualified (declaration, recursion, `Foo.class`) and as whole words inside string literals. Member accesses (`obj.name`, `X::name`) and annotations (`@Test`) are kept: they name other code. The metadata method name is renamed only when it is the declared one.
- A `[non_flaky]` or `[flaky]` marker left in model input raises.
- `keep_comments=True` raises until a later decision settles how comments survive canonicalization.

Alternatives considered: replacing every token equal to the name (rewrites calls into the code under test in about 350 tests and inner `run()`/`call()` overrides in about 500), and renaming the declaration only (leaves `"testFoo"` log strings and `FooTest.class`).

## Consequences

- A name that appears only as a member access, or inside a longer identifier or string (`"testFooInput"`), stays in the input.
- Any new model or client must call `require_model_inputs` on its text.
