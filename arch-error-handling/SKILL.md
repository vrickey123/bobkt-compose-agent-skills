---
name: arch-error-handling
description: Return Zero 3-tier error handling ("Errors are normal, not exceptional") converting HTTP/IO failures into typed DomainError states.
license: Apache-2.0
metadata:
  author: vrickey123
  last-updated: '2026-09-15'
  keywords:
  - Error Handling
  - DomainError
  - Result Pattern
  - Exception Mapping
  - Clean Architecture
---

# Architecture: Error Handling & Resilience

## Key Concepts

| Class / Concept | Purpose & Responsibility |
| :--- | :--- |
| Tier 1 (Network) | Transient error retries (5xx, timeouts) with jittered exponential backoff. |
| Tier 2 (Repository) | Permanent client error translation (4xx) into sealed `DomainError` types. |
| Tier 3 (UI) | Contextual presentation: non-blocking `OfflineBanner` or inline `ErrorState`. |
| `DomainError` | Sealed hierarchy (`NotFound`, `Forbidden`, `BadInput`, `Unknown`) preventing crashes. |

## 3-Tier Error Ownership

```mermaid
graph TD
    subgraph Tier1["Tier 1: Network (OkHttp Interceptors)"]
        T1_Err["Transient Errors (5xx, Timeouts)"]
        T1_Action["Retry with Exponential Backoff + Jitter"]
    end

    subgraph Tier2["Tier 2: Repository (runNetworkCatching)"]
        T2_Err["Permanent Client Errors (4xx)"]
        T2_Action["Map to Sealed DomainError (NEVER Retry 4xx)"]
    end

    subgraph Tier3["Tier 3: Presentation (Compose UI)"]
        T3_Net["Offline -> Non-Blocking Offline Banner"]
        T3_Perm["Domain Failure -> Contextual Inline Error State"]
    end

    T1_Err --> T1_Action
    T2_Err --> T2_Action
    T2_Action --> Tier3
```

## Core Rules & Guardrails
1. **Never Retry 4xx**: Retrying 4xx client errors is forbidden; fail fast and map to `DomainError`.
2. **Transient Failures Owned by Network**: 5xx and timeouts are retried transparently at Tier 1 with jitter.
3. **Repository Sealed Translation**: Wrap calls in `runNetworkCatching` to map HTTP codes to `DomainError`.
4. **Non-Blocking UI Outages**: Connectivity drops display `OfflineBanner` without clearing cached items.

## Code Templates & Assets
- [ErrorFlowSequenceDiagram.md](assets/ErrorFlowSequenceDiagram.md): Visual sequence flow of error resolution.
- [HttpStatusToDomainErrorMatrix.md](assets/HttpStatusToDomainErrorMatrix.md): HTTP status code mapping table.

## References
- [Error Handling Reference Documentation](references/documentation.md)
- [Return Zero Deep Dive 04: Errors Are Normal](https://returnzero.dev/study/mobile/design/android-app-template#dd4)

## Trigger Phrases
- "DomainError", "3-tier error handling", "runNetworkCatching"
- "never retry 4xx", "transient network retry", "OfflineBanner error"
