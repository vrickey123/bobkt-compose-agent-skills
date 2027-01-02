```kotlin
package com.example.fooapp.core.outbox.worker

import com.example.fooapp.core.database.dao.OutboxActionDao
import com.example.fooapp.core.database.entity.OutboxActionEntity
import kotlinx.coroutines.test.runTest
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * Layer 3: Pure Kotlin Fake Test for Outbox Action Draining.
 *
 * When to Use: Use for fast (<10ms) zero-overhead unit testing on the host JVM
 * without Robolectric or WorkManager test harness startup overhead.
 */
class SyncWorkerFakeTest {

    private val fakeDao = FakeOutboxActionDao()

    @Test
    fun outboxActionDao_drainsPendingActionsSuccessfully() = runTest {
        val entity = OutboxActionEntity(
            id = "op-1",
            itemId = "item-1",
            actionKind = "LIKE",
            payload = null,
        )
        fakeDao.insert(entity)

        assertEquals(1, fakeDao.count())
        fakeDao.deleteByOpIds(listOf("op-1"))

        assertEquals(0, fakeDao.count())
        assertTrue(fakeDao.all().isEmpty())
    }

    @Test
    fun outboxActionDao_markFailed_excludesActionFromPendingQueue() = runTest {
        val entity = OutboxActionEntity(
            id = "op-bad",
            itemId = "item-1",
            actionKind = "COMMENT",
            payload = "",
        )
        fakeDao.insert(entity)

        fakeDao.markFailed("op-bad")

        assertEquals(0, fakeDao.count())
        assertTrue(fakeDao.all().isEmpty())
        assertEquals("FAILED", fakeDao.entities.single().state)
    }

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
}
```
