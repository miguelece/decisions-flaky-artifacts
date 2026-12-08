# ADR 0001: Models see canonicalized Java code only

- Status: accepted (2026-10-03)
- Evidence: `src/data/java.py`; `tests/test_java.py`

## Context

Every input is canonicalized (tokenized and laid out deterministically, comments and test names removed) so that surface formatting and test names cannot carry the label. This ADR records how the layout part is done; test names are covered by ADR 0004.

## Decision

Every model input is produced by `src/data/java.py::canonicalize`: tokenize (comments dropped, string, char and text-block literals kept), then re-lay out deterministically (single spaces except around brackets, dots and separators; line breaks after `;` outside parentheses, `{`, `}` and statement-level annotations; 4-space indentation by brace depth). Identical token sequences give identical text.

Alternatives considered:
- Comment stripping plus `strip()`: rejected; it leaves the original line layout and indentation in place.
- Re-indentation only: rejected; spacing habits (`if(` vs `if (`) and line wrapping would remain.
- An external formatter (google-java-format): rejected for now; it needs a JVM and fails on non-compilable fragments.

## Consequences

- What remains after canonicalization is determined by the tokens (for example nesting and length), which is real signal.
- Token counts and truncation rates must be computed on canonical code.
- `tests/test_java.py` guards formatting invariance; a change to `canonicalize` must keep it passing.

## Amendment (2026-10-13)

The re-layout could glue two tokens into a different token: `"test" + ++counter` became `"test" +++ counter`, which re-tokenizes as `++ +`. `layout` now inserts a space whenever gluing would change tokenization. This changed one canonical text in either dataset (FlakeBench `fb-02702`, non-flaky) and makes `canonicalize` idempotent on all records (`tests/test_inputs.py`).
