# Android Repository Error Modeling & Offline-First Architecture

## 1. Domain Error Models vs. Exceptions vs. `kotlin.Result<T>`

In modern Kotlin and Android architecture (including the system design patterns emphasized on **returnzero.dev**), **a Repository should emit typed domain error models** (wrapped in a custom sealed hierarchy or an `Either<Error, Data>` type) rather than throwing raw exceptions or returning Kotlin's standard `Result<T>`.

### Why Typed Domain Error Models Win
* **Explicit Contracts:** Returning a sealed interface or class (e.g., `Outcome<User, DataError>`) forces callers (Use Cases or ViewModels) to handle failure states at compile time via exhaustive `when` blocks.
* **Decoupled Infrastructure:** A Repository's job is to hide data-source details (Retrofit, Room, GraphQL). Mapping an `HttpException(401)` or `SQLiteConstraintException` into a clean `DomainError.Unauthorized` or `DomainError.Conflict` prevents network/database libraries from leaking into your UI or domain layers.
* **Performance & Clarity:** Domain errors represent expected, recoverable states (like "offline" or "not found") rather than catastrophic bugs, avoiding the stack-trace allocation overhead of exceptions.

### Why to Avoid `kotlin.Result<T>` in Repositories
* **Untyped Failures:** `kotlin.Result<T>` hardcodes its failure branch to `Throwable`. Callers lose compile-time type safety and have to inspect raw exceptions (`when (val e = result.exceptionOrNull())`) to figure out what went wrong.
* **Coroutine Cancellation Traps:** Wrapping `suspend` calls in `runCatching` (the standard way to create a `Result`) catches `CancellationException` by default, which breaks structured concurrency unless you manually rethrow it.
* **Intended Purpose:** Kotlin's standard `Result` was built primarily for internal coroutine machinery and wrapping third-party Java/Kotlin callbacks—not as a domain-layer modeling tool.

### When Throwing Exceptions Still Makes Sense (Return Zero Option 1)
* **One-Shot Operations:** For one-shot repository operations triggered by UI events (e.g. pull-to-refresh), the network layer handles transient retries via OkHttp interceptors. The repository wraps the call, catches the infrastructure error (`HttpException`, `IOException`), and **throws a strongly-typed `DomainException`** wrapping a `DomainError`. This exception is safely caught by the ViewModel or a `catchDomainError` flow extension.
* **Unrecoverable Programmer Errors:** Reserve throwing standard exceptions (`IllegalStateException`, `IllegalArgumentException`) for broken invariants, misconfigured SDKs, or invalid arguments.
* **Cancellation Propagation:** Always allow coroutine `CancellationException` to propagate freely up the call stack.

## 2. Combining Typed Errors with Reactive `Flow` Streams (Return Zero Approach)

The `returnzero.dev` architecture separates **rendering** from **revalidation**, using a Room `Flow<T>` for UI rendering alongside a discriminated `UiState` sealed interface in the ViewModel.

### Stale-While-Revalidate (`Observe` & `Refresh`)
* **Single Source of Truth:** Room exposes the database table as an observable `Flow`. Any writer—initial load, pull-to-refresh, or WorkManager—updates the UI simply by upserting the database row.
* **Decoupled Refresh:** *"Render and revalidate are two independent decisions over one cached row."* `observeItems()` emits cached data immediately regardless of age, while `refreshItems()` runs in parallel (or on pull-to-refresh) to fetch from the network and write to Room.

### Layer Responsibilities
* **Network Layer (OkHttp/Retrofit):** Retries transient infrastructure errors (5xx, SocketTimeout) via `RetryInterceptor` with full jitter exponential backoff.
* **Repository Layer:** Translates permanent HTTP codes (400, 403, 404) into sealed `DomainError` types, throwing them wrapped in a `DomainException`.
* **UI Layer:** Modifies `UiState` variants (like `UiState.Error(val error: DomainError)`) when it catches a `DomainException`, or displays an offline banner when the `NetworkObserver` signals session-wide outage.
