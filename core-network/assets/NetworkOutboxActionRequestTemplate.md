```kotlin
package com.example.fooapp.core.network.model

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

@Serializable
data class NetworkOutboxActionRequest(
    @SerialName("action_id") val actionId: String,
    @SerialName("action_kind") val actionKind: String,
    val payload: String? = null,
)
```
