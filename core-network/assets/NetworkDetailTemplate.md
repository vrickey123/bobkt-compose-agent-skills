```kotlin
package com.example.fooapp.core.network.model

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

/**
 * Authoritative wire representation of full detail content.
 * Adheres to Three-Model Layout and vrickey123 Pattern 2.
 */
@Serializable
data class NetworkDetail(
    @SerialName("id") val id: String,
    @SerialName("title") val title: String,
    @SerialName("authorId") val authorId: String,
    @SerialName("createdAt") val createdAt: String,
    @SerialName("content") val content: List<NetworkDetailInset>,
    @SerialName("likeCount") val likeCount: Long = 0L,
    @SerialName("commentCount") val commentCount: Long = 0L,
    @SerialName("liked") val liked: Boolean = false
)

/**
 * Polymorphic wire representation of rich content insets.
 * Serialized via Kotlinx Serialization with "type" discriminator.
 */
@Serializable
sealed interface NetworkDetailInset {

    @Serializable
    @SerialName("paragraph")
    data class Paragraph(
        @SerialName("text") val text: String
    ) : NetworkDetailInset

    @Serializable
    @SerialName("image")
    data class Image(
        @SerialName("url") val url: String,
        @SerialName("aspectRatio") val aspectRatio: Float,
        @SerialName("caption") val caption: String? = null
    ) : NetworkDetailInset

    @Serializable
    @SerialName("video")
    data class Video(
        @SerialName("videoUrl") val videoUrl: String,
        @SerialName("durationMs") val durationMs: Long,
        @SerialName("thumbnailAspectRatio") val thumbnailAspectRatio: Float
    ) : NetworkDetailInset

    @Serializable
    @SerialName("header")
    data class Header(
        @SerialName("level") val level: Int,
        @SerialName("title") val title: String
    ) : NetworkDetailInset

    @Serializable
    @SerialName("quote")
    data class Quote(
        @SerialName("quote") val quote: String,
        @SerialName("attribution") val attribution: String? = null
    ) : NetworkDetailInset
}
```
