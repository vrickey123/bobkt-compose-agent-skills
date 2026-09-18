```kotlin
package com.example.feature.foo_detail.api.usecase

import com.example.feature.foo_detail.api.model.FooItemDetail
import com.example.feature.foo_list.api.repository.FooItemsRepository
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.combine
import javax.inject.Inject

/**
 * Domain UseCase combining multiple cold flows into a unified presentation model.
 * Adheres to Return Zero Use-Case Design Rule (DD1) for multi-stream reads.
 */
class GetFooItemDetailUseCase @Inject constructor(
    private val fooItemsRepository: FooItemsRepository
) {
    operator fun invoke(itemId: String): Flow<FooItemDetail> =
        combine(
            fooItemsRepository.observeItem(itemId),
            fooItemsRepository.observeComments(itemId)
        ) { item, comments ->
            FooItemDetail(item = item, comments = comments)
        }
}
```