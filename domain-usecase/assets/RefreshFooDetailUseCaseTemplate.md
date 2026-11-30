```kotlin
package com.example.feature.foo_detail.api.usecase

import com.example.feature.foo_detail.api.repository.FooDetailRepository
import javax.inject.Inject

/**
 * Domain UseCase providing refresh capability for full content detail.
 * Adheres to vrickey123 Pattern 2 (Dedicated Detail Model).
 * Zero Android imports; 100% pure Kotlin for fast JVM unit testing.
 */
class RefreshFooDetailUseCase @Inject constructor(
    private val fooDetailRepository: FooDetailRepository
) {
    suspend operator fun invoke(itemId: String) = fooDetailRepository.refreshDetail(itemId)
}
```
