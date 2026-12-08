# Visible cues: the fixed pattern list

A **cue** is a text pattern in a test's code. The list is fixed and deterministic. It runs over exactly the code a model reads (`src/data/inputs.py::model_input`), and the same input always gets the same tags. It describes the code; it is not a diagnosis of why a test is flaky, and not a model's reason for its score.

- **Frozen at:** tag `cues-v1`. The list was frozen at commit `5735451` of the development history, which this repository does not carry; here the tag marks the first public commit, where the list and the tagger are byte-identical to the frozen ones (`scripts/cue_validation.py` checks this). The list is `CUES` in `scripts/examples.py` and the tagger is `cues()` in the same file. Neither has changed since. Any change needs a recorded decision and a new tag.
- **How tests are tagged:** a test gets every category whose pattern it matches, so one test can carry several cues. A test that matches none is tagged "nothing visible in the test".
- **How the list was built:** it was extended after reading some examples of model inputs, so it is a choice made after seeing data.
- **Limits:**
  - A cue inside a method the test calls is invisible to it.
  - A matching pattern can be harmless. For example, a `static` constant matches "shared static state".

| Category | What it matches | Example (tagged with this category only) |
| --- | --- | --- |
| sleep or wait | `Thread.sleep`, other `sleep(` calls, calls named `wait…(` or `await…(`, `.join(` with a numeric timeout, `timeout(`, calls named `until…(`, `blockUntil…`, `Awaitility`, `TimeUnit.<unit>.sleep` | `Thread.sleep(500);` |
| clock or date | `System.currentTimeMillis`, `System.nanoTime`, calls ending in `nanoTime(` or `NanoTime(`, `now(`, `new Date(`, the Java date and time types (`LocalDate`, `LocalDateTime`, `LocalTime`, `Instant`, `Clock`, `Calendar`, `GregorianCalendar`, `ZonedDateTime`, `OffsetDateTime`, `TimeZone`, `ZoneId`, `SimpleDateFormat`, `DateFormat`, `DateTimeFormatter`) | `long start = System.currentTimeMillis();` |
| hash-based or unordered iteration | `HashMap`, `HashSet`, `Hashtable`, `IdentityHashMap`, `WeakHashMap`, `.keySet()`, `.entrySet()`, `.values()`, `.hashCode(`, `identityHashCode`, reflection listings (`getDeclared…`, `getMethods(`, `getFields(`, `getAnnotations(`, `getParameters(`, `Reflection…`), JSON serialization (`ObjectMapper`, Jackson, Gson, `writeValueAsString`, `toJson`, `toJsonString`, `JSONObject`, `JSONAssert`) | `Set<String> names = new HashSet<>();` |
| shared static state | `static`, `System.setProperty`, `System.clearProperty`, `System.getProperty`, `getInstance(`, `setUpClass` and `tearDownClass`, `@BeforeClass`, `@AfterClass`, `@BeforeAll`, `@AfterAll`, and a call that changes an upper-case constant (`CONSTANT.set…(`, `put…`, `add…`, `clear…`, `reset…`, `remove…`) | `System.setProperty("app.mode", "test");` |
| threads | `Thread` (except `Thread.sleep`), `Executor`, `ExecutorService`, `Executors`, `Runnable`, `Callable`, `CompletableFuture`, `Future`, `ForkJoinPool`, `CountDownLatch`, `CyclicBarrier`, `Semaphore`, `ConcurrentHashMap`, `synchronized`, `volatile`, `AtomicInteger`, `AtomicLong`, `AtomicBoolean`, `AtomicReference`, `.parallel(` and `.parallelStream(` | `ExecutorService pool = Executors.newFixedThreadPool(4);` |
| network or file I/O | `Socket`, `ServerSocket`, `URL`, `URI`, `HttpClient`, `HttpURLConnection`, `InetAddress`, `InetSocketAddress`, `localhost`, `File`, `Files`, `Path`, `Paths`, `FileInputStream`, `FileOutputStream`, `RandomAccessFile`, `TemporaryFolder`, `TempDir`, `getPort(`, `127.0.0.1` | `File out = new File("target/out.txt");` |

## The exact patterns

These are Python regular expressions, searched anywhere in the model input (`re.search`). They are copied from `CUES` at `cues-v1`, and a test (`tests/test_cue_validation.py`) checks that they still match it.

```text
sleep or wait
\bThread\.sleep\b|\bsleep\s*\(|\b(wait|await)\w*\s*\(|\.join\s*\(\s*\d|\btimeout\s*\(|\buntil\w*\s*\(|\bblockUntil\w*|\bAwaitility\b|\bTimeUnit\.\w+\.sleep\b

clock or date
\bSystem\.(currentTimeMillis|nanoTime)\b|\b\w*[Nn]anoTime\s*\(|\bnow\s*\(|\bnew Date\s*\(|\b(LocalDate|LocalDateTime|LocalTime|Instant|Clock|Calendar|GregorianCalendar|ZonedDateTime|OffsetDateTime|TimeZone|ZoneId|SimpleDateFormat|DateFormat|DateTimeFormatter)\b

hash-based or unordered iteration
(?:\b|new)(Hash(Map|Set)|Hashtable|IdentityHashMap|WeakHashMap)\b|\.(keySet|entrySet)\s*\(\s*\)|\b[a-z]\w*\.values\s*\(\s*\)|\.hashCode\s*\(|\bidentityHashCode\b|\bgetDeclared\w*|\bget(Methods|Fields|Annotations|Parameters)\s*\(|\bReflection\w*|(?i:objectmapper|jackson|\bgson\b|writeValueAsString|tojson|tojsonstring|jsonobject|jsonassert)

shared static state
\bstatic\b|\bSystem\.(setProperty|clearProperty|getProperty)\b|\bgetInstance\s*\(|\b(setUp|tearDown)Class\b|@(BeforeClass|AfterClass|BeforeAll|AfterAll)\b|\b[A-Z][A-Z0-9_]{2,}\s*\.\s*(set|put|add|clear|reset|remove)\w*\s*\(

threads
\bThread\b(?!\s*\.\s*sleep)|\b(Executor|ExecutorService|Executors|Runnable|Callable|CompletableFuture|Future|ForkJoinPool|CountDownLatch|CyclicBarrier|Semaphore|ConcurrentHashMap|synchronized|volatile|Atomic(Integer|Long|Boolean|Reference))\b|\.parallel(Stream)?\s*\(

network or file I/O
\b(Socket|ServerSocket|URL|URI|HttpClient|HttpURLConnection|InetAddress|InetSocketAddress|localhost|File|Files|Path|Paths|FileInputStream|FileOutputStream|RandomAccessFile|TemporaryFolder|TempDir)\b|\bgetPort\s*\(|\b127\.0\.0\.1\b
```

## How well the cues track known flakiness categories

`results/cue_validation/cue_validation.md` checks the list against FlakeBench's own category labels on its flaky tests. The labels played no part in building the list. Still, 37 of the 276 flaky tests were among the examples read while extending it, so the check is reported both with and without those 37.

It reports each mapped pair's precision and recall, with project-clustered intervals:
- async wait ↔ sleep or wait;
- time ↔ clock or date;
- unordered collections ↔ hash-based or unordered iteration;
- concurrency ↔ threads.

It also reports the share of each category tagged "nothing visible in the test", and the agreement with IDoFT's root-cause categories: Cohen's kappa −0.009 [−0.096, +0.093] (`results/root_cause/root_cause.md`). Shared static state and network or file I/O have no FlakeBench counterpart.
