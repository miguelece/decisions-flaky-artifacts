# A33: FlakyFix's fix-category labels: where they come from, and the matched tests' mix

## Label origin

FlakyFix's fix categories were assigned in two ways (paper, arXiv:2307.00012v4, Sections II-A and III-D1). Two researchers labelled 100 randomly chosen tests by hand (Cohen's kappa 0.65 before resolving disagreements). Keyword and regular-expression rules over the diff between each flaky test and its fixed version labelled the other 462 (`Code/Automated_labelling_tool.py:43-116`; a test with no matching rule is `misc`, and a test can get several categories). On a separate random sample of 200 tests the rules agreed with manual labels on 98.5%; the 3 disagreements carried the right category among extra ones. The released file's labels sit in one column, `Auto_labels`, and neither the paper nor the package says which of them are the hand labels.

**14 vs 13.** The paper's Table II names 13 categories, Miscellaneous (`misc`) included. The labeller's rules can emit 15 labels: all 13, plus `no_change`, `sleep`. The released file carries 14 labels; not in the paper's table: `sleep`. Among the tests E9 scored: 14 labels.

**Proposed wording for E9 (approved):** "fix categories as labelled by FlakyFix's automatic labeller (keyword rules over the fix diff; 100 of the 562 tests were labelled by hand, and the rules agreed with manual labels on 98.5% of a separate 200-test sample)".

## Matched and not matched

FlakyFix's 562 rows (558 distinct class and method pairs), classed with E9's rule: 437 match one of the 438 tests E9 scored; 23 match only IDoFT rows outside the scored set (25 tests); 102 have no IDoFT flaky row. "Not scored" below is the last two together (125 rows). E9's 438 scored tests come from 437 rows because a row whose test appears at several versions maps to each of them. Rows with more than one category: scored 83, outside the scored set 1, no IDoFT flaky row 21.

| Category | Scored rows (n, share) | Not scored (n, share) | Difference | Fisher p | Holm p |
|---|---|---|---|---|---|
| `change_assertion` | 131 (30.0%) | 44 (35.2%) | -5.2% | 0.275 | 1.000 |
| `change_condition` | 76 (17.4%) | 33 (26.4%) | -9.0% | 0.029 | 0.321 |
| `reset_variable` | 82 (18.8%) | 16 (12.8%) | +6.0% | 0.142 | 1.000 |
| `change_data_structure` | 64 (14.6%) | 13 (10.4%) | +4.2% | 0.242 | 1.000 |
| `handle_exceptions` | 43 (9.8%) | 4 (3.2%) | +6.6% | 0.017 | 0.232 |
| `reorder_data` | 35 (8.0%) | 4 (3.2%) | +4.8% | 0.072 | 0.719 |
| `misc` | 23 (5.3%) | 14 (11.2%) | -5.9% | 0.024 | 0.300 |
| `reorder_parameters` | 28 (6.4%) | 7 (5.6%) | +0.8% | 0.837 | 1.000 |
| `change_data_format` | 18 (4.1%) | 12 (9.6%) | -5.5% | 0.023 | 0.300 |
| `call_static_method` | 9 (2.1%) | 0 (0.0%) | +2.1% | 0.218 | 1.000 |
| `string_matching` | 5 (1.1%) | 0 (0.0%) | +1.1% | 0.592 | 1.000 |
| `change_timezone` | 3 (0.7%) | 0 (0.0%) | +0.7% | 1.000 | 1.000 |
| `sleep` | 3 (0.7%) | 0 (0.0%) | +0.7% | 1.000 | 1.000 |
| `set_timeout` | 2 (0.5%) | 0 (0.0%) | +0.5% | 1.000 | 1.000 |

A row counts once per category it carries. Categories whose share differs after Holm (p < 0.05): none.
