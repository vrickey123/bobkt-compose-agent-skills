```kotlin
package com.example.fooapp.feature.foo_list.data.mapper

import com.example.fooapp.core.database.entity.ItemEntity
import com.example.fooapp.core.network.model.NetworkItem
import kotlinx.datetime.Instant
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * Layer 1: Pure JVM Unit Test (Return Zero 5-Layer Test Pyramid).
 *
 * Invariants:
 * - Execution Environment: Plain host JVM (src/test).
 * - Execution Time: < 5ms per test method.
 * - Framework Dependencies: Zero Android platform imports (android.*, androidx.*).
 * - Three-Model Boundary Defense: Asserts lossless translation and data integrity
 *   across Network wire models, SQLite Room entities, and Clean Domain models.
 */
class FooItemMapperTest {

    private val fixedTimestamp = Instant.parse("2026-09-15T12:00:00Z")

    @Test
    fun networkItem_toEntity_mapsAllFieldsCorrectly() {
        val networkItem = NetworkItem(
            id = "item-42",
            authorId = "author-7",
            createdAt = fixedTimestamp,
            content = "Three-tier architecture verified",
            imageUrl = "https://picsum.photos/seed/42/800/450",
            imageAspectRatio = 1.7777778f,
            likes = 15L,
            comments = 3L,
        )

        val entity = networkItem.toEntity()

        assertEquals("item-42", entity.id)
        assertEquals("author-7", entity.authorId)
        assertEquals(fixedTimestamp, entity.createdAt)
        assertEquals("Three-tier architecture verified", entity.contentText)
        assertEquals("https://picsum.photos/seed/42/800/450", entity.imageUrl)
        assertEquals(1.7777778f, entity.imageAspectRatio)
        assertEquals(15L, entity.likesCount)
        assertEquals(3L, entity.commentsCount)
        assertFalse(entity.isLiked)
    }

    @Test
    fun itemEntity_toDomain_mapsAllFieldsCorrectly() {
        val entity = ItemEntity(
            id = "item-42",
            authorId = "author-7",
            createdAt = fixedTimestamp,
            contentText = "Three-tier architecture verified",
            likesCount = 15L,
            commentsCount = 3L,
            isLiked = true,
            imageUrl = null,
            imageAspectRatio = null,
        )

        val domain = entity.toDomain()

        assertEquals("item-42", domain.id)
        assertEquals("author-7", domain.authorId)
        assertEquals(fixedTimestamp, domain.createdAt)
        assertEquals("Three-tier architecture verified", domain.content)
        assertEquals(15, domain.counters.likes)
        assertEquals(3, domain.counters.comments)
        assertTrue(domain.actions.liked)
        assertNull(domain.imageUrl)
        assertNull(domain.imageAspectRatio)
    }

    @Test
    fun networkItem_toDomain_defaultsActionsToNotLiked() {
        val networkItem = NetworkItem(
            id = "item-42",
            authorId = "author-7",
            createdAt = fixedTimestamp,
            content = "Mock Body Content",
            likes = 4L,
            comments = 1L,
        )

        val domain = networkItem.toDomain()

        assertEquals("Mock Body Content", domain.content)
        assertEquals(4, domain.counters.likes)
        assertEquals(1, domain.counters.comments)
        assertFalse(domain.actions.liked)
        assertNull(domain.imageUrl)
        assertNull(domain.imageAspectRatio)
    }

    @Test
    fun listMappers_preserveOrderAndElementTransformations() {
        val entities = listOf(
            ItemEntity(id = "1", authorId = "a1", createdAt = fixedTimestamp, contentText = "First", likesCount = 1, commentsCount = 0, isLiked = false),
            ItemEntity(id = "2", authorId = "a2", createdAt = fixedTimestamp, contentText = "Second", likesCount = 5, commentsCount = 2, isLiked = true)
        )

        val domainList = entities.toDomain()

        assertEquals(2, domainList.size)
        assertEquals(listOf("1", "2"), domainList.map { it.id })
        assertEquals(1, domainList[0].counters.likes)
        assertEquals(5, domainList[1].counters.likes)
        assertTrue(domainList[1].actions.liked)
    }
}
```
