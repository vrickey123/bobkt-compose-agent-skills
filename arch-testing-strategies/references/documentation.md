# Testing Strategies & 5-Layer Test Pyramid (Architecture)

Comprehensive architectural specification and test methodology for modern Android and Kotlin Compose applications, synthesizing the canonical Return Zero 5-layer test pyramid, shift-left testing discipline, coroutines under test, the Meszaros test double taxonomy, Paparazzi golden screenshots, and Gradle Managed Device (GMD) orchestration.

## Component Overview

| Attribute | Specification |
|:---|:---|
| **Layer & Scope** | Architecture / Testing (`src/test` & `src/androidTest` across all modules) |
| **Primary API** | 5-Layer Test Pyramid + Meszaros Double Taxonomy + MockK + Turbine + Robolectric + Paparazzi |
| **Key Collaborators** | JUnit 4, Google Truth, MockK, Coroutines Test, Turbine, Robolectric, Paparazzi, Hilt Testing |

## Public API: Test Drivers & Framework Contracts

| Function / Annotation / Harness | Parameters / Targets | Return Type / Scope | Concurrency / Dispatcher | Description |
|:---|:---|:---|:---|:---|
| **`mockk<T>()`** | `relaxed: Boolean = false`, `vararg moreInterfaces: KClass<*>` | Mock instance `T` | Thread-Safe | **Preferred Mocking Engine** ([MockK](https://github.com/mockk/mockk)). Constructs an idiomatic Kotlin mock proxy capable of intercepting final methods and coroutines. |
| **`coEvery { ... }`** | `stubBlock: suspend () -> T` | `MockKStubScope<T, T>` | Coroutine Scope | Stubs a suspending function call on a MockK mock. Use `returns value` or `just Runs` to specify behavior. |
| **`coVerify { ... }`** | `ordering: Ordering = Ordering.UNORDERED`, `exactly: Int = -1`, `verifyBlock: suspend () -> Unit` | `Unit` | Coroutine Scope | Verifies that suspending calls occurred on MockK mocks matching the specified occurrence count. |
| **`slot<T>()` & `capture(slot)`** | None | `CapturingSlot<T>` | Thread-Safe | Idiomatic Kotlin argument captor capturing method parameters during invocation verification. |
| **`runTest`** | `context: CoroutineContext = EmptyCoroutineContext`, `testBody: suspend TestScope.() -> Unit` | `TestResult` (JVM Unit / Robolectric) | `StandardTestDispatcher` (Virtual Clock) | Executes suspending tests with auto-skipping `delay()`, virtual time advancement, and uncaught coroutine exception tracking. |
| **`flow.test { ... }`** | `validate: suspend ReceiveTurbine<T>.() -> Unit` | `Unit` (Turbine Scope) | Current test scheduler | Captures cold/hot Flow emissions sequentially; asserts items via `awaitItem()`, `expectNoEvents()`, and `awaitComplete()`. |
| **`MainDispatcherRule`** | `val testDispatcher: TestDispatcher = StandardTestDispatcher()` | `TestWatcher` (JUnit 4 Rule) | Main thread replacement | Swaps `Dispatchers.Main` with a `TestDispatcher` before test execution and resets to platform Main after `@After`. |
| **`createComposeRule()`** | None | `ComposeContentTestRule` | Compose Recomposer Sync | Standalone Compose test rule for headless composables; exposes `setContent { ... }` and semantics matchers on JVM/device. |
| **`createAndroidComposeRule<A>()`** | Activity class: `Class<A>` | `AndroidComposeTestRule<ActivityScenarioRule<A>, A>` | Activity Lifecycle Sync | Hosts composable within a real `ComponentActivity` or `MainActivity`; used for screen-level and navigation integration tests. |
| **`Paparazzi.snapshot`** | `composable: @Composable () -> Unit`, `name: String? = null` | `Unit` | LayoutLib (JVM Headless) | Renders composable to a JVM off-screen canvas using Android Studio LayoutLib and diffs against committed golden PNGs. |
| **`@TestInstallIn`** | `components: Array<KClass<*>>`, `replaces: Array<KClass<*>>` | Class / Object Annotation | Hilt Compile-Time | Globally replaces a production Hilt module with a test module across the entire test runner process. |
| **`WorkManagerTestInitHelper`** | `context: Context`, `configuration: Configuration` | `Unit` | Synchronous Test Driver | Initializes `WorkManager` with an in-memory executor for synchronous outbox worker execution in Robolectric tests. |

## Data Models & Test Configurations

### 1. Official Android Testing Strategy Matrix

| Category | Subject | Runtime | Test Runner | Directory | Prompt |
|:---|:---|:---|:---|:---|:---|
| **Application** | `AppNav` | Android | AndroidJUnit4 | `androidTest` | Scaffold an AppNav E2E instrumentation test with bobkt templates. |
| **Feature** | `FooScreen` | Android | AndroidJUnit4 | `androidTest` | Scaffold an ArticleScreen Compose UI test with bobkt templates. |
| **Feature** | `FooSyncWorker` | JVM | AndroidJUnit4 (Robolectric) | `test` | Scaffold an ArticleSyncWorker Robolectric test with bobkt templates. |
| **Component** | `FooListItemCard` | JVM | JUnit4 (Paparazzi) | `test` | Scaffold an ArticleListItemCard Paparazzi screenshot test with bobkt templates. |
| **Component** | `FooItemEntityDao` | JVM | AndroidJUnit4 (Robolectric) | `test` | Scaffold an ArticleItemEntityDao Robolectric test with bobkt templates. |
| **Component** | `FooViewModel` | JVM | JUnit4 | `test` | Scaffold an ArticleListViewModel coroutines test with bobkt templates. |
| **Unit** | `FooMapper` | JVM | JUnit4 | `test` | Scaffold an ArticleMapper unit test with bobkt templates. |
| **Unit** | `FooUseCase` | JVM | JUnit4 | `test` | Scaffold an ArticleUseCase unit test with bobkt templates. |

### 2. Test Execution Environments across the 5 Layers

| Layer | Primary Target | Execution Environment | Typical Duration | Frameworks & Libraries | Assertion Scope |
|:---|:---|:---|:---|:---|:---|
| **Layer 1: Pure JVM Unit** | Domain Logic & Mappers | Plain JVM (`src/test`) | `< 10 ms` | JUnit 4, Google Truth, AssertK | Pure business rules, UseCase validation, Two-way DTO mappers. |
| **Layer 2: ViewModel Coroutines** | ViewModels & StateFlows | Plain JVM (`src/test`) | `< 50 ms` | `kotlinx-coroutines-test`, Turbine, `MainDispatcherRule` | `StateFlow<UiState>` emission sequences, `WhileSubscribed(5_000)` debounce, LCE state transitions. |
| **Layer 3: Robolectric Storage** | SQLite & Workers | Shadowed Android JVM (`src/test`) | `50 – 200 ms` | Robolectric (API 34), Room in-memory, WorkManager Test Driver | Room DAOs, SQLite foreign keys, database migrations, Outbox sync workers. |
| **Layer 4: Compose UI & Snapshot** | Visuals & Semantics | JVM (Paparazzi) or Device | `100 – 500 ms` | Paparazzi (LayoutLib) / `createComposeRule` | Golden image pixel regression, dark/light theme parity, semantics tree node clicks. |
| **Layer 5: Instrumentation E2E** | Full Navigation & Activity | Emulator / GMD (`src/androidTest`) | `2 – 15 seconds` | AndroidX Test, Android Test Orchestrator, Hilt | Real `MainActivity`, navigation back-stack, system dialogs, inter-module graph integration. |

### 3. Meszaros Test Double Taxonomy for Android

| Double Type | Role & Behavior | When to Use in Android Architecture | Implementation Example |
|:---|:---|:---|:---|
| **Dummy** | Passed around but never actually used; fills parameter lists. | Unused callbacks, non-null identifiers in constructor arguments. | `onItemClick = {}` |
| **Stub** | Provides canned, hardcoded answers to calls made during test. | Pure read-only collaborators with static responses. | `every { clock.instant() } returns Instant.parse("2026-09-15T00:00:00Z")` |
| **Fake** | Working implementation with in-memory shortcuts (no disk/network). | **Preferred for Repositories & Data Sources**. Retains realistic StateFlow behavior. | `FakeFooItemsRepository` backed by `MutableStateFlow<List<FooItem>>` |
| **Spy** | Wraps a real object while recording calls made to it. | Verifying side effects on legacy classes or platform loggers. | `spyk(realRepository)` |
| **Mock** | Pre-programmed with expectations of calls; asserts interactions. | Strictly for verification of non-state side-effects (analytics, telemetry, push tokens). Preferred library: **[MockK](https://github.com/mockk/mockk)** over Mockito-Kotlin due to native coroutine support (`coEvery`, `coVerify`), relaxed mocks, and final class mocking. | `coVerify(exactly = 1) { analytics.track("item_liked", capture(slot)) }` |

## Architectural Rules & Guardrails

1. **Shift-Left Discipline Rule**: Developers and AI coding agents MUST write tests at the lowest feasible pyramid layer. If a state machine can be proven with a Fake Repository on the plain JVM, do NOT write an instrumentation test for it.
2. **Deterministic Time & Dispatcher Invariant**: Code under test MUST NEVER reference static dispatchers (`Dispatchers.IO`, `Dispatchers.Main`) directly. Always inject `CoroutineDispatcher` to allow `StandardTestDispatcher` and `advanceUntilIdle()` to control the execution clock.
3. **Flow State-Faking Rule**: Collaborators that expose `StateFlow` or `Flow` MUST be faked using a working in-memory `MutableStateFlow` container. Mocking `Flow` via MockK stubs causes brittle re-stubbing and fails to simulate asynchronous collection dynamics.
4. **Hermeticity Requirement**: Every test MUST be hermetic. No test may hit live network servers, read the unmocked wall clock, or rely on ambient device locales. Wrap clocks in `java.time.Clock` and pin locales to `Locale.US` and `UTC`.
5. **Hilt Rule Ordering Guardrail**: In instrumentation tests, `HiltAndroidRule` MUST be configured with `order = 0`, and `createAndroidComposeRule` with `order = 1`. Inverting this order launches the activity before Hilt injects dependencies, causing immediate `UninitializedPropertyAccessException` crashes.
6. **One-Process-Per-Test Invariant**: For instrumented UI suites larger than 50 tests, Gradle build files MUST configure `ANDROIDX_TEST_ORCHESTRATOR` with `clearPackageData = true` to prevent state leakage across tests.

## Anti-Patterns & Pitfalls

| Anti-Pattern | Why It Fails | Canonical Remediation |
|:---|:---|:---|
| **Hardcoding `Dispatchers.IO` in Logic** | Virtual time in `runTest` cannot intercept hardcoded platform pools; `advanceUntilIdle()` hangs or skips nothing. | Inject `CoroutineDispatcher` via Hilt `@IoDispatcher`; bind `StandardTestDispatcher(testScheduler)` in tests. |
| **Mocking StateFlows with MockK** | Stubs do not emit updates on mutation, fail to simulate backpressure, and miss race conditions in `combine()`. | Use the Meszaros taxonomy: build a stateful `FakeRepository` backed by `MutableStateFlow`. |
| **Inverted Test Pyramid ("Ice Cream Cone")** | Pushing business logic into Layer 5 instrumentation tests makes the CI pipeline slow (40+ mins) and brittle to flakiness. | Shift left: write 70% of tests as Layer 1/2 JVM tests, 20% as Layer 3/4, and reserve Layer 5 for critical paths. |
| **Screenshotting Animated Surfaces** | Taking visual golden diffs during infinite animations or shimmer loaders causes random pixel mismatch failures. | Disable animations in Paparazzi / Compose tests; snapshot only deterministic, static UI states. |
| **Unordered Test Rules in Hilt** | Declaring `@get:Rule val compose = createAndroidComposeRule()` before `val hilt = HiltAndroidRule()` launches the Activity prior to injection. | Specify explicit rule orders: `@get:Rule(order = 0) val hilt = HiltAndroidRule(this)` and `@get:Rule(order = 1) val compose = ...`. |
| **Non-Hermetic Wall Clock in Tests** | Calling `System.currentTimeMillis()` or `Instant.now()` yields different results based on execution time, breaking assertion diffs. | Inject a `Clock` primitive and bind `Clock.fixed(Instant.parse(...), ZoneOffset.UTC)` in tests. |

## Implementation Patterns & Templates

- [flowchart_five_layer_test_pyramid.md](../assets/flowchart_five_layer_test_pyramid.md) - Mermaid visualization of the 5-layer test pyramid.
- [TestScaffoldingPromptTemplate.md](../assets/TestScaffoldingPromptTemplate.md) - Standardized prompt templates for scaffolding tests across all 5 pyramid layers.
- [UseCaseUnitTestTemplate.md](../assets/UseCaseUnitTestTemplate.md) - Layer 1 pure JVM unit test for domain interactors.
- [MapperUnitTestTemplate.md](../assets/MapperUnitTestTemplate.md) - Layer 1 pure JVM unit test for Three-Model mappers.
- [MockkInteractionUnitTestTemplate.md](../assets/MockkInteractionUnitTestTemplate.md) - Layer 1 MockK interaction test for telemetry and side-effects.
- [MainDispatcherRuleTemplate.md](../assets/MainDispatcherRuleTemplate.md) - Reusable JUnit 4 test watcher swapping `Dispatchers.Main` with `StandardTestDispatcher`.
- [FakeFooItemsRepositoryTemplate.md](../assets/FakeFooItemsRepositoryTemplate.md) - Working in-memory fake repository backed by `MutableStateFlow`.
- [ViewModelCoroutinesTestTemplate.md](../assets/ViewModelCoroutinesTestTemplate.md) - Layer 2 ViewModel coroutines, virtual clock, and Turbine state tests.
- [RoomDaoRobolectricTestTemplate.md](../assets/RoomDaoRobolectricTestTemplate.md) - Layer 3 headless in-memory Room SQLite DAO queries and Flow observation.
- [WorkManagerRobolectricTestTemplate.md](../assets/WorkManagerRobolectricTestTemplate.md) - Layer 3 background outbox worker execution using `TestListenableWorkerBuilder`.
- [ComposeUiTestTemplate.md](../assets/ComposeUiTestTemplate.md) - Layer 4 headless UI test verifying semantics nodes, accessibility, and clicks.
- [ScreenshotPaparazziTestTemplate.md](../assets/ScreenshotPaparazziTestTemplate.md) - Layer 4 JVM golden image pixel-diff regression test rendered via LayoutLib.
- [NavigationE2ETestTemplate.md](../assets/NavigationE2ETestTemplate.md) - Layer 5 end-to-end integration test with `MainActivity`, `@TestInstallIn`, and rule ordering.

## Automated Verification Scripts

- [verify_skills.py](../scripts/verify_skills.py) - Automated test suite verifying agentskills.io compliance, relative link integrity, Kotlin syntax, README template catalogs, and 5-Layer Test Pyramid architectural rules across all 22 skill modules.

## References

- [domain-usecase](../../domain-usecase/references/documentation.md) - Pure Kotlin business logic interactors (Layer 1 target).
- [data-repository](../../data-repository/references/documentation.md) - Two-tier caching and outbox synchronization (Layer 1–3 target).
- [ui-viewmodel](../../ui-viewmodel/references/documentation.md) - StateFlow lifecycle and UDF mapping (Layer 2 target).
- [core-database-item-dao](../../core-database-item-dao/references/documentation.md) - Room DAO local storage (Layer 3 target).
- [ui-screen](../../ui-screen/references/documentation.md) - Stateless Compose screen components (Layer 4 target).
- [app-navigation](../../app-navigation/references/documentation.md) - AppNavHost and Navigation 3 integration (Layer 5 target).

## Documentation Web Links

- [MockK Kotlin Mocking Library](https://github.com/mockk/mockk) | [Return Zero Testing Guide](https://returnzero.dev/study/mobile/design/android-app-template#testing)
- [Android Official Testing Strategies](https://developer.android.com/training/testing/fundamentals/strategies) | [Return Zero Build Systems](https://returnzero.dev/study/mobile/design/android-app-template#build-systems)
- [Kotlinx Coroutines Test Guide](https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-test/) | [CashApp Turbine](https://github.com/cashapp/turbine)
- [CashApp Paparazzi Library](https://github.com/cashapp/paparazzi) | [Robolectric JVM Android Shadows](https://robolectric.org/)

## Dependencies (Version Catalog)

```toml
[versions]
junit4 = "4.13.2"
truth = "1.4.2"
mockk = "1.13.12"
kotlinx-coroutines = "1.9.0"
turbine = "1.1.0"
robolectric = "4.13"
paparazzi = "1.3.4"
androidx-test = "1.6.1"
androidx-test-orchestrator = "1.5.0"
hilt = "2.51.1"

[libraries]
# Layer 1 & 2: JVM Unit & Coroutine Testing
test-junit4 = { module = "junit:junit", version.ref = "junit4" }
test-truth = { module = "com.google.truth:truth", version.ref = "truth" }
test-mockk = { module = "io.mockk:mockk", version.ref = "mockk" }
test-mockk-android = { module = "io.mockk:mockk-android", version.ref = "mockk" }
test-coroutines = { module = "org.jetbrains.kotlinx:kotlinx-coroutines-test", version.ref = "kotlinx-coroutines" }
test-turbine = { module = "app.cash.turbine:turbine", version.ref = "turbine" }
# Layer 3: Robolectric Local Storage
test-robolectric = { module = "org.robolectric:robolectric", version.ref = "robolectric" }
test-room = { module = "androidx.room:room-testing", version.ref = "room" }
test-workmanager = { module = "androidx.work:work-testing", version.ref = "workManager" }
# Layer 4: Screenshot & Compose Testing
test-compose-ui = { module = "androidx.compose.ui:ui-test-junit4" }
test-compose-manifest = { module = "androidx.compose.ui:ui-test-manifest" }
# Layer 5: Instrumentation & Hilt
test-runner = { module = "androidx.test:runner", version.ref = "androidx-test" }
test-rules = { module = "androidx.test:rules", version.ref = "androidx-test" }
test-orchestrator = { module = "androidx.test:orchestrator", version.ref = "androidx-test-orchestrator" }
test-hilt = { module = "com.google.dagger:hilt-android-testing", version.ref = "hilt" }
test-hilt-compiler = { module = "com.google.dagger:hilt-compiler", version.ref = "hilt" }
```
