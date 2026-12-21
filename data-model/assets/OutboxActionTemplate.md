```kotlin
package com.example.fooapp.feature.foo_list.api.model

import kotlinx.datetime.Clock
import kotlinx.datetime.Instant
import java.util.UUID

data class OutboxAction(
    val id: String = UUID.randomUUID().toString(),
    val itemId: String,
    val kind: FooActionKind,
    val payload: String? = null,
    val state: ActionState = ActionState.PENDING,
    val createdAt: Instant = Clock.System.now()
)
```