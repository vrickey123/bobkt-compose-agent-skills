---
name: domain-usecase
description: Thin, single-responsibility Kotlin UseCases (interactors) encapsulating business validation and repository orchestration in pure Kotlin (-api).
license: Apache-2.0
metadata:
  author: vrickey123
  last-updated: '2026-09-15'
  keywords:
  - UseCase
  - Interactor
  - Clean Architecture
  - Business Rules
  - Pure Kotlin
---

# Domain: Single-Responsibility UseCases

## Key Concepts

| Class / Concept | Purpose & Responsibility |
| :--- | :--- |
| `operator fun invoke` | Single entry point function making the UseCase callable like a function invocation. |
| `PerformFooActionUseCase` | Interactor validating user input (e.g. blank comment) and delegating mutations. |
| `GetFooItemDetailUseCase` | Pattern 1 composite interactor combining `observeItems()` with detail comments. |
| `GetFooDetailUseCase` | Pattern 2 dedicated interactor observing authoritative full-content detail repository. |

## Core Rules & Guardrails
1. **Zero Android Imports**: The domain layer must remain pure JVM Kotlin (`android.*` is strictly forbidden).
2. **Single Responsibility**: Each UseCase represents exactly one business action via `operator fun invoke`.
3. **No Direct SQLite/DAO Access**: All persistence is mediated through abstract repository interfaces in `-api`.
4. **Thin Orchestration**: Limit logic to parameter validation and repository orchestration; avoid fat logic.
5. **Pattern 1 Default**: Default to `GetFooItemDetailUseCaseTemplate.md`; use `Pattern 2` only when requested.

## Code Templates & Assets
- [PerformFooActionUseCaseTemplate.md](assets/PerformFooActionUseCaseTemplate.md): Optimistic action validation and dispatch.
- [GetFooItemDetailUseCaseTemplate.md](assets/GetFooItemDetailUseCaseTemplate.md): Pattern 1 composite detail stream combiner.
- [GetFooDetailUseCaseTemplate.md](assets/GetFooDetailUseCaseTemplate.md): Pattern 2 dedicated full-content detail interactor.

## References
- [Domain Layer Documentation](references/documentation.md)
- [Return Zero Deep Dive 01: Domain Boundary](https://returnzero.dev/study/mobile/design/android-app-template#dd1)

## Trigger Phrases
- "PerformFooActionUseCase", "GetFooItemDetailUseCase", "operator fun invoke"
- "domain UseCase", "pure Kotlin interactor", "business rule validation"
