```kotlin
package com.example.fooapp.core.network.model

import kotlinx.datetime.Instant
import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

/**
 * Authoritative wire DTO representing a single item returned by the API.
 * Domain value objects (`FooCounters`, `FooActions`) belong in
 * `:feature:*-api` and are constructed in `FooItemMapper`.
 */
@Serializable
data class NetworkItem(
    val id: String,
    @SerialName("author_id") val authorId: String = "",
    @SerialName("created_at") val createdAt: Instant? = null,
    val content: String = "",
    @SerialName("image_url") val imageUrl: String? = null,
    @SerialName("image_aspect_ratio") val imageAspectRatio: Float? = null,
    val likes: Long = 0L,
    val comments: Long = 0L,
)
```
