# TestNG Automation Architecture (7.10+ / Parallel / Listeners)

Load when structuring Java TestNG suites, `testng.xml` parallel execution, `@DataProvider`, listeners, or retries.

## 1. Annotation Lifecycle & Guardrails

```text
@BeforeSuite -> @BeforeTest -> @BeforeClass -> [@BeforeMethod -> @Test -> @AfterMethod] -> @AfterClass -> @AfterTest -> @AfterSuite
```

- Always mark teardown hooks `alwaysRun = true` (`@AfterMethod(alwaysRun = true)`) so failed setup/assertions never leak WebDriver or `ThreadLocal` sessions.
- Use `groups` (`smoke`, `regression`, `api`) cleanly; never depend on implicit alphabetical execution order (`dependsOnMethods` only for genuine multi-step setup when single-test isolation isn't practical).

## 2. `@DataProvider` & `testng.xml` Parallelism

- Set `parallel = true` on `@DataProvider(name = "...", parallel = true)` and configure thread pool sizing cleanly via `data-provider-thread-count="4"` in `testng.xml`.
- `testng.xml` parallel modes: `parallel="methods"` for stateless independent tests; `parallel="classes"` when `@BeforeClass` shares heavy setup; inject env config cleanly via `<parameter>` + `@Optional("chrome")`.
- Never use static mutable `SoftAssert`—instantiate a fresh `new SoftAssert()` inside each `@Test` (or `ThreadLocal<SoftAssert>`) and always call `softAssert.assertAll()`.

## 3. Listeners (`ITestListener`, `IRetryAnalyzer`, `IAnnotationTransformer`)

- Attach `ITestListener` (or `ISuiteListener`) via `testng.xml` `<listeners>` or Java `ServiceLoader` (`META-INF/services/org.testng.ITestNGListener`) for Allure attachments/metrics.
- Cap `IRetryAnalyzer` strictly (`maxRetries <= 1` in CI) and tag retried failures (`@Flaky` / status `FLAKY`)—never hide chronic flakiness silently; attach `IAnnotationTransformer` when injecting retries suite-wide.

## Linked Skills

- [maven-surefire.md](maven-surefire.md) | [allure-reporting.md](allure-reporting.md) | [json-test-data.md](json-test-data.md) | [java-coding.md](../../engineering-craft/references/java-coding.md)
