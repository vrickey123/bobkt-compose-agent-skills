```kotlin
// =========================================================================
// 1. Domain Interface (:feature:foo-detail-api)
// =========================================================================
package com.example.feature.foo_detail.api.repository

import com.example.core.utils.DomainException
import com.example.feature.foo_detail.api.model.FooDetail
import com.example.feature.foo_list.api.model.FooActionKind
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.flow.Flow

/**
 * Authoritative single source of truth repository for full detail content.
 * Adheres to vrickey123 Pattern 2 (Dedicated Detail Model).
 */
interface FooDetailRepository {
    fun observeDetail(itemId: String): Flow<FooDetail?>
    
    @Throws(DomainException::class, CancellationException::class)
    suspend fun refreshDetail(itemId: String): FooDetail
    
    @Throws(DomainException::class, CancellationException::class)
    suspend fun performAction(itemId: String, kind: FooActionKind, payload: String? = null)
}
```

```kotlin
// =========================================================================
// 2. Data Implementation (:feature:foo-detail-data)
// =========================================================================
package com.example.feature.foo_detail.data.repository

import androidx.room.RoomDatabase
import androidx.room.withTransaction
import com.example.core.database.dao.FooDetailEntityDao
import com.example.core.database.dao.OutboxActionDao
import com.example.core.database.entity.OutboxActionEntity
import com.example.core.network.client.RetrofitRemoteDataSource
import com.example.core.outbox.OutboxDispatcher
import com.example.core.utils.DomainException
import com.example.core.utils.toDomainException
import com.example.feature.foo_detail.api.model.FooDetail
import com.example.feature.foo_detail.api.repository.FooDetailRepository
import com.example.feature.foo_detail.data.mapper.toDomain
import com.example.feature.foo_detail.data.mapper.toEntity
import com.example.feature.foo_list.api.model.FooActionKind
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.CoroutineDispatcher
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.flowOn
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.onEach
import kotlinx.coroutines.withContext
import java.util.UUID
import javax.inject.Inject

class OfflineFirstFooDetailRepository @Inject constructor(
    private val db: RoomDatabase,
    private val fooDetailEntityDao: FooDetailEntityDao,
    private val outboxActionDao: OutboxActionDao,
    private val remote: RetrofitRemoteDataSource,
    private val outboxDispatcher: OutboxDispatcher,
    private val dispatcher: CoroutineDispatcher,
    scope: CoroutineScope
) : FooDetailRepository {

    // L1 in-memory cache mirror keyed by itemId (<100ms cold read)
    private val l1Cache = MutableStateFlow<Map<String, FooDetail>>(emptyMap())

    override fun observeDetail(itemId: String): Flow<FooDetail?> =
        fooDetailEntityDao.observeDetail(itemId)
            .map { entity -> entity?.toDomain() }
            .onEach { detail ->
                if (detail != null) {
                    l1Cache.value = l1Cache.value + (itemId to detail)
                }
            }
            .flowOn(dispatcher)

    @Throws(DomainException::class, CancellationException::class)
    override suspend fun refreshDetail(itemId: String): FooDetail = withContext(dispatcher) {
        try {
            val networkDetail = remote.getDetail(itemId)
            val entity = networkDetail.toEntity()
            fooDetailEntityDao.upsert(entity)
            entity.toDomain()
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
            val actionEntity = OutboxActionEntity(
                id = actionId,
                itemId = itemId,
                kind = kind.name,
                payload = payload,
                state = "PENDING",
                createdAt = System.currentTimeMillis()
            )

            db.withTransaction {
                when (kind) {
                    FooActionKind.LIKE -> fooDetailEntityDao.toggleLike(itemId = itemId, liked = true, delta = 1L)
                    FooActionKind.UNLIKE -> fooDetailEntityDao.toggleLike(itemId = itemId, liked = false, delta = -1L)
                    else -> { /* non-toggle mutations */ }
                }
                outboxActionDao.insert(actionEntity)
            }

            outboxDispatcher.kick()
        } catch (ce: CancellationException) {
            throw ce
        } catch (t: Throwable) {
            throw t.toDomainException()
        }
    }
}
```
