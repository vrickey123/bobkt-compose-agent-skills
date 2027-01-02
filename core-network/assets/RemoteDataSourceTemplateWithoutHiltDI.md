```kotlin
package com.example.fooapp.core.network.client

import com.example.fooapp.core.network.BuildConfig // or com.example.fooapp.BuildConfig in a single-module :app
import com.example.fooapp.core.network.interceptor.RetryInterceptor
import com.example.fooapp.core.network.model.NetworkDetail
import com.example.fooapp.core.network.model.NetworkItem
import com.example.fooapp.core.network.model.NetworkItemsPage
import com.example.fooapp.core.network.model.NetworkOutboxActionRequest
import com.example.fooapp.core.network.model.NetworkOutboxActionResponse
import kotlinx.serialization.json.Json
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import retrofit2.Retrofit
import retrofit2.converter.kotlinx.serialization.asConverterFactory
import retrofit2.http.Body
import retrofit2.http.GET
import retrofit2.http.Header
import retrofit2.http.POST
import retrofit2.http.Path
import retrofit2.http.Query

/**
 * Public interface for cross-feature network calls.
 */
interface RemoteDataSource {
    suspend fun getDynamicItemCollection(keys: List<String>): Map<String, NetworkItem>

    suspend fun getItems(cursor: String? = null, limit: Int = 20): NetworkItemsPage

    suspend fun getItem(itemId: String): NetworkItem

    suspend fun getDetail(itemId: String): NetworkDetail

    suspend fun performAction(
        itemId: String,
        actionId: String,
        actionKind: String,
        payload: String? = null,
    ): NetworkOutboxActionResponse
}

/**
 * Relative paths omit a leading `/` so they resolve against the versioned [RetrofitRemoteDataSource.BASE_URL_V1]
 * (e.g., `https://api.example.com/v1/` + `items` -> `https://api.example.com/v1/items`).
 */
private interface RetrofitExampleApi {
    @GET("itemCollection")
    suspend fun getDynamicItemCollection(
        @Query("keys") keys: String,
    ): Map<String, NetworkItem>

    @GET("items")
    suspend fun getItems(
        @Query("cursor") cursor: String?,
        @Query("limit") limit: Int = 20,
    ): NetworkItemsPage

    @GET("items/{itemId}")
    suspend fun getItem(
        @Path("itemId") itemId: String,
    ): NetworkItem

    @GET("items/{itemId}/detail")
    suspend fun getDetail(
        @Path("itemId") itemId: String,
    ): NetworkDetail

    @POST("items/{itemId}/actions")
    suspend fun performAction(
        @Path("itemId") itemId: String,
        @Header("Idempotency-Key") actionId: String,
        @Body action: NetworkOutboxActionRequest,
    ): NetworkOutboxActionResponse
}

/**
 * [Retrofit] backed implementation of [RemoteDataSource] for manual DI (`AppContainer`) without Hilt.
 */
class RetrofitRemoteDataSource(
    retrofit: Retrofit, // Retrofit 3 instance
) : RemoteDataSource {
    private val networkApi = retrofit.create(RetrofitExampleApi::class.java)

    override suspend fun getDynamicItemCollection(
        keys: List<String>,
    ): Map<String, NetworkItem> =
        networkApi.getDynamicItemCollection(keys = keys.joinToString(","))

    override suspend fun getItems(cursor: String?, limit: Int): NetworkItemsPage =
        networkApi.getItems(cursor = cursor, limit = limit)

    override suspend fun getItem(itemId: String): NetworkItem =
        networkApi.getItem(itemId = itemId)

    override suspend fun getDetail(itemId: String): NetworkDetail =
        networkApi.getDetail(itemId = itemId)

    override suspend fun performAction(
        itemId: String,
        actionId: String,
        actionKind: String,
        payload: String?,
    ): NetworkOutboxActionResponse =
        networkApi.performAction(
            itemId = itemId,
            actionId = actionId,
            action = NetworkOutboxActionRequest(
                actionId = actionId,
                actionKind = actionKind,
                payload = payload,
            ),
        )

    companion object {
        // Must end with `/` so relative Retrofit paths preserve the `v1/` version segment.
        const val BASE_URL_V1 = "https://api.example.com/v1/"

        private val defaultJson = Json {
            ignoreUnknownKeys = true
            coerceInputValues = true
        }

        // Optional app-root shortcut if you do not create an AppContainer.
        // Prefer holding a single instance in AppContainer and injecting RemoteDataSource via constructors.
        val default: RemoteDataSource by lazy { build() }

        /**
         * Builds a [RetrofitRemoteDataSource]. Pass a shared [OkHttpClient] from your `AppContainer`
         * so API calls and Coil image loaders reuse one connection and thread pool.
         */
        fun build(
            baseUrl: String = BASE_URL_V1,
            okHttpClient: OkHttpClient = buildOkHttpClient(),
            networkJson: Json = defaultJson,
        ): RetrofitRemoteDataSource {
            val retrofit = Retrofit.Builder()
                .baseUrl(baseUrl)
                .client(okHttpClient)
                .addConverterFactory(
                    networkJson.asConverterFactory("application/json".toMediaType()),
                )
                .build()

            return RetrofitRemoteDataSource(retrofit)
        }

        /**
         * Creates an [OkHttpClient] with optional auth header injection and exponential backoff retries.
         * Hold a single instance in your `AppContainer` (equivalent to `@Singleton` in Hilt) and
         * optionally attach an `okhttp3.Cache` when an application `Context` is available.
         *
         * Requires `buildFeatures { buildConfig = true }` and
         * `buildConfigField("String", "API_KEY", ...)` in the module's `build.gradle.kts`.
         */
        fun buildOkHttpClient(
            apiKey: String? = BuildConfig.API_KEY,
        ): OkHttpClient {
            return OkHttpClient.Builder()
                .addInterceptor { chain ->
                    val request = chain.request()

                    if (apiKey.isNullOrBlank()) {
                        return@addInterceptor chain.proceed(request)
                    }

                    val authenticatedRequest = request.newBuilder()
                        .header("Authorization", "Bearer $apiKey") // or .header("X-API-Key", apiKey)
                        .build()

                    chain.proceed(authenticatedRequest)
                }
                .addInterceptor(RetryInterceptor(maxAttempts = 3))
                .build()
        }
    }
}
```
