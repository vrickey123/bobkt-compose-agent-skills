```kotlin
@Module
@InstallIn(SingletonComponent::class)
object NetworkHiltModule {
    @Provides @Singleton
    fun provideOkHttpClient(
        authTokenInterceptor: AuthTokenInterceptor,
    ): OkHttpClient {
        val cacheDir = File(context.cacheDir, "https")
        val httpCache = Cache(cacheDir, maxSize = 50L * 1024 * 1024)
        return OkHttpClient.Builder()
            .addInterceptor(authTokenInterceptor)
            .addInterceptor(RetryInterceptor(maxAttempts = 3))
            .build()
    }

    @Provides @Singleton
    fun provideRetrofit(client: OkHttpClient): Retrofit =
        Retrofit.Builder().baseUrl(BASE).client(client).build()
}
```