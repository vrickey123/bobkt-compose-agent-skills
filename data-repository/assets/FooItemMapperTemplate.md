```kotlin
package com.example.fooapp.feature.foo_list.data.mapper

import com.example.fooapp.core.database.entity.ItemEntity
import com.example.fooapp.core.network.model.NetworkItem
import com.example.fooapp.core.network.model.NetworkItemsPage
import com.example.fooapp.feature.foo_list.api.model.FooActions
import com.example.fooapp.feature.foo_list.api.model.FooCounters
import com.example.fooapp.feature.foo_list.api.model.FooItem
import kotlinx.datetime.Instant

/**
 * Three-Model Layout Mappers (Return Zero Architecture).
 *
 * Non-negotiable boundary discipline:
 * - [NetworkItem] / [NetworkItemsPage]: Flat network wire DTO as the server ships it.
 * - [ItemEntity]: SQLite on-disk cache schema that survives migrations.
 * - [FooItem]: Clean domain model consumed by UI and UseCases.
 */

// -------------------------------------------------------------------------
// Network Model -> Local Room Entity
// -------------------------------------------------------------------------

fun NetworkItem.toEntity(): ItemEntity = ItemEntity(
    id = id,
    authorId = authorId,
    createdAt = createdAt ?: Instant.fromEpochMilliseconds(0),
    contentText = content,
    likesCount = likes,
    commentsCount = comments,
    isLiked = false,
    imageUrl = imageUrl,
    imageAspectRatio = imageAspectRatio,
)

fun List<NetworkItem>.toEntities(): List<ItemEntity> = map { it.toEntity() }

// -------------------------------------------------------------------------
// Local Room Entity -> Domain Model
// -------------------------------------------------------------------------

fun ItemEntity.toDomain(): FooItem = FooItem(
    id = id,
    authorId = authorId,
    createdAt = createdAt,
    content = contentText,
    counters = FooCounters(
        likes = likesCount.toInt(),
        comments = commentsCount.toInt(),
    ),
    actions = FooActions(
        liked = isLiked,
    ),
    imageUrl = imageUrl,
    imageAspectRatio = imageAspectRatio,
)

fun List<ItemEntity>.toDomain(): List<FooItem> = map { it.toDomain() }

// -------------------------------------------------------------------------
// Network Model -> Domain Model (direct mapping when bypassing cache)
// -------------------------------------------------------------------------

fun NetworkItem.toDomain(): FooItem = FooItem(
    id = id,
    authorId = authorId,
    createdAt = createdAt ?: Instant.fromEpochMilliseconds(0),
    content = content,
    counters = FooCounters(
        likes = likes.toInt(),
        comments = comments.toInt(),
    ),
    actions = FooActions(liked = false),
    imageUrl = imageUrl,
    imageAspectRatio = imageAspectRatio,
)
```
