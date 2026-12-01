---
name: data-repository
description: Single source of truth repository orchestrating two-tier cache (L1 StateFlow, L2 Room), optimistic mutations, and Paging 3 RemoteMediator.
license: Apache-2.0
metadata:
  author: vrickey123
  last-updated: '2026-09-15'
  keywords:
  - Repository Pattern
  - Two-Tier Cache
  - RemoteMediator
  - Optimistic Updates
  - Clean Architecture
---

# Data: Repository Orchestration & Caching

## Key Concepts

| Class / Concept | Purpose & Responsibility |
| :--- | :--- |
| Single Source of Truth | Sole convergence point coordinating L1 memory, L2 SQLite, and HTTP network sources. |
| Two-Tier Cache | L1 `MutableStateFlow` (<100ms cold start) backed by L2 Room SQLite persistence. |
| Atomic Optimistic Writes | Local mutation + Outbox record queued atomically in a single `db.withTransaction`. |
| `RemoteMediator` | Paging 3 boundary callback synchronizing network cursor pages into Room L2. |
| Three-Model Mappers | Lossless mapping across Network DTOs, Room Entities, and Domain Models. |

## Core Rules & Guardrails
1. **Convergence Exclusivity**: Upper layers only observe cold `Flow<T>`, oblivious to network vs cache origin.
2. **Two-Tier Cache Hierarchy**: Read from L1 in-memory mirror first, hydrate from L2 Room, fetch network in background.
3. **Atomic Outbox Mutations**: Apply local database update and enqueue `OutboxActionEntity` in one atomic transaction.
4. **Opaque Cursor Pagination**: Drive pagination strictly via `RemoteMediator` and Room `PagingSource`.
5. **Pattern 1 Default**: Default to `OfflineFirstFooItemsRepositoryTemplate.md`; use `OfflineFirstFooDetailRepositoryTemplate.md` only when requested.
6. **Repository Exception Modeling**: One-shot and refresh repository methods MUST NOT return `Result<T>`. Instead, wrap HTTP calls, catch infrastructure errors, and throw strongly-typed `DomainException(DomainError)` mapped via `Throwable.toDomainException()`.

## Code Templates & Assets
- [OfflineFirstFooItemsRepositoryTemplate.md](assets/OfflineFirstFooItemsRepositoryTemplate.md): Single source of truth repository interface and implementation.
- [OfflineFirstFooDetailRepositoryTemplate.md](assets/OfflineFirstFooDetailRepositoryTemplate.md): Pattern 2 dedicated detail repository implementation.
- [FooItemMapperTemplate.md](assets/FooItemMapperTemplate.md): Three-Model Layout mappers for items.
- [FooDetailMapperTemplate.md](assets/FooDetailMapperTemplate.md): Three-Model Layout mappers for full-content details.
- [FooItemRemoteMediatorTemplate.md](assets/FooItemRemoteMediatorTemplate.md): Paging 3 Room RemoteMediator with cursor tracking.

## References
- [Repository Error Modeling](references/error_modeling.md)
- [Repository Reference Documentation](references/documentation.md)
- [Return Zero Deep Dive 02: Read Path](https://returnzero.dev/study/mobile/design/android-app-template#dd2)
- [Return Zero Deep Dive 03: Write Path](https://returnzero.dev/study/mobile/design/android-app-template#dd3)

## Trigger Phrases
- "FooItemsRepository", "two-tier cache", "RemoteMediator"
- "optimistic mutation", "Single Source of Truth", "Three-Model Layout"
