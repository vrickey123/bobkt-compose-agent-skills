```kotlin
package com.example.fooapp.core.network.model

import kotlinx.datetime.Instant
import kotlinx.serialization.Serializable

@Serializable
data class Counters(
    val likes: Long = 0L,
    val comments: Long = 0L
)

@Serializable
data class MyActions(
    val liked: Boolean = false
)

@Serializable
sealed interface ItemContent {
    @Serializable
    data class Text(val text: String) : ItemContent
}

@Serializable
data class NetworkItem(
    val id: String,
    val authorId: String,
    val createdAt: Instant,
    val content: ItemContent,
    val counters: Counters = Counters(),
    val myActions: MyActions = MyActions(),
)
```
