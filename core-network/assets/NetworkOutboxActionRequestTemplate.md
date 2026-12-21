```kotlin
package com.example.fooapp.core.network.model

import kotlinx.serialization.Serializable

@Serializable
enum class ActionKind {
    LIKE, UNLIKE, COMMENT
}

@Serializable
data class NetworkOutboxActionRequest(
    val actionId: String,
    val kind: ActionKind,
    val payload: String? = null
)
```
