---
name: core-network
description: Resilient HTTP networking with OkHttp, Retrofit, full-jitter exponential backoff, auth interceptors, and NetworkObserver in :core:network.
license: Apache-2.0
metadata:
  author: vrickey123
  last-updated: '2026-09-15'
  keywords:
  - OkHttp
  - Retrofit
  - NetworkObserver
  - Retry Interceptor
  - Exponential Backoff
---

# Network: Resilient Networking Stack

## Key Concepts

| Class / Concept | Purpose & Responsibility |
| :--- | :--- |
| `RemoteDataSource` | Authoritative Retrofit service interface defining HTTP endpoints. |
| `NetworkObserver` | Real-time `ConnectivityManager` listener emitting hot `Flow<Boolean>`. |
| `RetryInterceptor` | HTTP interceptor executing exponential backoff with full jitter on 5xx errors. |
| `runNetworkCatching` | Safe caller translating HTTP status codes into typed `DomainError` outcomes. |

## Core Rules & Guardrails
1. **Exponential Backoff with Jitter**: Use exponential backoff with random jitter on transient 5xx/network errors.
2. **Never Retry 4xx Errors**: Client errors are permanent; fail fast and map directly to `DomainError`.
3. **Idempotency Key Header**: State-modifying POST requests must send `Idempotency-Key: <uuid>`.
4. **Non-Blocking Connectivity**: `NetworkObserver` drives UI banners without suppressing cached L2 reads.
5. **Pattern 1 Default**: Default to `RemoteDataSourceTemplate.md`; use `NetworkDetailTemplate.md` only when requested.

## Code Templates & Assets
- [RemoteDataSourceTemplate.md](assets/RemoteDataSourceTemplate.md): Retrofit API interface and remote data source.
- [NetworkDetailTemplate.md](assets/NetworkDetailTemplate.md): Pattern 2 full-content detail wire model.
- [RetryInterceptorTemplate.md](assets/RetryInterceptorTemplate.md): OkHttp retry interceptor with full jitter backoff.
- [AuthTokenInterceptorTemplate.md](assets/AuthTokenInterceptorTemplate.md): OkHttp Bearer token authentication injector.
- [AuthTokenManagerTemplate.md](assets/AuthTokenManagerTemplate.md): Token manager contract and default in-memory provider.
- [TokenAuthenticatorTemplate.md](assets/TokenAuthenticatorTemplate.md): OkHttp 401 Unauthorized token refresh authenticator.
- [runNetworkCatchingTemplate.md](assets/runNetworkCatchingTemplate.md): Safe network execution wrapper.
- [NetworkObserverTemplate.md](assets/NetworkObserverTemplate.md): Reactive connectivity stream.

## References
- [Network Reference Documentation](references/documentation.md)
- [Return Zero Deep Dive 04: Networking Resiliency](https://returnzero.dev/study/mobile/design/android-app-template#dd4)

## Trigger Phrases
- "RemoteDataSource", "OkHttp Retrofit", "NetworkObserver"
- "exponential backoff jitter", "runNetworkCatching", "Idempotency-Key"
