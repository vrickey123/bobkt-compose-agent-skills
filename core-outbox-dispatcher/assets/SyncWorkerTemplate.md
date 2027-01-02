```kotlin
package com.example.fooapp.core.outbox

import android.content.Context
import androidx.hilt.work.HiltWorker
import androidx.work.CoroutineWorker
import androidx.work.WorkerParameters
import com.example.fooapp.core.database.dao.OutboxActionDao
import com.example.fooapp.core.network.client.RemoteDataSource
import com.example.fooapp.core.network.util.safeRemoteCall
import com.example.fooapp.core.utils.DataError
import com.example.fooapp.core.utils.Result as NetworkResult
import dagger.assisted.Assisted
import dagger.assisted.AssistedInject

/**
 * Per-action relay (`performAction` loop) outbox worker.
 *
 * Drains pending `OutboxActionEntity` rows in strict FIFO order (`ORDER BY createdAt ASC`)
 * by calling [RemoteDataSource.performAction] (`POST /v1/items/{itemId}/actions`) for each
 * queued action using its client-minted `Idempotency-Key`.
 *
 * When to use:
 * - Standard REST APIs where each resource exposes its own mutation endpoint.
 * - Typical mobile mutation bursts (1–5 actions) pipelined over a shared singleton
 *   `OkHttpClient` with HTTP/2 connection pooling.
 *
 * For offline-heavy apps with a custom batch `POST /v1/actions/sync` endpoint, see
 * `SyncWorkerTemplateBatchRequest.md`.
 */
@HiltWorker
class SyncWorker @AssistedInject constructor(
    @Assisted context: Context,
    @Assisted params: WorkerParameters,
    private val outboxActionDao: OutboxActionDao,
    private val api: RemoteDataSource,
) : CoroutineWorker(context, params) {

    override suspend fun doWork(): Result {
        val ops = outboxActionDao.all()
        if (ops.isEmpty()) return Result.success()

        val acked = mutableListOf<String>()
        var shouldRetry = false

        for (op in ops) {
            when (
                val result = safeRemoteCall {
                    api.performAction(
                        itemId = op.itemId,
                        actionId = op.id,
                        actionKind = op.actionKind,
                        payload = op.payload,
                    )
                }
            ) {
                is NetworkResult.Success -> acked.add(op.id)
                is NetworkResult.Error -> {
                    if (result.error.isRetryable()) {
                        shouldRetry = true
                        break // Preserve strict FIFO ordering; retry remaining ops with backoff
                    } else {
                        // Permanent 4xx / client error — mark FAILED so it does not poison the FIFO queue
                        outboxActionDao.markFailed(op.id)
                    }
                }
            }
        }

        if (acked.isNotEmpty()) {
            outboxActionDao.deleteByOpIds(acked)
        }

        return when {
            shouldRetry -> Result.retry()
            outboxActionDao.count() > 0 -> Result.retry()
            else -> Result.success()
        }
    }

    private fun DataError.Network.isRetryable(): Boolean = when (this) {
        DataError.Network.NO_INTERNET,
        DataError.Network.REQUEST_TIMEOUT,
        DataError.Network.TOO_MANY_REQUESTS,
        DataError.Network.SERVER_ERROR,
        DataError.Network.UNKNOWN -> true
        DataError.Network.BAD_INPUT,
        DataError.Network.UNAUTHORIZED,
        DataError.Network.FORBIDDEN,
        DataError.Network.NOT_FOUND,
        DataError.Network.SERIALIZATION -> false
    }
}
```
