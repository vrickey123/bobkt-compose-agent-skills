```kotlin
package com.example.fooapp.feature.foo_list.api.usecase

import com.example.fooapp.core.utils.DataError
import com.example.fooapp.core.utils.Result
import com.example.fooapp.feature.foo_list.api.model.FooItem
import com.example.fooapp.feature.foo_list.api.repository.FooItemsRepository
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.flow
import javax.inject.Inject

/**
 * Domain UseCase executing stale-while-revalidate strategy for item observation.
 * Emits cached Room state instantly, then triggers network refresh if stale.
 */
class ObserveFooItemStaleWhileRevalidateUseCase @Inject constructor(
    private val fooItemsRepository: FooItemsRepository
) {
    operator fun invoke(itemId: String, isOnline: Boolean): Flow<Result<FooItem, DataError.Local>> = flow {
        fooItemsRepository.observeItem(itemId).collect { cached ->
            emit(cached)
            if (isOnline) {
                fooItemsRepository.refresh()
            }
        }
    }
}
```
