```kotlin
package com.example.fooapp.core.network.model

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

@Serializable
data class NetworkItemsPage(
    val items: List<NetworkItem>,
    @SerialName("next_cursor") val nextCursor: String? = null,
)
```
