```kotlin
package com.example.core.network.di

import android.content.Context
import com.example.core.network.interceptor.AuthTokenInterceptor
import com.example.core.network.interceptor.RetryInterceptor
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.android.qualifiers.ApplicationContext
import dagger.hilt.components.SingletonComponent
import okhttp3.Cache
import okhttp3.OkHttpClient
import retrofit2.Retrofit
import java.io.File
import javax.inject.Singleton

private const val BASE = "https://api.example.com/"

@Module
@InstallIn(SingletonComponent::class)
object NetworkHiltModule {

    @Provides
    @Singleton
    fun provideAuthTokenInterceptor(): AuthTokenInterceptor =
        AuthTokenInterceptor { "" }

    @Provides
    @Singleton
    fun provideOkHttpClient(
        @ApplicationContext context: Context,
        authTokenInterceptor: AuthTokenInterceptor,
    ): OkHttpClient {
        val cacheDir = File(context.cacheDir, "https")
        val httpCache = Cache(cacheDir, maxSize = 50L * 1024 * 1024)
        return OkHttpClient.Builder()
            .cache(httpCache)
            .addInterceptor(authTokenInterceptor)
            .addInterceptor(RetryInterceptor(maxAttempts = 3))
            .build()
    }

    @Provides
    @Singleton
    fun provideRetrofit(client: OkHttpClient): Retrofit =
        Retrofit.Builder().baseUrl(BASE).client(client).build()
}
```