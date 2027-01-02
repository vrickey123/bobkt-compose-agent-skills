```kotlin
package com.example.fooapp.core.network.client

import com.example.fooapp.core.network.model.NetworkDetail
import com.example.fooapp.core.network.model.NetworkItem
import com.example.fooapp.core.network.model.NetworkItemsPage
import com.example.fooapp.core.network.model.NetworkOutboxActionResponse
import kotlinx.coroutines.test.runTest
import org.junit.Assert.assertEquals
import org.junit.Test
import java.io.IOException

/**
 * Layer 3: Pure Kotlin Fake RemoteDataSource Test Double.
 * Implements [RemoteDataSource] in pure Kotlin without spinning up an HTTP server.
 *
 * When to Use: Use for fast (<10ms) zero-overhead unit testing of Repositories and UseCases on the host JVM.
 */
class FakeRemoteDataSourceTest {

    private val fakeRemoteDataSource = FakeRemoteDataSource()

    @Test
    fun getItems_returnsFakeItemsPage() = runTest {
        fakeRemoteDataSource.itemsToReturn = listOf(
            NetworkItem(id = "item-1", content = "Mock Body Content")
        )

        val page = fakeRemoteDataSource.getItems()

        assertEquals(1, page.items.size)
        assertEquals("item-1", page.items[0].id)
    }

    @Test
    fun performAction_recordsCallAndReturnsUpdatedItem() = runTest {
        fakeRemoteDataSource.itemsToReturn = listOf(
            NetworkItem(id = "item-1", content = "Mock Body Content")
        )

        val response = fakeRemoteDataSource.performAction(
            itemId = "item-1",
            actionId = "action-1",
            actionKind = "LIKE",
            payload = null,
        )

        assertEquals("item-1", response.item.id)
        assertEquals(listOf("action-1"), fakeRemoteDataSource.performedActionIds)
    }

    private class FakeRemoteDataSource : RemoteDataSource {
        var itemsToReturn: List<NetworkItem> = emptyList()
        var shouldThrowError = false
        val performedActionIds = mutableListOf<String>()

        override suspend fun getDynamicItemCollection(keys: List<String>): Map<String, NetworkItem> {
            if (shouldThrowError) throw IOException("Simulated network outage")
            return itemsToReturn.filter { it.id in keys }.associateBy { it.id }
        }

        override suspend fun getItems(cursor: String?, limit: Int): NetworkItemsPage {
            if (shouldThrowError) throw IOException("Simulated network outage")
            return NetworkItemsPage(items = itemsToReturn)
        }

        override suspend fun getItem(itemId: String): NetworkItem {
            if (shouldThrowError) throw IOException("Simulated network outage")
            return itemsToReturn.first { it.id == itemId }
        }

        override suspend fun getDetail(itemId: String): NetworkDetail {
            throw UnsupportedOperationException()
        }

        override suspend fun performAction(
            itemId: String,
            actionId: String,
            actionKind: String,
            payload: String?,
        ): NetworkOutboxActionResponse {
            if (shouldThrowError) throw IOException("Simulated network outage")
            performedActionIds.add(actionId)
            return NetworkOutboxActionResponse(item = itemsToReturn.first { it.id == itemId })
        }
    }
}
```
