```kotlin
package com.example.feature.foo_list.ui

import com.example.core.utils.DomainError
import com.example.feature.foo_list.api.model.FooItem

sealed interface FooListUiState {
    data object Loading : FooListUiState
    data class Success(val items: List<FooItem>) : FooListUiState
    data class Error(val error: DomainError) : FooListUiState
}
```