```kotlin
// =========================================================================
// 1. Domain Interface (:feature:foo-list-api)
// =========================================================================
package com.example.feature.foo_list.api.repository

import com.example.core.utils.DomainException
import com.example.feature.foo_list.api.model.Comment
import com.example.feature.foo_list.api.model.FooActionKind
import com.example.feature.foo_list.api.model.FooItem
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.emptyFlow

interface FooItemsRepository {
    fun observeItems(): Flow<List<FooItem>>
    fun observeItem(itemId: String): Flow<FooItem> = emptyFlow()
    fun observeComments(itemId: String): Flow<List<Comment>> = emptyFlow()
    
    @Throws(DomainException::class, CancellationException::class)
    suspend fun refresh(): List<FooItem>
    
    @Throws(DomainException::class, CancellationException::class)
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
import com.example.core.network.client.RetrofitRemoteDataSource
import com.example.core.outbox.OutboxDispatcher
import com.example.core.utils.DomainException
import com.example.core.utils.toDomainException
import com.example.feature.foo_list.api.model.Comment
import com.example.feature.foo_list.api.model.FooActionKind
import com.example.feature.foo_list.api.model.FooItem
import com.example.feature.foo_list.api.repository.FooItemsRepository
import com.example.feature.foo_list.data.mapper.toDomain
import com.example.feature.foo_list.data.mapper.toEntities
import kotlinx.coroutines.CancellationException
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

    @Throws(DomainException::class, CancellationException::class)
    override suspend fun refresh(): List<FooItem> = withContext(dispatcher) {
        try {
            val page = remote.getItems(cursor = null)
            // Batch write to L2 Room database; L1 automatically hydrates via observer
            fooItemEntityDao.upsertAll(page.items.toEntities())
            page.items.toDomain()
        } catch (ce: CancellationException) {
            throw ce
        } catch (t: Throwable) {
            throw t.toDomainException()
        }
    }

    @Throws(DomainException::class, CancellationException::class)
    override suspend fun performAction(
        itemId: String,
        kind: FooActionKind,
        payload: String?
    ): Unit = withContext(dispatcher) {
        try {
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
        } catch (ce: CancellationException) {
            throw ce
        } catch (t: Throwable) {
            throw t.toDomainException()
        }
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
