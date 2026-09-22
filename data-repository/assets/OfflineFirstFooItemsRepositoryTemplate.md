```kotlin
// =========================================================================
// 1. Domain Interface (:feature:foo-list-api)
// =========================================================================
package com.example.feature.foo_list.api.repository

import com.example.feature.foo_list.api.model.Comment
import com.example.feature.foo_list.api.model.FooActionKind
import com.example.feature.foo_list.api.model.FooItem
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.emptyFlow

interface FooItemsRepository {
    fun observeItems(): Flow<List<FooItem>>
    fun observeItem(itemId: String): Flow<FooItem> = emptyFlow()
    fun observeComments(itemId: String): Flow<List<Comment>> = emptyFlow()
    suspend fun refresh()
    suspend fun performAction(itemId: String, kind: FooActionKind, payload: String? = null)
}
```

```kotlin
// =========================================================================
// 2. Data Implementation (:feature:foo-list-data)
// =========================================================================
package com.example.feature.foo_list.data.repository

import androidx.room.RoomDatabase
import androidx.room.withTransaction
import com.example.core.database.dao.FooItemEntityDao
import com.example.core.database.dao.OutboxActionDao
import com.example.core.database.entity.OutboxActionEntity
import com.example.core.network.datasource.RetrofitRemoteDataSource
import com.example.core.network.util.runNetworkCatching
import com.example.core.outbox.OutboxDispatcher
import com.example.feature.foo_list.api.model.Comment
import com.example.feature.foo_list.api.model.FooActionKind
import com.example.feature.foo_list.api.model.FooItem
import com.example.feature.foo_list.api.repository.FooItemsRepository
import com.example.feature.foo_list.data.mapper.toDomain
import com.example.feature.foo_list.data.mapper.toEntities
import kotlinx.coroutines.CoroutineDispatcher
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.launchIn
import kotlinx.coroutines.flow.onEach
import kotlinx.coroutines.withContext
import java.util.UUID
import javax.inject.Inject

class OfflineFirstFooItemsRepository @Inject constructor(
    private val db: RoomDatabase,
    private val fooItemEntityDao: FooItemEntityDao,
    private val outboxActionDao: OutboxActionDao,
    private val remote: RetrofitRemoteDataSource,
    private val outboxDispatcher: OutboxDispatcher,
    private val dispatcher: CoroutineDispatcher,
    scope: CoroutineScope
) : FooItemsRepository {

    // L1 in-memory StateFlow: hot mirror of L2 Room cache for <100ms cold start
    private val l1 = MutableStateFlow<List<FooItem>>(emptyList())

    init {
        // Room's reactive Flow continuously hydrates the L1 in-memory mirror
        fooItemEntityDao.observeItems()
            .onEach { entities -> l1.value = entities.toDomain() }
            .launchIn(scope)
    }

    override fun observeItems(): Flow<List<FooItem>> = l1

    override suspend fun refresh() = withContext(dispatcher) {
        val page = runNetworkCatching {
            remote.getItems(cursor = null)
        }.getOrThrow()

        // Batch write to L2 Room database; L1 automatically hydrates via observer
        fooItemEntityDao.upsertAll(page.items.toEntities())
    }

    override suspend fun performAction(
        itemId: String,
        kind: FooActionKind,
        payload: String?
    ) = withContext(dispatcher) {
        val actionId = UUID.randomUUID().toString()

        // Atomic Room transaction: mutate local L2 cache & record durable OutboxAction (DD3)
        db.withTransaction {
            applyOptimisticUpdate(itemId, kind, payload)
            outboxActionDao.insert(
                OutboxActionEntity(
                    id = actionId,
                    itemId = itemId,
                    kind = kind.name,
                    payload = payload
                )
            )
        }

        // Best-effort wake WorkManager to drain outbox
        outboxDispatcher.kick()
    }

    private suspend fun applyOptimisticUpdate(
        itemId: String,
        kind: FooActionKind,
        payload: String?
    ) {
        when (kind) {
            FooActionKind.LIKE -> fooItemEntityDao.toggleLike(itemId, liked = true)
            FooActionKind.UNLIKE -> fooItemEntityDao.toggleLike(itemId, liked = false)
            FooActionKind.COMMENT -> {
                // If comment support is added, local comment insertion goes here
            }
        }
    }
}
```
