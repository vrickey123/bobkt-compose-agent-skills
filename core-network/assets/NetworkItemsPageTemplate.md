```kotlin
package com.example.core.network.model

import kotlinx.serialization.Serializable

@Serializable
data class NetworkItemsPage(
    val items: List<NetworkItem>,
    val nextCursor: String? = null
)
```