```kotlin
package com.example.fooapp.feature.foo_list.api.model

import kotlinx.datetime.Instant

data class FooItem(
    val id: String,
    val authorId: String,
    val createdAt: Instant,
    val content: String,
    val counters: FooCounters,
    val actions: FooActions,
    val imageUrl: String? = null,
    val imageAspectRatio: Float? = null,
)
```
