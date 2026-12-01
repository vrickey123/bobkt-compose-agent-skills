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
import kotlinx.coroutines.test.runTest
import org.junit.Assert.assertEquals
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.annotation.Config

/**
 * Layer 3: Robolectric WorkManager Test for @HiltWorker SyncWorker.
 *
 * When to Use: Use when verifying WorkManager job scheduling parameters,
 * worker constraints, or full Android Context integration using [TestListenableWorkerBuilder].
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
    }

    @Test
    fun doWork_whenOutboxHasItems_drainsOutboxAndReturnsSuccess() = runTest {
        fakeDao.entities.add(
            OutboxActionEntity(
                id = "op-1",
                itemId = "item-1",
                kind = "LIKE",
                payload = null
            )
        )

        val worker = TestListenableWorkerBuilder<SyncWorker>(context)
            .setWorkerFactory(TestWorkerFactory(fakeDao, fakeApi))
            .build()

        val result = worker.doWork()

        assertEquals(ListenableWorker.Result.success(), result)
        assertEquals(0, fakeDao.entities.size)
    }

    private class FakeOutboxActionDao : OutboxActionDao {
        val entities = mutableListOf<OutboxActionEntity>()

        override suspend fun all(): List<OutboxActionEntity> = entities.toList()

        override suspend fun deleteByOpIds(opIds: List<String>) {
            entities.removeAll { it.id in opIds }
        }

        override suspend fun count(): Int = entities.size

        override suspend fun insert(action: OutboxActionEntity) {
            entities.add(action)
        }
    }

    private class FakeRemoteDataSource : RemoteDataSource {
        var shouldThrowError = false
    }

    private class TestWorkerFactory(
        private val dao: OutboxActionDao,
        private val api: RemoteDataSource
    ) : WorkerFactory() {
        override fun createWorker(
            appContext: Context,
            workerClassName: String,
            workerParameters: WorkerParameters
        ): ListenableWorker {
            return SyncWorker(appContext, workerParameters, dao, api)
        }
    }
}
```
