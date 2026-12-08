# Worked examples (the second preliminary analysis)

From the rule-drawn worked examples (`results/examples/`): per task, the first example every strong model gets right (else the first where Kev-4B or a hosted model is right and CodeBERT CE wrong) and the first every model gets wrong, of at most 15 lines. Code is the model input: canonical layout, comments removed, the test's own name replaced by `testMethod`; a long line is one source line and may be wrapped for print. Scores are before calibration. Detection: P(flaky); "flagged" means inside the model's 5% review budget, which on FlakeBench takes its highest P(flaky) as flaky and on IDoFT (85% flaky) its lowest as non-flaky. Categorization: the model's top category and that category's probability out of all classes (FlakeBench's include non-flaky, so a low value means the model leans to non-flaky). "Strong" models are Kev-4B, Clef, Clef-flash and Jev. The cue is a match of the worked examples' fixed pattern list, not a diagnosis.

## Example 1. FlakeBench detection, Kev-4B or a hosted model right, CodeBERT CE wrong

**fb-00092** (camunda-cloud_zeebe), label **flaky (time)**. Kev-4B 0.63 (flagged flaky); Jev 0.99 (flagged flaky); CodeBERT CE 0.00.

Visible cue: clock or date (`Instant`).

```java
@Test
void testMethod() {
    final var offset = Duration.ofMinutes(10);
    final var response = endpoint.modify("add", null, offset.toMillis());
    final var offsetMinimum = Instant.now().plus(offset).truncatedTo(ChronoUnit.MILLIS);
    final var offsetMaximum = Instant.now().plus(offset.plus(Duration.ofMinutes(1)));
    assertThat(response.getStatus()).isEqualTo(200);
    assertThat(response.getBody()).isNotNull().asInstanceOf(instanceOfRecord).satisfies((body) -> assertThat(body.instant).isBetween(offsetMinimum, offsetMaximum));
}
```

## Example 2. FlakeBench detection, every model wrong

**fb-00006** (apache_hadoop), label **flaky (test order dependency)**. Kev-4B 0.00; Jev 0.36; CodeBERT CE 0.01.

Visible cue: nothing visible in the test.

```java
@Test
public void testMethod() throws IOException {
    String dir = buildBufferDir(ROOT, 0);
    String contextCfgItemName = "application_1340842292563_0004.app.cache.dirs";
    conf.set(contextCfgItemName, dir);
    LocalDirAllocator localDirAllocator = new LocalDirAllocator(contextCfgItemName);
    localDirAllocator.getLocalPathForWrite("p1/x", SMALL_FILE_SIZE, conf);
    assertTrue(LocalDirAllocator.isContextValid(contextCfgItemName));
    LocalDirAllocator.removeContext(contextCfgItemName);
    assertFalse(LocalDirAllocator.isContextValid(contextCfgItemName));
}
```

## Example 3. IDoFT detection, every strong model right

**idoft-03485** (graylog2-server), label **non-flaky**. Kev-4B 0.08 (flagged non-flaky); Jev 0.05 (flagged non-flaky); CodeBERT CE 0.83 (flagged non-flaky).

Visible cue: hash-based or unordered iteration (`objectMapper`).

```java
@Test
public void testMethod() throws IOException {
    assertJsonEqualsNonStrict(objectMapper.writeValueAsString(ValueReference.of(true)), "{\"@type\":\"boolean\",\"@value\":true}");
    assertJsonEqualsNonStrict(objectMapper.writeValueAsString(ValueReference.of(false)), "{\"@type\":\"boolean\",\"@value\":false}");
}
```

## Example 4. IDoFT detection, every model wrong

**idoft-02544** (spring-data-jdbc), label **flaky**. Kev-4B 0.90 (flagged non-flaky); Jev 0.07 (flagged non-flaky); CodeBERT CE 0.33 (flagged non-flaky).

Visible cue: nothing visible in the test.

```java
@Test
public void testMethod() {
    SqlIdentifierParameterSource parameters = new SqlIdentifierParameterSource(identifierProcessing);
    parameters.addValue(SqlIdentifier.unquoted("key1"), 111, 11);
    parameters.addValue(SqlIdentifier.unquoted("key2"), 111);
    SqlIdentifierParameterSource parameters2 = new SqlIdentifierParameterSource(identifierProcessing);
    parameters2.addValue(SqlIdentifier.unquoted("key2"), 222, 22);
    parameters2.addValue(SqlIdentifier.unquoted("key3"), 222);
    parameters.addAll(parameters2);
    assertSoftly(softly -> {
        softly.assertThat(parameters.getParameterNames()).isEqualTo(new String[] {
            "key1", "key2", "key3"
        }); softly.assertThat(parameters.getValue("key1")).isEqualTo(111); softly.assertThat(parameters.hasValue("key1")).isTrue(); softly.assertThat(parameters.getSqlType("key1")).isEqualTo(11); softly.assertThat(parameters.getValue("key2")).isEqualTo(222); softly.assertThat(parameters.hasValue("key2")).isTrue(); softly.assertThat(parameters.getSqlType("key2")).isEqualTo(22); softly.assertThat(parameters.getValue("key3")).isEqualTo(222); softly.assertThat(parameters.hasValue("key3")).isTrue(); softly.assertThat(parameters.getSqlType("key3")).isEqualTo(Integer.MIN_VALUE); softly.assertThat(parameters.getValue("blah")).isNull(); softly.assertThat(parameters.hasValue("blah")).isFalse(); softly.assertThat(parameters.getSqlType("blah")).isEqualTo(Integer.MIN_VALUE);
    });
}
```

## Example 5. FlakeBench categorization, Kev-4B or a hosted model right, CodeBERT CE wrong

**fb-00014** (camunda-cloud_zeebe), label **async wait**. Kev-4B async wait 0.05; Jev async wait 0.62; CodeBERT CE test order dependency 0.00.

Visible cue: sleep or wait (`Awaitility`); threads (`AtomicBoolean`).

```java
@Test
public void testMethod() {
    final AtomicBoolean highPrioElectionTriggered = spy(new AtomicBoolean());
    final AtomicBoolean lowPrioElectionTriggered = spy(new AtomicBoolean());
    final int targetPriority = 4;
    final PriorityElectionTimer timerHighPrio = new PriorityElectionTimer(Duration.ofMillis(100), threadContext, () -> highPrioElectionTriggered.set(true), log, targetPriority, targetPriority);
    final PriorityElectionTimer timerLowPrio = new PriorityElectionTimer(Duration.ofMillis(100), threadContext, () -> lowPrioElectionTriggered.set(true), log, targetPriority, 1);
    timerLowPrio.reset();
    timerHighPrio.reset();
    Awaitility.await().until(highPrioElectionTriggered::get);
    Awaitility.await().until(lowPrioElectionTriggered::get);
    final var inorder = Mockito.inOrder(highPrioElectionTriggered, lowPrioElectionTriggered);
    inorder.verify(highPrioElectionTriggered).set(true);
    inorder.verify(lowPrioElectionTriggered).set(true);
}
```

## Example 6. FlakeBench categorization, every model wrong

**fb-00001** (neo4j_neo4j), label **concurrency**. Kev-4B async wait 0.10; Jev async wait 0.84; CodeBERT CE test order dependency 0.01.

Visible cue: sleep or wait (`Thread.sleep`); threads (`AtomicInteger`).

```java
@Test
public void testMethod() throws Exception {
    RobustJobSchedulerWrapper robustWrapper = new RobustJobSchedulerWrapper(actualScheduler, log);
    AtomicInteger count = new AtomicInteger();
    JobHandle jobHandle = robustWrapper.scheduleRecurring("JobName", 1, count::incrementAndGet);
    assertEventually("run count", count::get, Matchers.greaterThanOrEqualTo(100), DEFAULT_TIMEOUT_MS, MILLISECONDS);
    robustWrapper.cancelAndWaitTermination(jobHandle);
    int finalCount = count.get();
    Thread.sleep(50);
    assertEquals(finalCount, count.get());
}
```

## Example 7. ReproFlake categorization, every strong model right

**reproflake-1103** (apache/camel), label **TD**. Kev-4B TD 0.68; Jev TD 0.96; CodeBERT CE ID 0.88.

Visible cue: sleep or wait (`await(`); threads (`AtomicInteger`).

```java
@Test
public void testMethod() throws Exception {
    context.start();
    AtomicInteger value = new AtomicInteger(0);
    CountDownLatch latch = new CountDownLatch(1);
    Flux.just(1, 2, 3).flatMap(e -> crs.to("bean:hello", e)).map(e -> e.getOut()).map(e -> e.getBody(String.class)).doOnNext(res -> Assert.assertEquals("Hello " + value.incrementAndGet(), res)).doOnNext(res -> latch.countDown()).subscribe();
    Assert.assertTrue(latch.await(2, TimeUnit.SECONDS));
}
```

## Example 8. ReproFlake categorization, every model wrong

**reproflake-0843** (j256/ormlite-core), label **OD**. Kev-4B ID 0.90; Jev ID 0.83; CodeBERT CE ID 0.45.

Visible cue: nothing visible in the test.

```java
@Test
public void testMethod() throws Exception {
    @SuppressWarnings("unchecked")
    Dao < Foo, String > dao = (Dao < Foo, String >) createMock(Dao.class);
    RuntimeExceptionDao < Foo, String > rtDao = new RuntimeExceptionDao < Foo, String >(dao);
    expect(dao.queryForId(isA(String.class))).andThrow(new SQLException("Testing catch"));
    replay(dao);
    assertThrowsExactly(RuntimeException.class, () -> {
        rtDao.queryForId("wow");
    });
    verify(dao);
}
```
