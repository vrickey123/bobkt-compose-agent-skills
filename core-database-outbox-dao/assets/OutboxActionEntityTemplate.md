```kotlin
package com.example.fooapp.core.database.entity

import androidx.room.Entity
import androidx.room.Index
import androidx.room.PrimaryKey

/**
 * Durable Room SQLite entity (`outbox_actions`) storing pending offline mutations.
 * Implements the Local Storage layer of the canonical Three-Model Layout.
 */
@Entity(
    tableName = "outbox_actions",
    indices = [Index(value = ["itemId"])],
)
data class OutboxActionEntity(
    @PrimaryKey val id: String,
    val itemId: String,
    val actionKind: String,
    val payload: String? = null,
    val state: String = "PENDING",
    val createdAt: Long = System.currentTimeMillis(),
)
```
