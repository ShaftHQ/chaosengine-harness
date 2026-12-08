# JUnit 5 / 6 (Platform / Jupiter) Testing Guide

Load when designing JUnit Jupiter unit, API, or E2E suites, parameterized specs, extensions, or parallel execution configs.

## 1. Lifecycle, Tagging & Extensions

- Prefer **JUnit Extensions** (`@ExtendWith(...)` / `BeforeEachCallback` / `AfterEachCallback` / `TestWatcher`) over base-class inheritance (`BaseTest`).
- Ensure `AfterEachCallback` always cleans `ThreadLocal` resources even when `BeforeEachCallback` throws midway.
- Tag tests with `@Tag("smoke")`, `@Tag("integration")` and run filtered subsets cleanly via `-Dgroups=smoke` in Maven Surefire/Failsafe.

## 2. Parallel Execution (`junit-platform.properties`)

Configure parallel execution declaratively in `src/test/resources/junit-platform.properties`:

```properties
junit.jupiter.execution.parallel.enabled=true
junit.jupiter.execution.parallel.mode.default=concurrent
junit.jupiter.execution.parallel.mode.classes.default=concurrent
junit.jupiter.execution.parallel.config.strategy=dynamic
junit.jupiter.execution.parallel.config.dynamic.factor=1.0
```

- Annotate tests reading/mutating shared external state cleanly with `@Execution(ExecutionMode.SAME_THREAD)` or `@ResourceLock(value = "env-config", mode = ResourceAccessMode.READ_WRITE)`.
- Guard shared class setup with `@TestInstance(Lifecycle.PER_CLASS)` only when fixtures are immutable/thread-safe.

## 3. Parameterized Specs & Nested Grouping

- Use `@ParameterizedTest(name = "{0}")` with `@ValueSource`, `@CsvSource`, `@EnumSource`, or `@MethodSource` backed by JSON fixtures (`json-test-data.md`).
- Group related behavior cleanly using `@Nested` classes and human-readable `@DisplayName` reports for Allure integration.

## Linked Skills

- [maven-surefire.md](maven-surefire.md) | [allure-reporting.md](allure-reporting.md) | [java-coding.md](../../engineering-craft/references/java-coding.md) | [isolation.md](../../unit-and-component-testing/references/isolation.md)
