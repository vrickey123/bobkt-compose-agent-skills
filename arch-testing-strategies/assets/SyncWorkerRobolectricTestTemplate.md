```kotlin
package com.example.fooapp.core.outbox.worker

import android.content.Context
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.work.ListenableWorker
import androidx.work.WorkerFactory
import androidx.work.WorkerParameters
import androidx.work.testing.TestListenableWorkerBuilder
import com.example.fooapp.core.database.dao.OutboxActionDao
import com.example.fooapp.core.database.entity.OutboxActionEntity
import com.example.fooapp.core.network.client.RemoteDataSource
import com.example.fooapp.core.network.model.NetworkDetail
import com.example.fooapp.core.network.model.NetworkItem
import com.example.fooapp.core.network.model.NetworkItemsPage
import com.example.fooapp.core.network.model.NetworkOutboxActionResponse
import com.example.fooapp.core.outbox.SyncWorker
import kotlinx.coroutines.test.runTest
import kotlinx.serialization.SerializationException
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.annotation.Config
import java.io.IOException

/**
 * Layer 3: Robolectric WorkManager Test for `@HiltWorker` [SyncWorker].
 *
 * Invariants:
 * - Execution Environment: Shadowed Android JVM (`src/test` via Robolectric).
 * - Execution Time: 50–150ms per test method.
 * - Test Harness: Uses [TestListenableWorkerBuilder] from `androidx.work:work-testing`.
 * - Shift-Left Discipline: Validates asynchronous background outbox synchronization,
 *   retry policies, and database draining without booting an Android emulator.
 */
@RunWith(AndroidJUnit4::class)
@Config(manifest = Config.NONE)
class SyncWorkerRobolectricTest {

    private lateinit var context: Context
    private lateinit var fakeDao: FakeOutboxActionDao
    private lateinit var fakeApi: FakeRemoteDataSource

    @Before
    fun setUp() {
        context = ApplicationProvider.getApplicationContext<Context>()
        fakeDao = FakeOutboxActionDao()
        fakeApi = FakeRemoteDataSource()
    }

    @Test
    fun doWork_whenOutboxEmpty_returnsSuccessImmediately() = runTest {
        val worker = TestListenableWorkerBuilder<SyncWorker>(context)
            .setWorkerFactory(TestWorkerFactory(fakeDao, fakeApi))
            .build()

        val result = worker.doWork()

        assertEquals(ListenableWorker.Result.success(), result)
        assertTrue(fakeApi.performedActionIds.isEmpty())
    }

    @Test
    fun doWork_whenSyncSucceeds_drainsOutboxInFifoOrderAndReturnsSuccess() = runTest {
        // Enqueue 2 pending offline actions in fake DAO
        fakeDao.entities.add(
            OutboxActionEntity(
                id = "op-1",
                itemId = "item-1",
                actionKind = "LIKE",
                payload = null,
                createdAt = 100L,
            )
        )
        fakeDao.entities.add(
            OutboxActionEntity(
                id = "op-2",
                itemId = "item-1",
                actionKind = "COMMENT",
                payload = "Nice post",
                createdAt = 200L,
            )
        )

        val worker = TestListenableWorkerBuilder<SyncWorker>(context)
            .setWorkerFactory(TestWorkerFactory(fakeDao, fakeApi))
            .build()

        val result = worker.doWork()

        assertEquals(ListenableWorker.Result.success(), result)
        assertTrue(fakeDao.entities.isEmpty())
        assertEquals(listOf("op-1", "op-2"), fakeApi.performedActionIds)
    }

    @Test
    fun doWork_whenNetworkThrowsIOException_returnsRetryWithoutDrainingOutbox() = runTest {
        fakeDao.entities.add(
            OutboxActionEntity(
                id = "op-1",
                itemId = "item-1",
                actionKind = "LIKE",
                payload = null,
            )
        )
        fakeApi.shouldThrowNetworkError = true

        val worker = TestListenableWorkerBuilder<SyncWorker>(context)
            .setWorkerFactory(TestWorkerFactory(fakeDao, fakeApi))
            .build()

        val result = worker.doWork()

        assertEquals(ListenableWorker.Result.retry(), result)
        // Outbox entity remains queued for next scheduled sync retry
        assertEquals(1, fakeDao.entities.size)
        assertEquals("PENDING", fakeDao.entities.single().state)
    }

    @Test
    fun doWork_whenPermanentClientErrorOccurs_marksFailedAndReturnsSuccess() = runTest {
        fakeDao.entities.add(
            OutboxActionEntity(
                id = "op-bad",
                itemId = "item-1",
                actionKind = "COMMENT",
                payload = "",
            )
        )
        fakeApi.shouldThrowPermanentError = true

        val worker = TestListenableWorkerBuilder<SyncWorker>(context)
            .setWorkerFactory(TestWorkerFactory(fakeDao, fakeApi))
            .build()

        val result = worker.doWork()

        assertEquals(ListenableWorker.Result.success(), result)
        assertEquals(0, fakeDao.count())
        assertEquals("FAILED", fakeDao.entities.single().state)
    }

    // -------------------------------------------------------------------------
    // Test Doubles for DAO and Network
    // -------------------------------------------------------------------------
    private class FakeOutboxActionDao : OutboxActionDao {
        val entities = mutableListOf<OutboxActionEntity>()

        override suspend fun all(): List<OutboxActionEntity> =
            entities.filter { it.state == "PENDING" }.sortedBy { it.createdAt }

        override suspend fun deleteByOpIds(opIds: List<String>) {
            entities.removeAll { it.id in opIds }
        }

        override suspend fun markFailed(opId: String) {
            val idx = entities.indexOfFirst { it.id == opId }
            if (idx >= 0) {
                entities[idx] = entities[idx].copy(state = "FAILED")
            }
        }

        override suspend fun count(): Int = entities.count { it.state == "PENDING" }

        override suspend fun insert(action: OutboxActionEntity) {
            entities.removeAll { it.id == action.id }
            entities.add(action)
        }
    }

    private class FakeRemoteDataSource : RemoteDataSource {
        var shouldThrowNetworkError: Boolean = false
        var shouldThrowPermanentError: Boolean = false
        val performedActionIds = mutableListOf<String>()

        override suspend fun getDynamicItemCollection(keys: List<String>): Map<String, NetworkItem> {
            throw UnsupportedOperationException()
        }

        override suspend fun getItems(cursor: String?, limit: Int): NetworkItemsPage {
            throw UnsupportedOperationException()
        }

        override suspend fun getItem(itemId: String): NetworkItem {
            throw UnsupportedOperationException()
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
            if (shouldThrowNetworkError) throw IOException("Simulated 503 Service Unavailable")
            if (shouldThrowPermanentError) throw SerializationException("Simulated malformed payload")
            performedActionIds.add(actionId)
            return NetworkOutboxActionResponse(item = NetworkItem(id = itemId))
        }
    }

    private class TestWorkerFactory(
        private val dao: OutboxActionDao,
        private val api: RemoteDataSource,
    ) : WorkerFactory() {
        override fun createWorker(
            appContext: Context,
            workerClassName: String,
            workerParameters: WorkerParameters,
        ): ListenableWorker {
            return SyncWorker(appContext, workerParameters, dao, api)
        }
    }
}
```
