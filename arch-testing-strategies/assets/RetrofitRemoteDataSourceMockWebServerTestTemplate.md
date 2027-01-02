```kotlin
package com.example.fooapp.core.network.client

import com.example.fooapp.core.network.util.safeRemoteCall
import com.example.fooapp.core.utils.DataError
import com.example.fooapp.core.utils.Result
import kotlinx.coroutines.test.runTest
import kotlinx.serialization.json.Json
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.mockwebserver.MockResponse
import okhttp3.mockwebserver.MockWebServer
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Before
import org.junit.Test
import retrofit2.Retrofit
import retrofit2.converter.kotlinx.serialization.asConverterFactory

/**
 * Layer 3: MockWebServer Test for RetrofitRemoteDataSource.
 * Uses [MockWebServer] to spin up a local HTTP server on localhost, verifying
 * Retrofit annotations (@GET, @Query, @Header), OkHttp interceptors, and kotlinx.serialization JSON parsing.
 *
 * When to Use: Use when verifying HTTP wire serialization, header injection,
 * status code handling (200, 404, 500), malformed JSON handling via [safeRemoteCall],
 * or OkHttp retry interceptors.
 */
class RetrofitRemoteDataSourceMockWebServerTest {

    private lateinit var mockWebServer: MockWebServer
    private lateinit var remoteDataSource: RetrofitRemoteDataSource

    private val json = Json {
        ignoreUnknownKeys = true
        coerceInputValues = true
    }

    @Before
    fun setUp() {
        mockWebServer = MockWebServer()
        mockWebServer.start()

        val retrofit = Retrofit.Builder()
            .baseUrl(mockWebServer.url("/v1/"))
            .client(OkHttpClient())
            .addConverterFactory(json.asConverterFactory("application/json".toMediaType()))
            .build()

        remoteDataSource = RetrofitRemoteDataSource(retrofit)
    }

    @After
    fun tearDown() {
        mockWebServer.shutdown()
    }

    @Test
    fun getItems_sendsCorrectHttpGetRequest_andParsesJsonResponse() = runTest {
        val mockJsonResponse = """
            {
              "items": [
                {
                  "id": "item-1",
                  "content": "Mock Body Content"
                }
              ],
              "next_cursor": "cursor-2"
            }
        """.trimIndent()

        mockWebServer.enqueue(
            MockResponse()
                .setResponseCode(200)
                .setBody(mockJsonResponse)
        )

        val result = remoteDataSource.getItems(cursor = null, limit = 10)

        val recordedRequest = mockWebServer.takeRequest()
        assertEquals("GET", recordedRequest.method)
        assertEquals("/v1/items?limit=10", recordedRequest.path)
        assertEquals(1, result.items.size)
        assertEquals("item-1", result.items[0].id)
        assertEquals("Mock Body Content", result.items[0].content)
        assertEquals("cursor-2", result.nextCursor)
    }

    @Test
    fun getItems_http404_mapsToNotFoundError() = runTest {
        mockWebServer.enqueue(
            MockResponse()
                .setResponseCode(404)
                .setBody("""{"error":"Not Found"}""")
        )

        val result = safeRemoteCall { remoteDataSource.getItems(cursor = null, limit = 10) }

        assertEquals(Result.Error(DataError.Network.NOT_FOUND), result)
    }

    @Test
    fun getItems_http500_mapsToServerError() = runTest {
        mockWebServer.enqueue(
            MockResponse()
                .setResponseCode(500)
                .setBody("""{"error":"Internal Server Error"}""")
        )

        val result = safeRemoteCall { remoteDataSource.getItems(cursor = null, limit = 10) }

        assertEquals(Result.Error(DataError.Network.SERVER_ERROR), result)
    }

    @Test
    fun getItems_malformedJson_mapsToSerializationError() = runTest {
        mockWebServer.enqueue(
            MockResponse()
                .setResponseCode(200)
                .setBody("{ invalid json")
        )

        val result = safeRemoteCall { remoteDataSource.getItems(cursor = null, limit = 10) }

        assertEquals(Result.Error(DataError.Network.SERIALIZATION), result)
    }

    @Test
    fun performAction_sendsIdempotencyHeaderAndWireBody_andParsesResponse() = runTest {
        val mockJsonResponse = """
            {
              "item": {
                "id": "item-1",
                "content": "Mock Body Content",
                "comments": 1
              }
            }
        """.trimIndent()

        mockWebServer.enqueue(
            MockResponse()
                .setResponseCode(200)
                .setBody(mockJsonResponse)
        )

        val result = remoteDataSource.performAction(
            itemId = "item-1",
            actionId = "action-uuid-1",
            actionKind = "COMMENT",
            payload = "Nice post",
        )

        val recordedRequest = mockWebServer.takeRequest()
        assertEquals("POST", recordedRequest.method)
        assertEquals("/v1/items/item-1/actions", recordedRequest.path)
        assertEquals("action-uuid-1", recordedRequest.getHeader("Idempotency-Key"))
        assertEquals(
            """{"action_id":"action-uuid-1","action_kind":"COMMENT","payload":"Nice post"}""",
            recordedRequest.body.readUtf8(),
        )
        assertEquals("item-1", result.item.id)
        assertEquals(1L, result.item.comments)
    }
}
```
