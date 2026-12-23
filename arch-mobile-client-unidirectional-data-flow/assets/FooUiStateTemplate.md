```kotlin
package com.example.fooapp.feature.foo_list.ui

import androidx.annotation.StringRes
import com.example.fooapp.feature.foo_list.api.model.FooItem
import java.util.UUID

data class UserMessage(
    val id: Long = UUID.randomUUID().mostSignificantBits,
    @StringRes val messageResId: Int,
)

sealed interface FooListUiState {
    data object Loading : FooListUiState
    data class Success(
        val items: List<FooItem>,
        val snackbarMessage: UserMessage? = null,
    ) : FooListUiState
    data class Error(@StringRes val messageRes: Int) : FooListUiState
}
```
