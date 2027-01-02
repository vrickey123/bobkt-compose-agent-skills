```kotlin
package com.example.fooapp.core.network.client

import com.example.fooapp.core.network.model.NetworkDetail
import com.example.fooapp.core.network.model.NetworkItem
import com.example.fooapp.core.network.model.NetworkItemsPage
import com.example.fooapp.core.network.model.NetworkOutboxActionRequest
import com.example.fooapp.core.network.model.NetworkOutboxActionResponse
import retrofit2.Retrofit
import retrofit2.http.Body
import retrofit2.http.GET
import retrofit2.http.Header
import retrofit2.http.POST
import retrofit2.http.Path
import retrofit2.http.Query
import javax.inject.Inject
import javax.inject.Singleton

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
 * Relative paths omit a leading `/` so they resolve against the versioned `baseUrl`
 * (e.g., `https://api.example.com/v1/` + `items` -> `https://api.example.com/v1/items`).
 */
private interface RetrofitAppApi {
    @GET("itemCollection")
    suspend fun getDynamicItemCollection(
        @Query("keys") keys: String
    ): Map<String, NetworkItem>

    @GET("items")
    suspend fun getItems(
        @Query("cursor") cursor: String?,
        @Query("limit") limit: Int = 20
    ): NetworkItemsPage

    @GET("items/{itemId}")
    suspend fun getItem(
        @Path("itemId") itemId: String
    ): NetworkItem

    @GET("items/{itemId}/detail")
    suspend fun getDetail(
        @Path("itemId") itemId: String
    ): NetworkDetail

    @POST("items/{itemId}/actions")
    suspend fun performAction(
        @Path("itemId") itemId: String,
        @Header("Idempotency-Key") actionId: String,
        @Body action: NetworkOutboxActionRequest
    ): NetworkOutboxActionResponse
}

/**
 * [Retrofit] backed implementation of the [RemoteDataSource].
 */
@Singleton
class RetrofitRemoteDataSource @Inject constructor(
    retrofit: Retrofit, // Retrofit 3 instance
) : RemoteDataSource {

    private val networkApi = retrofit.create(RetrofitAppApi::class.java)

    override suspend fun getDynamicItemCollection(
        keys: List<String>
    ): Map<String, NetworkItem> =
        networkApi.getDynamicItemCollection(keys.joinToString(","))

    override suspend fun getItems(cursor: String?, limit: Int): NetworkItemsPage =
        networkApi.getItems(cursor, limit)

    override suspend fun getItem(itemId: String): NetworkItem =
        networkApi.getItem(itemId)

    override suspend fun getDetail(itemId: String): NetworkDetail =
        networkApi.getDetail(itemId)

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
}
```
