# Detection confidence by FlakyFix fix category (IDoFT)

FlakyFix rows: 562 (558 distinct class/method pairs). Match: name only 1, no IDoFT flaky row 102, project 459. Matched IDoFT flaky rows in the runs' scored set: 438 (25 more matched rows are outside it). Categories with fewer than 10 tests are marked †. A test with several fix categories counts in each.

## IDoFT detection runs (seed 42)

Mean Platt P(flaky) / share with Platt P(flaky) ≥ 0.5; raw mean in the JSON.

| Category | n | codebert_ce_idoft | laya512_ce_idoft | laya512_rlcd_advnone_idoft |
|---|---|---|---|---|
| change_assertion | 132 | 0.776 / 0.98 | 0.803 / 0.98 | 0.796 / 1.00 |
| reset_variable | 82 | 0.912 / 0.98 | 0.948 / 1.00 | 0.950 / 1.00 |
| change_condition | 76 | 0.818 / 0.99 | 0.803 / 0.99 | 0.801 / 0.97 |
| change_data_structure | 65 | 0.798 / 0.92 | 0.798 / 0.97 | 0.787 / 0.94 |
| handle_exceptions | 43 | 0.861 / 0.93 | 0.899 / 1.00 | 0.896 / 1.00 |
| reorder_data | 35 | 0.767 / 0.86 | 0.700 / 0.89 | 0.770 / 1.00 |
| reorder_parameters | 28 | 0.812 / 1.00 | 0.742 / 0.96 | 0.862 / 1.00 |
| misc | 23 | 0.796 / 0.91 | 0.786 / 0.87 | 0.861 / 1.00 |
| change_data_format | 18 | 0.781 / 1.00 | 0.766 / 0.94 | 0.807 / 1.00 |
| call_static_method † | 9 | 0.839 / 1.00 | 0.854 / 1.00 | 0.813 / 1.00 |
| string_matching † | 5 | 0.809 / 1.00 | 0.863 / 1.00 | 0.754 / 0.80 |
| change_timezone † | 3 | 0.642 / 0.67 | 0.801 / 1.00 | 0.873 / 1.00 |
| sleep † | 3 | 0.908 / 1.00 | 0.916 / 1.00 | 0.831 / 1.00 |
| set_timeout † | 2 | 0.898 / 1.00 | 0.907 / 1.00 | 0.924 / 1.00 |
| (single-category) | 354 | 0.812 / 0.96 | 0.817 / 0.97 | 0.828 / 0.98 |
| (all matched) | 438 | 0.815 / 0.96 | 0.821 / 0.97 | 0.832 / 0.98 |
| (IDoFT flaky, not in FlakyFix) | 2690 | 0.899 / 0.99 | 0.876 / 0.99 | 0.894 / 0.99 |

## `_xfb` runs (mean over seeds)

Mean Platt P(flaky) / share with Platt P(flaky) ≥ 0.5; raw mean in the JSON. Seeds per model: kev4b_idoft_xfb [42, 43, 44], codebert_focal_idoft_xfb [42, 43, 44], laya512_ce_idoft_xfb [42, 43, 44], laya512_rlcd_advnone_idoft_xfb [42, 43, 44].

| Category | n | kev4b_idoft_xfb | codebert_focal_idoft_xfb | laya512_ce_idoft_xfb | laya512_rlcd_advnone_idoft_xfb |
|---|---|---|---|---|---|
| change_assertion | 132 | 0.763 / 0.88 | 0.746 / 0.96 | 0.777 / 0.99 | 0.738 / 0.90 |
| reset_variable | 82 | 0.948 / 1.00 | 0.933 / 1.00 | 0.936 / 1.00 | 0.925 / 1.00 |
| change_condition | 76 | 0.818 / 0.96 | 0.784 / 0.96 | 0.761 / 1.00 | 0.777 / 0.99 |
| change_data_structure | 65 | 0.851 / 0.95 | 0.787 / 0.96 | 0.787 / 0.97 | 0.771 / 0.96 |
| handle_exceptions | 43 | 0.928 / 0.99 | 0.886 / 0.98 | 0.895 / 1.00 | 0.887 / 1.00 |
| reorder_data | 35 | 0.828 / 0.99 | 0.785 / 0.95 | 0.745 / 0.99 | 0.779 / 0.97 |
| reorder_parameters | 28 | 0.880 / 1.00 | 0.839 / 0.95 | 0.794 / 1.00 | 0.821 / 0.99 |
| misc | 23 | 0.887 / 1.00 | 0.837 / 0.94 | 0.806 / 0.94 | 0.827 / 0.97 |
| change_data_format | 18 | 0.769 / 1.00 | 0.750 / 0.93 | 0.689 / 0.85 | 0.772 / 0.98 |
| call_static_method † | 9 | 0.843 / 1.00 | 0.739 / 0.85 | 0.699 / 0.96 | 0.780 / 1.00 |
| string_matching † | 5 | 0.701 / 0.80 | 0.765 / 0.93 | 0.691 / 1.00 | 0.719 / 0.93 |
| change_timezone † | 3 | 0.920 / 1.00 | 0.785 / 0.78 | 0.883 / 1.00 | 0.858 / 1.00 |
| sleep † | 3 | 0.950 / 1.00 | 0.932 / 1.00 | 0.893 / 1.00 | 0.896 / 1.00 |
| set_timeout † | 2 | 0.930 / 1.00 | 0.903 / 1.00 | 0.936 / 1.00 | 0.929 / 1.00 |
| (single-category) | 354 | 0.829 / 0.94 | 0.807 / 0.97 | 0.802 / 0.98 | 0.799 / 0.95 |
| (all matched) | 438 | 0.838 / 0.95 | 0.809 / 0.96 | 0.805 / 0.98 | 0.802 / 0.96 |
| (IDoFT flaky, not in FlakyFix) | 2690 | 0.910 / 0.98 | 0.899 / 0.99 | 0.892 / 0.99 | 0.889 / 0.99 |
