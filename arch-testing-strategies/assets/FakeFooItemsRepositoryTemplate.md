```kotlin
package com.example.feature.foo_list.api.repository.fake

import com.example.feature.foo_list.api.model.Comment
import com.example.feature.foo_list.api.model.FooActionKind
import com.example.feature.foo_list.api.model.FooItem
import com.example.feature.foo_list.api.repository.FooItemsRepository
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.filterNotNull

/**
 * Layer 1 & 2: Working In-Memory Test Double (Meszaros Taxonomy).
 *
 * Why Fake over MockK/Mockito?
 * - Return Zero Rule: Repositories and Data Sources emit reactive Streams ([Flow] / [StateFlow]).
 * - Mock stubs cannot faithfully replicate hot StateFlow replay caches, emission timing, or backpressure.
 * - Working in-memory fakes backed by [MutableStateFlow] allow test authors to simulate realistic
 *   cache invalidations, mutations, and race conditions without brittle re-stubbing.
 */
class FakeFooItemsRepository : FooItemsRepository {

    private val itemsFlow = MutableStateFlow<List<FooItem>>(emptyList())
    private val itemFlows = mutableMapOf<String, MutableStateFlow<FooItem?>>()
    private val commentsFlows = mutableMapOf<String, MutableStateFlow<List<Comment>>>()

    var refreshError: Throwable? = null
    var refreshCallCount: Int = 0
        private set

    val performedActions = mutableListOf<Triple<String, FooActionKind, String?>>()

    // -------------------------------------------------------------------------
    // FooItemsRepository Interface Implementation
    // -------------------------------------------------------------------------

    override fun observeItems(): Flow<List<FooItem>> = itemsFlow.asStateFlow()

    override fun observeItem(itemId: String): Flow<FooItem> {
        return itemFlows.getOrPut(itemId) { MutableStateFlow(null) }
            .asStateFlow()
            .filterNotNull()
    }

    override fun observeComments(itemId: String): Flow<List<Comment>> {
        return commentsFlows.getOrPut(itemId) { MutableStateFlow(emptyList()) }
            .asStateFlow()
    }

    override suspend fun refresh() {
        refreshCallCount++
        refreshError?.let { throw it }
    }

    override suspend fun performAction(
        itemId: String,
        kind: FooActionKind,
        payload: String?
    ) {
        performedActions.add(Triple(itemId, kind, payload))

        // Optimistically update in-memory items if LIKE action
        if (kind == FooActionKind.LIKE) {
            val currentList = itemsFlow.value
            val updatedList = currentList.map { item ->
                if (item.id == itemId) {
                    val wasLiked = item.actions.liked
                    item.copy(
                        actions = item.actions.copy(liked = !wasLiked),
                        counters = item.counters.copy(
                            likes = if (wasLiked) item.counters.likes - 1 else item.counters.likes + 1
                        )
                    )
                } else {
                    item
                }
            }
            itemsFlow.value = updatedList
        }
    }

    // -------------------------------------------------------------------------
    // Test Control Helpers
    // -------------------------------------------------------------------------

    fun emitItems(items: List<FooItem>) {
        itemsFlow.value = items
    }

    fun emitItem(item: FooItem) {
        itemFlows.getOrPut(item.id) { MutableStateFlow(item) }.value = item
    }

    fun emitComments(itemId: String, comments: List<Comment>) {
        commentsFlows.getOrPut(itemId) { MutableStateFlow(comments) }.value = comments
    }

    fun clear() {
        itemsFlow.value = emptyList()
        itemFlows.clear()
        commentsFlows.clear()
        performedActions.clear()
        refreshError = null
        refreshCallCount = 0
    }
}
```
