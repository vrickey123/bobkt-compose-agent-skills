```kotlin
package com.example.feature.foo_list

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.core.utils.catchDomainError
import com.example.feature.foo_list.api.model.FooActionKind
import com.example.feature.foo_list.api.usecase.GetFooItemsUseCase
import com.example.feature.foo_list.api.usecase.PerformFooActionUseCase
import com.example.feature.foo_list.ui.FooListUiState
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.SharingStarted.Companion.WhileSubscribed
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.catch
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class FooListViewModel @Inject constructor(
    private val getFooItems: GetFooItemsUseCase,
    private val performFooAction: PerformFooActionUseCase,
) : ViewModel() {
    val uiState: StateFlow<FooListUiState> = getFooItems()
        .map { FooListUiState.Success(it) }
        .catchDomainError { error ->
            emit(FooListUiState.Error(error))
        }
        .stateIn(
            scope = viewModelScope,
            started = WhileSubscribed(5_000),
            initialValue = FooListUiState.Loading
        )

    fun onLike(itemId: String) {
        viewModelScope.launch { performFooAction(itemId, FooActionKind.LIKE) }
    }
}
```