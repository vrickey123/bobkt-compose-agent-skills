```kotlin
package com.example.feature.foo_detail.ui

import androidx.lifecycle.SavedStateHandle
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.feature.foo_detail.api.model.FooDetail
import com.example.feature.foo_detail.api.usecase.RefreshFooDetailUseCase
import com.example.feature.foo_list.api.model.FooActionKind
import com.example.feature.foo_list.api.usecase.ObserveFooItemStaleWhileRevalidateUseCase
import com.example.feature.foo_list.api.usecase.PerformFooActionUseCase
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.catch
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import javax.inject.Inject

sealed interface FooDetailPattern2UiState {
    data object Loading : FooDetailPattern2UiState
    data class Success(val detail: FooDetail) : FooDetailPattern2UiState
    data class Error(val message: String) : FooDetailPattern2UiState
}

/**
 * ViewModel for Pattern 2 (Dedicated Detail Model - vrickey123 specification).
 * Consumes itemId from SavedStateHandle, observes stale-while-revalidate detail stream emitting rich polymorphic insets.
 */
@HiltViewModel
class FooDetailPattern2ViewModel @Inject constructor(
    savedStateHandle: SavedStateHandle,
    observeFooItemStaleWhileRevalidateUseCase: ObserveFooItemStaleWhileRevalidateUseCase,
    private val refreshFooDetailUseCase: RefreshFooDetailUseCase,
    private val performFooActionUseCase: PerformFooActionUseCase
) : ViewModel() {

    private val itemId: String = checkNotNull(savedStateHandle["itemId"]) {
        "itemId navigation argument missing"
    }

    val uiState: StateFlow<FooDetailPattern2UiState> = observeFooItemStaleWhileRevalidateUseCase(itemId = itemId, isOnline = true)
        .map<Any?, FooDetailPattern2UiState> { detail ->
            if (detail is FooDetail) {
                FooDetailPattern2UiState.Success(detail = detail)
            } else {
                FooDetailPattern2UiState.Loading
            }
        }
        .catch { error ->
            emit(FooDetailPattern2UiState.Error(message = error.message ?: "Failed to load detail"))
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

    fun onRetry() {
        viewModelScope.launch {
            refreshFooDetailUseCase(itemId)
        }
    }
}
```
