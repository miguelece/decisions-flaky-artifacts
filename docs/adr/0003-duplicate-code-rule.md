# ADR 0003: Duplicate test code across and within classes

- Status: accepted (2026-10-13)
- Evidence: duplicate counts on canonical text (Context below)

## Context

Grouping tests by identical canonical text (`src/data/java.py::canonicalize`) finds two kinds of groups. FlakeBench (8,542 tests after the 32 empty ones) has 47 groups (94 rows) carrying both labels and 116 same-label groups (268 rows). IDoFT (3,813) has 44 mixed-label pairs (88 rows), each within one project and apparently flaky/fixed twins whose test code did not change, and 65 same-label groups (146 rows). The project design says to drop exact duplicates; the 2026-10-13 decision keeps FlakeBench's conflicting-label groups.

## Decision

- Same-label groups: keep one test per group, the one with the smallest `test_id`; drop the rest before building folds.
- Conflicting-label groups, in both datasets: keep every row, put each group in one fold (linking projects if they differ), and report a stage-1 detection / headline sensitivity without them.

Alternatives considered: keep every same-label copy in one fold (rejected; it contradicts the design's rule to drop exact duplicates and weights some tests twice); drop conflicting-label groups (rejected; they are real label conflicts the benchmark carries, so they are reported through a sensitivity instead).

## Consequences

- Expected counts: FlakeBench 8,542 → 8,390, IDoFT 3,813 → 3,732, to be confirmed when the folds are built.
- Conflicting-label rows set a floor on achievable error that no code-only model can pass; the sensitivity shows how much they move each result.

## Amendment (2026-10-13): duplicates are judged on model input

Duplicate groups and identical-code project links use `src/data/inputs.py::model_input` text, what models see, instead of `canonicalize` text. Name stripping (ADR 0004) makes tests that differ only in their names identical: 54 more same-label groups in FlakeBench and 15 in IDoFT, none mixed-label. Counts on model input: FlakeBench 8,542 → 8,210 (156 same-label groups, 332 rows removed), IDoFT 3,813 → 3,693 (80 groups, 120 removed); conflicting-label groups unchanged (47 and 44 pairs). The expected counts above are superseded.
