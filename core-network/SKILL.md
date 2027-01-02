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
| `safeNetworkCall` | Safe caller translating Retrofit `Response<T>` / exceptions into typed `DataError.Network` within `Result`. |

## Core Rules & Guardrails
1. **Exponential Backoff with Jitter**: Use exponential backoff with random jitter on transient 5xx/network errors.
2. **Never Retry 4xx Errors**: Client errors are permanent; fail fast and map directly to `DataError`.
3. **Idempotency Key Header**: State-modifying POST requests must send `Idempotency-Key: <uuid>`.
4. **Non-Blocking Connectivity**: `NetworkObserver` drives UI banners without suppressing cached L2 reads.
5. **Pattern 1 Default**: Default to `RemoteDataSourceTemplate.md`; use `NetworkDetailTemplate.md` only when requested.
6. **Networking Testing Strategy Selection**:
   - Use **`RetrofitRemoteDataSourceMockWebServerTestTemplate.md`** (MockWebServer HTTP server) when verifying Retrofit annotations (`@GET`, `@Query`), OkHttp interceptors, HTTP status codes (200, 401, 503), or `kotlinx.serialization` JSON converter parsing.
   - Use **`FakeRemoteDataSourceTestTemplate.md`** (Pure Kotlin Fake RemoteDataSource) when performing fast (<10ms) zero-overhead unit testing of Repositories and UseCases on the host JVM.
7. **Retrofit 3.0.0 & Serialization Converter Alignment**: Use Square's official `com.squareup.retrofit2:converter-kotlinx-serialization` with `com.squareup.retrofit2:retrofit` via a shared `version.ref = "retrofit"` (`3.0.0`) rather than Jake Wharton's deprecated `retrofit2-kotlinx-serialization-converter`. For existing consuming projects that already have `retrofit = "2.11.0"` in `gradle/libs.versions.toml`, `scaffold_feature.py`'s `merge_version_catalog` intentionally preserves existing keys so project-pinned versions are not overwritten—agents must manually bump `retrofit = "3.0.0"` in those catalogs when upgrading.
8. **Classpath Encapsulation (`:core:network`)**: Expose `api(libs.okhttp)` from `:core:network` so Hilt's generated `SingletonC` in `:app` and Coil image loaders resolve `OkHttpClient`, while keeping `implementation(libs.retrofit)` internal and keeping `safeRemoteCall` non-`inline` so `retrofit2.HttpException` never leaks onto `:feature:*-data`'s compile classpath.
9. **Multi-Module Serialization IDE Lint Alignment**: Declare `implementation(libs.androidx.core.ktx)` (`1.20.0+`) in `:core:network` (and any Android library submodule combining Hilt with `kotlin.serialization` without Compose) so `androidx.core:core` upgrades `hilt-android`'s transitive `androidx.annotation:annotation-experimental` from `1.3.1` to `1.4.1+`, preventing Android Studio's false-positive `@OptIn(markerClass = kotlinx.serialization.InternalSerializationApi.class)` Lint warning on `@Serializable` DTOs without re-adding `@InternalSerializationApi` annotations to Kotlin source files.

## Code Templates & Assets
- [RemoteDataSourceTemplate.md](assets/RemoteDataSourceTemplate.md): Retrofit API interface and remote data source (Hilt DI).
- [RemoteDataSourceTemplateWithoutHiltDI.md](assets/RemoteDataSourceTemplateWithoutHiltDI.md): Standalone Retrofit remote data source with manual `AppContainer`/factory builders (no Hilt; requires `buildFeatures { buildConfig = true }` and `BuildConfig.API_KEY`).
- [NetworkOutboxActionRequestTemplate.md](assets/NetworkOutboxActionRequestTemplate.md): Outbox mutation POST request wire model (`action_id`, `action_kind`, `payload`).
- [NetworkOutboxActionResponseTemplate.md](assets/NetworkOutboxActionResponseTemplate.md): Outbox mutation POST response wire model.
- [NetworkDetailTemplate.md](assets/NetworkDetailTemplate.md): Pattern 2 full-content detail wire model.
- [RetrofitRemoteDataSourceMockWebServerTestTemplate.md](../arch-testing-strategies/assets/RetrofitRemoteDataSourceMockWebServerTestTemplate.md): MockWebServer test template for Retrofit client & interceptor verification.
- [FakeRemoteDataSourceTestTemplate.md](../arch-testing-strategies/assets/FakeRemoteDataSourceTestTemplate.md): Pure Kotlin fake test template for fast repository/usecase unit testing.
- [RetryInterceptorTemplate.md](assets/RetryInterceptorTemplate.md): OkHttp retry interceptor with full jitter backoff.
- [AuthTokenInterceptorTemplate.md](assets/AuthTokenInterceptorTemplate.md): OkHttp Bearer token authentication injector.
- [AuthTokenManagerTemplate.md](assets/AuthTokenManagerTemplate.md): Token manager contract and default in-memory provider.
- [TokenAuthenticatorTemplate.md](assets/TokenAuthenticatorTemplate.md): OkHttp 401 Unauthorized token refresh authenticator.
- [SafeNetworkCallTemplate.md](assets/SafeNetworkCallTemplate.md): Safe network execution wrappers (`safeNetworkCall` for `Response<T>`, `safeRemoteCall` for DTO calls) mapping HTTP/IO failures to `DataError.Network`.
- [NetworkObserverTemplate.md](assets/NetworkObserverTemplate.md): Reactive connectivity stream.

## References
- [Network Reference Documentation](references/documentation.md)
- [Return Zero Deep Dive 04: Networking Resiliency](https://returnzero.dev/study/mobile/design/android-app-template#dd4)

## Trigger Phrases
- "RemoteDataSource", "OkHttp Retrofit", "NetworkObserver"
- "exponential backoff jitter", "safeNetworkCall", "Idempotency-Key"
