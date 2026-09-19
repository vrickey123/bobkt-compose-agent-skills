```kotlin
package com.example.core.network.datasource

import com.example.core.network.model.NetworkDetail
import com.example.core.network.model.NetworkItem
import com.example.core.network.model.NetworkItemsPage
import com.example.core.network.model.NetworkOutboxActionRequest
import com.example.core.network.model.NetworkOutboxActionResponse
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json
import okhttp3.Call
import okhttp3.MediaType.Companion.toMediaType
import retrofit2.Retrofit
import retrofit2.converter.kotlinx.serialization.asConverterFactory
import retrofit2.http.Body
import retrofit2.http.GET
import retrofit2.http.Header
import retrofit2.http.Headers
import retrofit2.http.POST
import retrofit2.http.Path
import retrofit2.http.Query
import javax.inject.Inject
import javax.inject.Singleton

/**
 * Public interface for cross-feature network calls.
 */
interface RemoteDataSource {
    suspend fun getItems(cursor: String? = null, limit: Int = 20): NetworkItemsPage
    
    suspend fun getItemDetail(itemId: String): NetworkItem

    suspend fun getDetail(itemId: String): NetworkDetail
    
    suspend fun performAction(
        itemId: String, 
        actionId: String, 
        action: NetworkOutboxActionRequest
    ): NetworkOutboxActionResponse
}

private interface RetrofitAppApi {
    @GET("v1/items")
    suspend fun getItems(
        @Query("cursor") cursor: String?,
        @Query("limit") limit: Int = 20
    ): NetworkItemsPage

    @GET("v1/items/{itemId}")
    suspend fun getItemDetail(
        @Path("itemId") itemId: String
    ): NetworkItem

    @GET("v1/items/{itemId}/detail")
    suspend fun getDetail(
        @Path("itemId") itemId: String
    ): NetworkDetail

    @POST("v1/items/{itemId}/actions")
    suspend fun performAction(
        @Path("itemId") itemId: String,
        @Header("Idempotency-Key") actionId: String,
        @Body action: NetworkOutboxActionRequest
    ): NetworkOutboxActionResponse
}

@Serializable
data class NetworkItem(
    val id: String,
    val authorId: String,
    val createdAt: Instant,
    val content: ItemContent,
    val counters: Counters,
    val myActions: MyActions,
)

@Serializable
data class NetworkItemsPage(
    val items: List<NetworkItem>,
    val nextCursor: String?
)

@Serializable
data class NetworkOutboxActionRequest(
    val actionId: String,
    val kind: ActionKind,
    val payload: String? = null
)

@Serializable
data class NetworkOutboxActionResponse(
    val item: NetworkItem
)

/**
 * [Retrofit] backed implementation of the [RemoteDataSource].
 */
@Singleton
internal class RetrofitAppClient @Inject constructor(
    networkJson: Json,
    okhttpCallFactory: Lazy<Call.Factory>,
) : RemoteDataSource {

    private val networkApi = Retrofit.Builder()
        .baseUrl(BuildConfig.BACKEND_URL)
        .callFactory { okhttpCallFactory.get().newCall(it) }
        .addConverterFactory(
            networkJson.asConverterFactory("application/json".toMediaType()),
        )
        .build()
        .create(RetrofitAppApi::class.java)

    override suspend fun getItems(cursor: String?, limit: Int): NetworkItemsPage =
        networkApi.getItems(cursor = cursor, limit = limit)

    override suspend fun getItemDetail(itemId: String): NetworkItem =
        networkApi.getItemDetail(itemId = itemId)

    override suspend fun getDetail(itemId: String): NetworkDetail =
        networkApi.getDetail(itemId = itemId)

    override suspend fun performAction(
        itemId: String,
        actionId: String,
        action: NetworkOutboxActionRequest
    ): NetworkOutboxActionResponse =
        networkApi.performAction(
            itemId = itemId,
            actionId = actionId,
            action = action
        )
}
```