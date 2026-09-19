```kotlin
package com.example.core.network.model

import kotlinx.serialization.Serializable

@Serializable
data class NetworkOutboxActionResponse(
    val item: NetworkItem
)
```