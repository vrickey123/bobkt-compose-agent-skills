```kotlin
package com.example.feature.foo_detail.api.usecase

import com.example.feature.foo_detail.api.model.FooDetail
import com.example.feature.foo_detail.api.repository.FooDetailRepository
import kotlinx.coroutines.flow.Flow
import javax.inject.Inject

/**
 * Domain UseCase providing real-time full content payload for a detail view.
 * Adheres to vrickey123 Pattern 2 (Dedicated Detail Model).
 * Zero Android imports; 100% pure Kotlin for fast JVM unit testing.
 */
class GetFooDetailUseCase @Inject constructor(
    private val fooDetailRepository: FooDetailRepository
) {
    operator fun invoke(itemId: String): Flow<FooDetail?> =
        fooDetailRepository.observeDetail(itemId)

    suspend fun refresh(itemId: String) {
        fooDetailRepository.refreshDetail(itemId)
    }
}
```
