# FlakeBench / IDoFT overlap

Frozen fold files: 8210 FlakeBench tests, 3693 IDoFT tests.

| Check | FlakeBench tests | of which flaky | Note |
|---|---|---|---|
| In a project IDoFT also has (48 of 98 FlakeBench projects; IDoFT has 298) | 4282 | 171 | 1397 IDoFT tests in those projects |
| Same (project, class, method) as an IDoFT test | 172 | 37 | 135 also have identical model input |
| Identical model input to an IDoFT test | 192 | 66 | binary label agrees with IDoFT on 66; same repository for 190 |

Identical model input, by label (FlakeBench / IDoFT):

| Labels | Tests |
|---|---|
| non-flaky / IDoFT flaky | 126 |
| test order dependency / IDoFT flaky | 53 |
| unordered collections / IDoFT flaky | 13 |

| Shared project | FlakeBench tests | IDoFT tests |
|---|---|---|
| achilles | 97 | 29 |
| aismessages | 46 | 2 |
| alluxio | 86 | 2 |
| avro | 102 | 5 |
| botbuilder-java | 96 | 8 |
| commons-lang | 100 | 35 |
| corenlp | 100 | 17 |
| cukes | 58 | 1 |
| dropwizard | 91 | 16 |
| druid | 102 | 9 |
| dubbo | 104 | 186 |
| ecchronos | 102 | 6 |
| fastjson | 101 | 101 |
| graylog2-server | 104 | 38 |
| hadoop | 132 | 148 |
| hive | 101 | 42 |
| hutool | 101 | 9 |
| jackson-databind | 33 | 6 |
| jetty.project | 99 | 2 |
| jreddit | 37 | 6 |
| json-schema-validator | 101 | 2 |
| jsondoc | 56 | 1 |
| junit-quickcheck | 92 | 216 |
| kylin | 102 | 5 |
| liquibase | 73 | 5 |
| mapper | 91 | 76 |
| marine-api | 100 | 12 |
| netty | 101 | 2 |
| nutz | 102 | 10 |
| openapi-generator | 16 | 13 |
| ormlite-core | 102 | 112 |
| oryx | 101 | 5 |
| ozone | 101 | 27 |
| pair-distribution-app | 101 | 7 |
| pulsar | 122 | 10 |
| quarkus | 91 | 2 |
| shardingsphere-elasticjob | 101 | 27 |
| soot | 97 | 6 |
| spring-cloud-config | 97 | 2 |
| spring-data-couchbase | 93 | 9 |
| spring-data-envers | 11 | 2 |
| struts | 66 | 11 |
| timely | 101 | 11 |
| typescript-generator | 101 | 60 |
| undertow | 97 | 11 |
| unirest-java | 32 | 2 |
| wikidata-toolkit | 102 | 8 |
| wildfly | 140 | 75 |
