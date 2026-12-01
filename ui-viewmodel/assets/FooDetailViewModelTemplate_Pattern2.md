```kotlin
package com.example.fooapp.feature.foo_detail.ui

import androidx.annotation.StringRes
import androidx.lifecycle.SavedStateHandle
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.fooapp.core.ui.error.toStringRes
import com.example.fooapp.core.utils.Result
import com.example.fooapp.feature.foo_detail.api.model.FooDetail
import com.example.fooapp.feature.foo_detail.api.usecase.ObserveFooDetailUseCase
import com.example.fooapp.feature.foo_detail.api.usecase.RefreshFooDetailUseCase
import com.example.fooapp.feature.foo_list.api.model.FooActionKind
import com.example.fooapp.feature.foo_list.api.usecase.PerformFooActionUseCase
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.onStart
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import javax.inject.Inject

sealed interface FooDetailPattern2UiState {
    data object Loading : FooDetailPattern2UiState
    data class Success(val detail: FooDetail) : FooDetailPattern2UiState
    data class Error(@StringRes val messageRes: Int) : FooDetailPattern2UiState
}

/**
 * ViewModel for Pattern 2 (Dedicated Detail Model - vrickey123 specification).
 * Triggers a one-shot initial refresh lazily on first UI subscription via [onStart]
 * without blocking cached Room emissions, and maps typed [Result] failures via [toStringRes].
 */
@HiltViewModel
class FooDetailPattern2ViewModel @Inject constructor(
    savedStateHandle: SavedStateHandle,
    observeFooDetailUseCase: ObserveFooDetailUseCase,
    private val refreshFooDetailUseCase: RefreshFooDetailUseCase,
    private val performFooActionUseCase: PerformFooActionUseCase
) : ViewModel() {

    private val itemId: String = checkNotNull(savedStateHandle["itemId"]) {
        "itemId navigation argument missing"
    }

    private var initialRefresh = true
    private val _errorStringRes = MutableStateFlow<Int?>(null)

    val uiState: StateFlow<FooDetailPattern2UiState> = combine(
        observeFooDetailUseCase(itemId),
        _errorStringRes
    ) { dbResult, errorStringRes ->
        when (dbResult) {
            is Result.Success -> FooDetailPattern2UiState.Success(dbResult.data)
            is Result.Error -> FooDetailPattern2UiState.Error(errorStringRes ?: dbResult.error.toStringRes())
        }
    }
        .onStart {
            if (initialRefresh) {
                initialRefresh = false
                viewModelScope.launch {
                    when (val result = refreshFooDetailUseCase(itemId)) {
                        is Result.Success -> _errorStringRes.value = null
                        is Result.Error -> _errorStringRes.value = result.error.toStringRes()
                    }
                }
            }
        }
        .stateIn(
            scope = viewModelScope,
            started = SharingStarted.WhileSubscribed(5_000),
            initialValue = FooDetailPattern2UiState.Loading
        )

    fun onLikeClicked() {
        viewModelScope.launch {
            performFooActionUseCase(itemId = itemId, kind = FooActionKind.LIKE)
        }
    }
}
```
