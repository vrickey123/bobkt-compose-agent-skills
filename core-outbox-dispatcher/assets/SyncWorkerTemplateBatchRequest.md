```kotlin
package com.example.fooapp.core.outbox

import android.content.Context
import androidx.hilt.work.HiltWorker
import androidx.work.CoroutineWorker
import androidx.work.WorkerParameters
import com.example.fooapp.core.database.dao.OutboxActionDao
import com.example.fooapp.core.database.entity.OutboxActionEntity
import com.example.fooapp.core.network.client.RemoteDataSource
import com.example.fooapp.core.network.util.safeRemoteCall
import com.example.fooapp.core.utils.DataError
import com.example.fooapp.core.utils.Result as NetworkResult
import dagger.assisted.Assisted
import dagger.assisted.AssistedInject
import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

/**
 * Batch sync outbox worker for offline-heavy / local-first apps.
 *
 * **TODO: Batch sync requires a new `POST /v1/actions/sync` endpoint.**
 *
 * Required additions before adopting this template:
 * - Add a batch `RemoteDataSource.sync(request: NetworkOutboxSyncRequest): NetworkOutboxSyncResponse`
 *   endpoint (`POST /v1/actions/sync`) to `RemoteDataSource` and `openapi_spec.yaml`.
 * - Move the batch wire DTOs (`NetworkOutboxSyncAction`, `NetworkOutboxSyncRequest`,
 *   `NetworkOutboxSyncResponse`) into `:core:network` (`com.example.fooapp.core.network.model`).
 * - Note: Using batch sync leaves single-action `RemoteDataSource.performAction(...)` unused by
 *   `SyncWorker`—remove unused endpoints from `RemoteDataSource` if not called elsewhere.
 *
 * For standard REST APIs using `POST /v1/items/{itemId}/actions`, use the default
 * `SyncWorkerTemplate.md` (per-action relay) instead.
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

        return when (val result = safeRemoteCall { api.sync(ops.toRequest()) }) {
            is NetworkResult.Success -> {
                if (result.data.acked.isNotEmpty()) {
                    outboxActionDao.deleteByOpIds(result.data.acked)
                }
                result.data.failed.forEach { failedOpId ->
                    outboxActionDao.markFailed(failedOpId)
                }
                if (outboxActionDao.count() == 0) Result.success() else Result.retry()
            }
            is NetworkResult.Error -> {
                if (result.error.isRetryable()) {
                    Result.retry()
                } else {
                    // Whole-batch permanent 4xx / client error — avoid infinite WorkManager retries
                    ops.forEach { outboxActionDao.markFailed(it.id) }
                    Result.failure()
                }
            }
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

// -------------------------------------------------------------------------
// Batch Wire DTOs & Mapper (lift DTOs into :core:network when enabling POST /v1/actions/sync)
// -------------------------------------------------------------------------

@Serializable
data class NetworkOutboxSyncAction(
    @SerialName("item_id") val itemId: String,
    @SerialName("action_id") val actionId: String,
    @SerialName("action_kind") val actionKind: String,
    val payload: String? = null,
)

@Serializable
data class NetworkOutboxSyncRequest(
    val actions: List<NetworkOutboxSyncAction>,
)

@Serializable
data class NetworkOutboxSyncResponse(
    val acked: List<String> = emptyList(),
    val failed: List<String> = emptyList(),
)

private fun List<OutboxActionEntity>.toRequest(): NetworkOutboxSyncRequest =
    NetworkOutboxSyncRequest(
        actions = map { op ->
            NetworkOutboxSyncAction(
                itemId = op.itemId,
                actionId = op.id,
                actionKind = op.actionKind,
                payload = op.payload,
            )
        },
    )
```
