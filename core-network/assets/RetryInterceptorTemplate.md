```kotlin
package com.example.fooapp.core.network.interceptor

import okhttp3.Interceptor
import okhttp3.Request
import okhttp3.Response
import java.io.IOException
import kotlin.math.pow

/**
 * Retries transient 5xx responses and [IOException]s with capped exponential backoff and jitter.
 * Never retries 4xx client errors or non-idempotent requests without an `Idempotency-Key`.
 */
class RetryInterceptor(
    private val maxAttempts: Int = 3,
    private val baseBackoffMs: Long = 1_000L,
    private val maxBackoffMs: Long = 10_000L
) : Interceptor {

    /**
     * Executes the request, retrying idempotent requests on 5xx responses or [IOException]
     * such as a SocketTimeoutException that occurs when the device loses Wi-Fi mid-request
     * or the server fails to respond before the timeout.
     */
    override fun intercept(chain: Interceptor.Chain): Response {
        val request = chain.request()
        // Return early on non-idempotent requests; the request decides retry safety, not the response.
        if (!request.isRetryable()) return chain.proceed(request)

        var attempt = 0
        while (true) {
            attempt++
            try {
                val response = chain.proceed(request)
                when (response.code) {
                    in 500..599 -> {
                        if (attempt >= maxAttempts) return response
                        response.close()
                    }
                    else -> return response // 2xx, 3xx, and 4xx (never retry 4xx)
                }
            } catch (e: IOException) {
                if (attempt >= maxAttempts) throw e
            }
            Thread.sleep(backoffMs(attempt))
        }
    }

    /** Computes capped exponential backoff with jitter: min(max, base * 2^(attempt - 1)) + rand(0..base). */
    private fun backoffMs(attempt: Int): Long {
        // Double base delay per attempt (1x, 2x, 4x...) and cap at maxBackoffMs.
        val exp = minOf(maxBackoffMs, (baseBackoffMs * 2.0.pow(attempt - 1)).toLong())
        // Add uniform jitter in [0, baseBackoffMs] to prevent synchronized retry storms.
        return exp + (0L..baseBackoffMs).random()
    }

    /** Returns true for idempotent HTTP methods or POST requests carrying an `Idempotency-Key` header. */
    private fun Request.isRetryable(): Boolean = when {
        method in IDEMPOTENT_METHODS -> true
        method == "POST" && header("Idempotency-Key") != null -> true
        else -> false
    }

    companion object {
        private val IDEMPOTENT_METHODS = setOf("GET", "HEAD", "PUT", "DELETE")
    }
}
```
