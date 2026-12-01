```kotlin
package com.example.fooapp.core.outbox.worker

import android.content.Context
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.work.ListenableWorker
import androidx.work.testing.TestListenableWorkerBuilder
import com.example.fooapp.core.database.dao.OutboxActionDao
import com.example.fooapp.core.database.entity.OutboxActionEntity
import com.example.fooapp.core.network.client.RemoteDataSource
import com.example.fooapp.core.network.model.SyncResponse
import com.google.common.truth.Truth.assertThat
import kotlinx.coroutines.test.runTest
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import java.io.IOException

/**
 * Layer 3: Robolectric WorkManager Test (Return Zero 5-Layer Test Pyramid).
 *
 * Invariants:
 * - Execution Environment: Shadowed Android JVM (src/test via Robolectric).
 * - Execution Time: 50–150ms per test method.
 * - Test Harness: Uses [TestListenableWorkerBuilder] from androidx.work:work-testing.
 * - Shift-Left Discipline: Validates asynchronous background outbox synchronization,
 *   retry policies, and database draining without booting an Android emulator.
 */
@RunWith(AndroidJUnit4::class)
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

        assertThat(result).isEqualTo(ListenableWorker.Result.success())
        assertThat(fakeApi.syncCallsCount).isEqualTo(0)
    }

    @Test
    fun doWork_whenSyncSucceeds_drainsOutboxAndReturnsSuccess() = runTest {
        // Enqueue 2 pending offline actions in fake DAO
        fakeDao.entities.add(OutboxActionEntity(opId = "op-1", actionKind = "LIKE", itemId = "item-1"))
        fakeDao.entities.add(OutboxActionEntity(opId = "op-2", actionKind = "COMMENT", itemId = "item-1"))

        // Remote server acknowledges both operations
        fakeApi.ackOpIds = listOf("op-1", "op-2")

        val worker = TestListenableWorkerBuilder<SyncWorker>(context)
            .setWorkerFactory(TestWorkerFactory(fakeDao, fakeApi))
            .build()

        val result = worker.doWork()

        assertThat(result).isEqualTo(ListenableWorker.Result.success())
        assertThat(fakeDao.entities).isEmpty()
        assertThat(fakeApi.syncCallsCount).isEqualTo(1)
    }

    @Test
    fun doWork_whenNetworkThrowsIOException_returnsRetryWithoutDrainingOutbox() = runTest {
        fakeDao.entities.add(OutboxActionEntity(opId = "op-1", actionKind = "LIKE", itemId = "item-1"))
        fakeApi.shouldThrowNetworkError = true

        val worker = TestListenableWorkerBuilder<SyncWorker>(context)
            .setWorkerFactory(TestWorkerFactory(fakeDao, fakeApi))
            .build()

        val result = worker.doWork()

        assertThat(result).isEqualTo(ListenableWorker.Result.retry())
        // Outbox entity remains queued for next scheduled sync retry
        assertThat(fakeDao.entities).hasSize(1)
    }

    // -------------------------------------------------------------------------
    // Test Doubles for DAO and Network
    // -------------------------------------------------------------------------
    private class FakeOutboxActionDao : OutboxActionDao {
        val entities = mutableListOf<OutboxActionEntity>()

        override suspend fun all(): List<OutboxActionEntity> = entities.toList()

        override suspend fun deleteByOpIds(opIds: List<String>) {
            entities.removeAll { it.opId in opIds }
        }

        override suspend fun count(): Int = entities.size

        override suspend fun insert(action: OutboxActionEntity) {
            entities.add(action)
        }
    }

    private class FakeRemoteDataSource : RemoteDataSource {
        var ackOpIds: List<String> = emptyList()
        var shouldThrowNetworkError: Boolean = false
        var syncCallsCount: Int = 0

        override suspend fun sync(request: Any): SyncResponse {
            syncCallsCount++
            if (shouldThrowNetworkError) throw IOException("Simulated 503 Service Unavailable")
            return SyncResponse(acked = ackOpIds)
        }
    }

    private class TestWorkerFactory(
        private val dao: OutboxActionDao,
        private val api: RemoteDataSource
    ) : androidx.work.WorkerFactory() {
        override fun createWorker(
            appContext: Context,
            workerClassName: String,
            workerParameters: androidx.work.WorkerParameters
        ): ListenableWorker {
            return SyncWorker(appContext, workerParameters, dao, api)
        }
    }
}
```
