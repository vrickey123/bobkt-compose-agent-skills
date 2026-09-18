# Architecture: Error Handling

Error handling models failures as `sealed class`es rather than unhandled runtime exceptions. The network, domain, and UI layers each have a respective error model so that raw errors such as `4xx` are mapped into domain-specific results. These are reduced and rendered loading, content, or actionable error UI states (see [Return Zero Error Handling](https://returnzero.dev/study/mobile/design/android-app-template#dd4)).

---

## Component Overview

| Attribute | Specification |
| :--- | :--- |
| **Layer & Scope** | Cross-Cutting Architecture (`:core:network`, `:core:utils`, Domain) |
| **Primary API** | `RetryInterceptor`, `runNetworkCatching`, `DomainError` |
| **Key Collaborators** | `OkHttpClient`, Repositories, ViewModels, `OfflineBanner` |

---

## Public API

| Function / Component | Parameters | Return Type | Concurrency / Dispatcher | Description |
| :--- | :--- | :--- | :--- | :--- |
| `RetryInterceptor` | `chain: Interceptor.Chain` | `Response` | OkHttp ThreadPool | Automatically retries transient 5xx/timeout failures with exponential backoff & jitter. |
| `runNetworkCatching()` | `block: suspend () -> T` | `Result<T>` | `suspend` | Catches Retrofit `HttpException` and maps 4xx status codes into typed `DomainError`s. |
| `NetworkObserver.observe()` | None | `Flow<Boolean>` | Cold `Flow` | Emits real-time device connectivity status (`true` = online, `false` = offline). |

---

## Data Models & Schema

### HTTP Status to Domain Error Mapping (`Error Matrix`)
*Deterministic ownership and retry policy matrix.*

| HTTP Status | Category | Layer Responsibility | Retry Policy | Domain Mapping | UI Presentation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **5xx / Timeout** | Transient Infrastructure | OkHttp Network Layer | Exponential backoff (3 attempts with jitter) | N/A (Handled internally) | None if recovered; fallback to cached data |
| **400 Bad Request** | Permanent Client Error | Repository Layer | Never Retry (0 attempts) | `DomainError.BadInput` | Inline field error message |
| **403 Forbidden** | Permanent Auth Error | Repository Layer | Never Retry (0 attempts) | `DomainError.Forbidden` | Re-auth prompt or permission gate |
| **404 Not Found** | Permanent Resource Error | Repository Layer | Never Retry (0 attempts) | `DomainError.NotFound` | Full-screen `EmptyState` container |
| **Network Loss** | Session Connectivity | UI Tier (`NetworkObserver`) | Handled via WorkManager | N/A | Persistent, non-blocking `OfflineBanner` |

---

## Code Example

```kotlin
suspend fun <T> runNetworkCatching(block: suspend () -> T): Result<T> = try {
    Result.success(block())
} catch (e: HttpException) {
    val domainError = when (e.code()) {
        400 -> DomainError.BadInput
        403 -> DomainError.Forbidden
        404 -> DomainError.NotFound
        else -> DomainError.Unknown(e.code())
    }
    Result.failure(DomainException(domainError))
} catch (e: IOException) {
    Result.failure(DomainException(DomainError.Unknown(0)))
}
```

---

## Architectural Rules & Guardrails

### 1. Three-Tiered Error Partitioning
1. **Network Layer (OkHttp)**: Owns transient transport failures (`SocketTimeoutException`, 502 Bad Gateway). Retries silently with exponential backoff.
2. **Repository Layer**: Owns semantic HTTP errors (4xx). Catches `HttpException` and maps status codes into sealed `DomainError` types.
3. **UI Layer**: Owns presentation state and device connectivity. `NetworkObserver` drives a non-blocking `OfflineBanner` without triggering toast alerts for background failures.

### 2. Never Retry 4xx Errors
A 4xx HTTP response signals an invalid request, missing resource, or authentication violation. Retrying a 4xx error is an anti-pattern that wastes cellular radio power and battery.

### 3. Only Retry Idempotent Methods
`RetryInterceptor` must only retry idempotent HTTP verbs (`GET`, `PUT`, `DELETE`) or `POST` requests bearing a client-minted `Idempotency-Key` header. Non-idempotent `POST` or `PATCH` requests must not be automatically retried.

### 4. Non-Blocking Session Feedback
Network outages must not trigger barrage modal dialogs or error toasts. The UI surfaces a persistent `OfflineBanner` while continuing to display cached SQLite data.

---

## Anti-Patterns & Pitfalls

| Anti-Pattern | Why It Fails | Canonical Remediation |
| :--- | :--- | :--- |
| **Retrying 4xx HTTP Errors** | Permanent errors cannot succeed on retry; wastes battery and bandwidth. | Map 4xx immediately to `DomainError` without retry. |
| **Retrying Non-Idempotent POSTs** | Can duplicate purchases, payments, or outbox actions on the server. | Only retry requests carrying an `Idempotency-Key` header. |
| **Error Dialog Barrage on Disconnect** | Annoying modal popups interrupt user experience when offline. | Render persistent non-blocking `OfflineBanner` via `NetworkObserver`. |
| **Leaking Retrofit Exceptions to UI** | Couples Compose composables to network wire transport. | Wrap calls in `runNetworkCatching` and expose typed `DomainError`s. |

---

## Implementation Patterns & Templates
- [ErrorFlowSequenceDiagram.md](../assets/ErrorFlowSequenceDiagram.md)
- [HttpStatusToDomainErrorMatrix.md](../assets/HttpStatusToDomainErrorMatrix.md)

---

## References
- [documentation.md](../../core-network/references/documentation.md)
- [documentation.md](../../core-utils/references/documentation.md)
- [documentation.md](../../ui-screen/references/documentation.md)

---

## Documentation Web Links
- https://returnzero.dev/study/mobile/design/android-app-template#dd4
- https://developer.android.com/topic/architecture/data-layer#handling-errors

---

## Dependencies
- `com.squareup.okhttp3:okhttp`
- `com.squareup.retrofit2:retrofit`