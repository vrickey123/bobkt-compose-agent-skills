```kotlin
package com.example.core.utils

import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.catch

/**
 * Intercepts Flow exceptions and maps them to a safe [DomainError].
 * 
 * Uses `inline` and `crossinline` to prevent allocating a new object 
 * for the lambda expression at runtime, keeping the hot flow highly performant.
 */
inline fun <T> Flow<T>.catchDomainError(
    crossinline action: suspend (DomainError) -> Unit
): Flow<T> = catch { exception ->
    val mappedError = when (exception) {
        is DomainException -> exception.error
        else -> DomainError.Unknown(500)
    }

    // Pass the safely parsed error back to the ViewModel
    action(mappedError)
}
```