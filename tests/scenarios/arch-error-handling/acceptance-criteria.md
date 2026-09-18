# Arch Error Handling Acceptance Criteria

**Domain**: `arch-error-handling`
**Purpose**: Skill testing acceptance criteria for typed error boundaries, sealed result representations, and graceful degradation.

---

## 1. Correct Import Patterns

### 1.1 Result & Error Hierarchy Imports
#### ✅ CORRECT: Functional Result & Sealed Boundaries
```kotlin
package com.example.core.result

import kotlinx.coroutines.CancellationException
```

### 1.2 Anti-Patterns (ERRORS)
#### ❌ INCORRECT: Catching and Swallowing CancellationException
```kotlin
// WRONG - Catching general Exception without rethrowing CancellationException breaks coroutines
catch (e: Exception) {
    // silently swallowed
}
```

---

## 2. Construction & Initialization Patterns

### 2.1 ✅ CORRECT: Sealed Result Hierarchy
```kotlin
sealed interface AppResult<out T> {
    data class Success<T>(val data: T) : AppResult<T>
    data class Error(val error: AppError) : AppResult<Nothing>
    data object Loading : AppResult<Nothing>
}
```

### 2.2 ❌ INCORRECT: Raw Unchecked Exceptions Leaked Across Layers
```kotlin
// WRONG - Throwing raw RuntimeException across layer boundaries
fun execute(): T = throw RuntimeException("Network down")
```

---

## 3. Code Generation & Idiomatic Usage Patterns

### 3.1 ✅ CORRECT: Safe API Call with Cancellation Rethrow
```kotlin
suspend fun <T> safeApiCall(block: suspend () -> T): AppResult<T> {
    return try {
        AppResult.Success(block())
    } catch (e: CancellationException) {
        throw e
    } catch (e: Exception) {
        AppResult.Error(AppError.fromThrowable(e))
    }
}
```

### 3.2 ❌ INCORRECT: Empty Catch Block
```kotlin
// WRONG - Swallowing errors silently
try {
    block()
} catch (e: Exception) {
}
```
