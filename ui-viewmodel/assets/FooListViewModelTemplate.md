```kotlin
package com.example.fooapp.feature.foo_list.ui

import androidx.annotation.StringRes
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.fooapp.core.ui.error.toStringRes
import com.example.fooapp.core.utils.Result
import com.example.fooapp.feature.foo_list.api.model.FooActionKind
import com.example.fooapp.feature.foo_list.api.model.FooItem
import com.example.fooapp.feature.foo_list.api.usecase.ObserveFooItemsUseCase
import com.example.fooapp.feature.foo_list.api.usecase.PerformFooActionUseCase
import com.example.fooapp.feature.foo_list.api.usecase.RefreshFooItemsUseCase
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.onStart
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import javax.inject.Inject

sealed interface FooListUiState {
    data object Loading : FooListUiState
    data class Success(val items: List<FooItem>) : FooListUiState
    data class Error(@StringRes val messageRes: Int) : FooListUiState
}

/**
 * MVVM List ViewModel (without pull-to-refresh).
 * Triggers a one-shot initial refresh lazily on first UI subscription via [onStart]
 * without blocking cached Room emissions, and maps typed [Result] failures via [toStringRes].
 */
@HiltViewModel
class FooListViewModel @Inject constructor(
    observeFooItemsUseCase: ObserveFooItemsUseCase,
    private val refreshFooItemsUseCase: RefreshFooItemsUseCase,
    private val performFooActionUseCase: PerformFooActionUseCase
) : ViewModel() {

    private var initialRefresh = true
    private val _errorStringRes = MutableStateFlow<Int?>(null)

    val uiState: StateFlow<FooListUiState> = combine(
        observeFooItemsUseCase(),
        _errorStringRes
    ) { dbResult, errorStringRes ->
        when (dbResult) {
            is Result.Success -> {
                if (dbResult.data.isEmpty() && errorStringRes != null) {
                    FooListUiState.Error(errorStringRes)
                } else {
                    FooListUiState.Success(dbResult.data)
                }
            }
            is Result.Error -> FooListUiState.Error(errorStringRes ?: dbResult.error.toStringRes())
        }
    }
        .onStart {
            if (initialRefresh) {
                initialRefresh = false
                viewModelScope.launch {
                    when (val result = refreshFooItemsUseCase()) {
                        is Result.Success -> _errorStringRes.value = null
                        is Result.Error -> _errorStringRes.value = result.error.toStringRes()
                    }
                }
            }
        }
        .stateIn(
            scope = viewModelScope,
            started = SharingStarted.WhileSubscribed(5_000),
            initialValue = FooListUiState.Loading
        )

    fun onLike(itemId: String) {
        viewModelScope.launch {
            performFooActionUseCase(itemId = itemId, kind = FooActionKind.LIKE)
        }
    }
}
```
