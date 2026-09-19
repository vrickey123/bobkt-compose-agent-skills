```kotlin
package com.example.core.utils

/**
 * Sealed type representing permanent network failures mapped from HTTP 400..499 errors[cite: 5].
 * The UI matches on these sealed types to render appropriate state, rather than 
 * relying on raw HTTP codes[cite: 5].
 */
sealed interface DomainError {
    data object NotFound : DomainError
    data object Forbidden : DomainError
    data object BadInput : DomainError
    data class Unknown(val code: Int) : DomainError
}

class DomainException(val error: DomainError) : Exception()
```