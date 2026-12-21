```kotlin
package com.example.fooapp.core.network.model

import kotlinx.serialization.Serializable

@Serializable
data class NetworkItemsPage(
    val items: List<NetworkItem>,
    val nextCursor: String? = null
)
```
