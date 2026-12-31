```kotlin
package com.example.fooapp.core.network.interceptor

import com.example.fooapp.core.network.auth.AuthTokenManager
import okhttp3.Interceptor
import okhttp3.Response
import javax.inject.Inject
import javax.inject.Singleton

@Singleton
class AuthTokenInterceptor(
    private val tokenProvider: () -> String?
) : Interceptor {

    @Inject
    constructor(authTokenManager: AuthTokenManager) : this({ authTokenManager.getToken() })

    override fun intercept(chain: Interceptor.Chain): Response {
        val request = chain.request()
        val token = tokenProvider()

        if (token.isNullOrBlank()) {
            return chain.proceed(request)
        }

        val authenticatedRequest = request.newBuilder()
            .header("Authorization", "Bearer $token")
            .build()

        return chain.proceed(authenticatedRequest)
    }
}
```
