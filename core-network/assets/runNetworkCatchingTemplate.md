```kotlin
package com.example.core.network.util

import com.example.core.utils.DomainError
import com.example.core.utils.DomainException
import retrofit2.HttpException

/**
 * Extension function for the Repository layer to map network responses.
 */
inline fun <T> runNetworkCatching(block: () -> T): Result<T> {
    return runCatching {
        block()
    }.recoverCatching { error ->
        when (error) {
            is retrofit2.HttpException -> {
                when (error.code()) {
                    400 -> throw DomainException(DomainError.BadInput)
                    403 -> throw DomainException(DomainError.Forbidden)
                    404 -> throw DomainException(DomainError.NotFound)
                    in 400..499 -> throw DomainException(DomainError.Unknown(error.code()))
                    else -> throw error
                }
            }
            else -> throw error
        }
    }
}
```