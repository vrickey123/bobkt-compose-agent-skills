# Core Utilities (Core / Domain)

The `core-utils` module provides fundamental domain error primitives, sealed exception hierarchies, and performance-optimized Kotlin Coroutines/Flow operators used across application layers. In the Return Zero architecture (Deep Dive 04: "Errors are normal, not exceptional"), it strictly differentiates between transient infrastructure errors and permanent client domain errors.

---

## Component Overview

| Attribute | Specification |
| :--- | :--- |
| **Layer & Scope** | Core Utilities (`:core:utils`) |
| **Primary API** | `DomainError`, `DomainException`, `catchDomainError` |
| **Key Collaborators** | Repositories, ViewModels, UseCases |

---

## Public API

| Function / Type | Parameters | Return Type | Concurrency / Dispatcher | Description |
| :--- | :--- | :--- | :--- | :--- |
| `DomainError` | None | `sealed interface` | Pure Type | Strongly-typed hierarchy of domain-level errors (NotFound, Forbidden, BadInput, Unknown). |
| `DomainException` | `error: DomainError` | `class : Exception()` | Pure Exception | Exception wrapper for carrying typed domain errors across coroutine boundaries. |
| `catchDomainError()` | `action: suspend (DomainError) -> Unit` | `Flow<T>` | `inline` Flow operator | Zero-allocation Flow exception interceptor and mapper. |

---

## Data Models & Schema

### `DomainError` (`Domain Sealed Hierarchy`)
*Model representing permanent, business-meaningful error outcomes.*

| Variant | Underlying Cause | HTTP Code | UI Presentation |
| :--- | :--- | :--- | :--- |
| `DomainError.NotFound` | Requested resource slug/ID does not exist. | 404 | "Item not found" empty container. |
| `DomainError.Forbidden` | Authenticated user lacks permission. | 403 | "Access denied" warning container. |
| `DomainError.BadInput` | Malformed parameter or validation failure. | 400 | Inline form field validation error. |
| `DomainError.Unknown` | Unmapped error or non-recoverable failure. | 500+ | Generic retry state container. |

---

## Code Example

```kotlin
sealed interface DomainError {
    data object NotFound : DomainError
    data object Forbidden : DomainError
    data object BadInput : DomainError
    data class Unknown(val code: Int) : DomainError
}

class DomainException(val error: DomainError) : Exception()

inline fun <T> Flow<T>.catchDomainError(
    crossinline action: suspend (DomainError) -> Unit
): Flow<T> = catch { exception ->
    val mappedError = when (exception) {
        is DomainException -> exception.error
        else -> DomainError.Unknown(500)
    }
    action(mappedError)
}
```

---

## Architectural Rules & Guardrails

### 1. Zero Android Platform Dependencies
`core-utils` must remain pure Kotlin. Domain error types and Flow extension operators must not import Android SDK classes (`android.*`), maintaining testability and cross-module portability.

### 2. Zero-Allocation Flow Operators
High-frequency hot flows (such as feed item streams or search queries) must not allocate closure objects on every emission or error check. Use `inline` and `crossinline` on Flow extension functions to eliminate lambda runtime allocations.

### 3. Model Permanent Domain Failures Explicitly
Never expose raw HTTP status codes (e.g. 404, 403) or Retrofit `HttpException` directly to the UI layer. All permanent failures must be converted into domain types before reaching ViewModels or Composables.

---

## Anti-Patterns & Pitfalls

| Anti-Pattern | Why It Fails | Canonical Remediation |
| :--- | :--- | :--- |
| **Leaking HTTP Exceptions to UI** | Propagating `IOException` or `HttpException` to ViewModels forces UI layers to know about network transport details. | Convert HTTP exceptions to `DomainError` in repository before emitting. |
| **Treating 5xx Errors as Domain Errors** | Transient errors (500, 502, timeouts) belong to network retry budgets; converting to domain errors aborts automatic retry recovery. | Let OkHttp retry interceptor manage 5xx errors. |
| **Non-Inlined Hot Flow Operators** | Allocates new closure objects on every emission, triggering GC pauses during fast list scrolling. | Mark utility Flow operators as `inline` with `crossinline` lambdas. |

## Implementation Patterns & Templates
- [DomainErrorTemplate.md](../assets/DomainErrorTemplate.md)
- [catchDomainErrorTemplate.md](../assets/catchDomainErrorTemplate.md)

## References
- [documentation.md](../../arch-error-handling/references/documentation.md)
- [documentation.md](../../core-network/references/documentation.md)

## Documentation Web Links
- https://returnzero.dev/study/mobile/design/android-app-template#dd4
- https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.flow/catch.html

## Dependencies
- `org.jetbrains.kotlinx:kotlinx-coroutines-core`
