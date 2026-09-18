# HTTP Status to Domain Error Mapping Matrix

According to Return Zero Deep Dive 04 ("Errors are normal, not exceptional"), errors are partitioned strictly by architectural layer.

| HTTP Code | Classification | Responsible Layer | Action / Strategy | Domain Error Mapping | UI Presentation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **400 Bad Request** | Permanent Client Error | Repository | Never retry; fail immediately | `DomainError.BadInput` | Form field inline validation error |
| **401 Unauthorized** | Session Error | Network / Auth Interceptor | Refresh token or trigger re-auth | `DomainError.Unauthorized` | Redirect to login or show session banner |
| **403 Forbidden** | Permanent Client Error | Repository | Never retry; access denied | `DomainError.Forbidden` | "You don't have permission to view this item" |
| **404 Not Found** | Permanent Client Error | Repository | Never retry; resource missing | `DomainError.NotFound` | Dedicated empty/missing state illustration |
| **409 Conflict** | Concurrency Error | Repository / Outbox | Resolve via server timestamp or re-fetch | `DomainError.Conflict` | "Item updated elsewhere; refreshed" |
| **429 Too Many Requests**| Rate Limit | OkHttp Interceptor | Parse `Retry-After` header or back off | Propagate if budget exhausted | Toast / non-blocking warning |
| **500 Internal Server Error** | Transient Server Error | OkHttp Interceptor | Exponential backoff + jitter (up to 3x) | `DomainError.Unknown(500)` (if retries fail) | Retry snackbar / non-blocking toast |
| **502 Bad Gateway** | Transient Infrastructure | OkHttp Interceptor | Exponential backoff + jitter | `DomainError.Unknown(502)` (if retries fail) | Retry snackbar |
| **503 Service Unavailable**| Transient Server Error | OkHttp Interceptor | Exponential backoff + jitter | `DomainError.Unknown(503)` (if retries fail) | "Server busy; retrying..." |
| **504 Gateway Timeout** | Transient Timeout | OkHttp Interceptor | Exponential backoff + jitter | `DomainError.Unknown(504)` (if retries fail) | Retry button |
| **Network Loss / Socket** | Connectivity Outage | NetworkObserver (UI) | Do not spam toasts; display persistent banner | N/A (Session state) | Top-level non-blocking Offline Banner |

## Architectural Rules
1. **Never Retry 4xx Errors**: 4xx errors represent permanent defects (invalid input, forbidden action, missing resource). Retrying wastes radio power and battery without changing the outcome.
2. **Exponential Backoff with Random Jitter**:
   $$\text{backoff} = \min(\text{maxBackoff}, \text{base} \times 2^{\text{attempt}}) + \text{Random}(0, \text{jitter})$$
   Jitter prevents the "thundering herd" problem when the backend recovers.
3. **Idempotency Check Before Retry**:
   Only retry HTTP methods that are inherently safe (`GET`, `HEAD`, `PUT`, `DELETE`) or `POST` requests bearing an `Idempotency-Key` header (client-generated UUID from Outbox).
