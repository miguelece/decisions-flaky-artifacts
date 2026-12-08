# A27: project concentration

Top 5 projects per measure, with the share of the total each holds, and the change when one of the top 3 of any list is left out (weight 0, nothing refitted). Top-5% hits: flaky tests in the top 5% of the pooled ranking of raw P(flaky), the tied group at the cut in proportion; Kev-4B is the mean over seeds 42-44. Loaded scores checked against the published values: largest difference 5.6e-17.

## FlakeBench detection

8,210 tests, 276 flaky.

| Rank | flaky tests | Kev-4B top-5% hits | Jev top-5% hits |
|---|---|---|---|
| 1 | wildfly_wildfly: 42 (15.2%) | apache_pulsar: 13.7 (17.2%) | apache_pulsar: 12.5 (16.8%) |
| 2 | apache_hadoop: 32 (11.6%) | androidx_androidx: 8.3 (10.5%) | androidx_androidx: 6.5 (8.8%) |
| 3 | apache_pulsar: 22 (8.0%) | apache_hadoop: 6.7 (8.4%) | neo4j_neo4j: 6 (8.0%) |
| 4 | androidx_androidx: 16 (5.8%) | neo4j_neo4j: 6 (7.5%) | apache_hadoop: 5 (6.7%) |
| 5 | cdapio_cdap: 11 (4.0%) | cdapio_cdap: 4.3 (5.4%) | cdapio_cdap: 4.5 (6.1%) |
| Top 5 together | 44.6% of 276 tests over 97 projects | 49.0% of 79.7 tests over 44 projects | 46.3% of 74.7 tests over 39 projects |

Drop-one change in fold-averaged AUPRC (value with every project: Kev-4B 0.144; Jev 0.137).

| Project left out | Test fold | Kev-4B | Jev |
|---|---|---|---|
| androidx_androidx | 4 | -0.009 | -0.009 |
| apache_hadoop | 2 | -0.005 | -0.006 |
| apache_pulsar | 3 | -0.013 | -0.019 |
| neo4j_neo4j | 3 | -0.006 | -0.004 |
| wildfly_wildfly | 1 | +0.003 | +0.000 |

*Sentence:* On FlakeBench, the five projects with the most flaky tests hold 44.6% of the 276 flaky tests (wildfly_wildfly alone 15.2%); each model's five leading projects supply 49.0% of Kev-4B's top-5% hits and 46.3% of Jev's (apache_pulsar leads both), and leaving out any one of the projects at the top of these lists moves fold-averaged AUPRC by at most 0.019.

## IDoFT detection

3,693 tests, 3,128 flaky.

| Rank | flaky tests | Kev-4B top-5% hits | Jev top-5% hits |
|---|---|---|---|
| 1 | dubbo: 171 (5.5%) | nifi: 24.7 (13.4%) | light-4j: 14 (7.9%) |
| 2 | hadoop: 145 (4.6%) | esper: 24.0 (13.1%) | dubbo: 9 (5.1%) |
| 3 | nifi: 137 (4.4%) | dubbo: 15.3 (8.3%) | hadoop: 8 (4.5%) |
| 4 | junit-quickcheck: 113 (3.6%) | wildfly: 14.2 (7.7%) | hbase: 7.6 (4.3%) |
| 5 | ormlite-core: 111 (3.5%) | spring-cloud-kubernetes: 8 (4.4%) | mockserver: 7.3 (4.1%) |
| Top 5 together | 21.6% of 3,128 tests over 295 projects | 46.9% of 183.7 tests over 73 projects | 25.9% of 177.3 tests over 71 projects |

Drop-one change in fold-averaged AUPRC (value with every project: Kev-4B 0.957; Jev 0.889).

| Project left out | Test fold | Kev-4B | Jev |
|---|---|---|---|
| dubbo | 1 | -0.000 | -0.001 |
| esper | 3 | -0.001 | -0.003 |
| hadoop | 2 | -0.003 | -0.003 |
| light-4j | 3 | +0.000 | +0.001 |
| nifi | 3 | -0.002 | -0.005 |

*Sentence:* On IDoFT, the five projects with the most flaky tests hold 21.6% of the 3,128 flaky tests (dubbo alone 5.5%); each model's five leading projects supply 46.9% of Kev-4B's top-5% hits and 25.9% of Jev's (led by nifi and light-4j), and leaving out any one of the projects at the top of these lists moves fold-averaged AUPRC by at most 0.005.

## FlakeBench categorization

276 flaky tests; raw predictions.

| Rank | flaky tests | Kev-4B correct top-1 | Jev correct top-1 |
|---|---|---|---|
| 1 | wildfly_wildfly: 42 (15.2%) | wildfly_wildfly: 37 (20.0%) | wildfly_wildfly: 36 (18.7%) |
| 2 | apache_hadoop: 32 (11.6%) | apache_hadoop: 17.7 (9.5%) | apache_hadoop: 18 (9.4%) |
| 3 | apache_pulsar: 22 (8.0%) | apache_pulsar: 13.3 (7.2%) | apache_pulsar: 16 (8.3%) |
| 4 | androidx_androidx: 16 (5.8%) | androidx_androidx: 13 (7.0%) | androidx_androidx: 14 (7.3%) |
| 5 | cdapio_cdap: 11 (4.0%) | alibaba_fastjson: 5.7 (3.1%) | alibaba_fastjson: 6 (3.1%) |
| Top 5 together | 44.6% of 276 tests over 97 projects | 46.8% of 185.3 tests over 84 projects | 46.8% of 192.2 tests over 78 projects |

Drop-one change in flaky-only macro-F1 and top-1 (value with every project: Kev-4B macro_f1 0.640; Kev-4B top1 0.671; Jev macro_f1 0.659; Jev top1 0.696).

| Project left out | Test fold | Kev-4B macro_f1 | Kev-4B top1 | Jev macro_f1 | Jev top1 |
|---|---|---|---|---|---|
| apache_hadoop | 2 | +0.029 | +0.016 | +0.031 | +0.018 |
| apache_pulsar | 3 | +0.004 | +0.006 | -0.007 | -0.003 |
| wildfly_wildfly | 1 | -0.024 | -0.038 | -0.022 | -0.029 |

*Sentence:* For FlakeBench categorization, the five projects with the most flaky tests hold 44.6% of the 276 flaky tests and Kev-4B's top five supply 46.8% of its correct top-1 causes; leaving out any one of the top projects moves flaky-only macro-F1 by at most 0.031.

## E9's FlakyFix tests

438 IDoFT flaky tests matched to FlakyFix. Kev-4B: E9's `kev4b_idoft_xfb` runs, Platt per fold, detection = P(flaky) ≥ 0.5. E9 has no Jev arm.

| Rank | tests | Kev-4B detections (Platt P >= 0.5) |
|---|---|---|
| 1 | junit-quickcheck: 74 (16.9%) | junit-quickcheck: 74 (17.8%) |
| 2 | adyen-java-api-library: 45 (10.3%) | adyen-java-api-library: 30.7 (7.4%) |
| 3 | nifi: 26 (5.9%) | nifi: 25 (6.0%) |
| 4 | fastjson: 22 (5.0%) | fastjson: 21.3 (5.1%) |
| 5 | commons-lang: 14 (3.2%) | commons-lang: 14 (3.4%) |
| Top 5 together | 41.3% of 438 tests over 97 projects | 39.7% of 415.3 tests over 96 projects |

Drop-one change in Kev-4B's E9 statistics (value with every project: share detected 0.948; mean Platt P(flaky) 0.838).

| Project left out | Test fold | share detected | mean Platt P(flaky) |
|---|---|---|---|
| adyen-java-api-library | 3 | +0.031 | +0.030 |
| junit-quickcheck | 4 | -0.011 | -0.024 |
| nifi | 3 | -0.001 | -0.001 |

Fix categories with at least 10 tests, and the share their largest project holds:

| Category | Tests | Projects | Largest project | Share |
|---|---|---|---|---|
| change_assertion | 132 | 41 | adyen-java-api-library | 32.6% |
| reset_variable | 82 | 5 | junit-quickcheck | 84.1% |
| change_condition | 76 | 25 | graylog2-server | 15.8% |
| change_data_structure | 65 | 33 | nifi | 24.6% |
| handle_exceptions | 43 | 8 | junit-quickcheck | 69.8% |
| reorder_data | 35 | 14 | fastjson | 25.7% |
| reorder_parameters | 28 | 8 | commons-lang | 50.0% |
| misc | 23 | 16 | tyrus | 13.0% |
| change_data_format | 18 | 4 | castle-java | 72.2% |

*Sentence:* E9's 438 FlakyFix tests come from 97 projects, the top five holding 41.3% (junit-quickcheck 16.9%); among fix categories with at least 10 tests, one project holds at least half of reset_variable 84.1% from junit-quickcheck; handle_exceptions 69.8% from junit-quickcheck; reorder_parameters 50.0% from commons-lang; change_data_format 72.2% from castle-java. Leaving out any one top project moves Kev-4B's share detected by at most 0.031.
