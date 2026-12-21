```kotlin
package com.example.fooapp.core.network.model

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

@Serializable
enum class ActionKind {
    LIKE, UNLIKE, COMMENT
}

@Serializable
data class NetworkOutboxActionRequest(
    @SerialName("action_id") val actionId: String,
    val kind: ActionKind,
    val payload: String? = null,
)
```
