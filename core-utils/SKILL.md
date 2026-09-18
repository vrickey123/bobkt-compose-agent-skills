---
name: core-utils
description: Pure Kotlin domain error primitives and zero-allocation coroutine Flow extensions with exception transparency.
license: Apache-2.0
metadata:
  author: vrickey123
  last-updated: '2026-09-15'
  keywords:
  - DomainError
  - Flow Extensions
  - Inline Functions
  - Coroutines
  - Pure Kotlin
---

# Core: Utilities, Error Primitives & Coroutine Extensions

## Key Concepts

| Class / Concept | Purpose & Responsibility |
| :--- | :--- |
| `DomainError` | Sealed hierarchy (`NotFound`, `Forbidden`, `BadInput`, `Unknown`) representing pure business failures. |
| `catchDomainError` | Inline Flow operator safely mapping exceptions to `DomainError` while respecting cancellation. |
| Exception Transparency | Invariant ensuring `CancellationException` is never caught or swallowed by utilities. |
| Zero-Allocation Helpers | `inline` coroutine extension functions preventing closure object allocations. |

## Core Rules & Guardrails
1. **Sealed Error Hierarchy**: Model all domain errors as typed subtypes of `DomainError`.
2. **Never Catch CancellationException**: Always re-throw `CancellationException` to avoid breaking coroutine job cancellation.
3. **Inline Extensions**: High-frequency Flow operators must be `inline` with `crossinline` lambdas.
4. **Pure JVM Kotlin**: Zero platform `android.*` imports in `:core:utils`.

## References
- [Core Utils Documentation](references/documentation.md)
- [Kotlin Coroutines Flow Exception Transparency](https://kotlinlang.org/docs/flow.html#flow-exceptions)

## Trigger Phrases
- "DomainError", "catchDomainError", "exception transparency"
- "inline Flow extension", "CancellationException propagation", ":core:utils"
