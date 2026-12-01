```kotlin
package com.example.feature.foo_detail.ui

import androidx.annotation.StringRes
import androidx.lifecycle.SavedStateHandle
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.core.ui.error.toStringRes
import com.example.core.utils.Result
import com.example.feature.foo_detail.api.model.FooDetail
import com.example.feature.foo_detail.api.usecase.ObserveFooDetailUseCase
import com.example.feature.foo_detail.api.usecase.RefreshFooDetailUseCase
import com.example.feature.foo_list.api.model.FooActionKind
import com.example.feature.foo_list.api.usecase.PerformFooActionUseCase
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import javax.inject.Inject

sealed interface FooDetailPattern2UiState {
    data object Loading : FooDetailPattern2UiState
    data class Success(
        val detail: FooDetail,
        val isRefreshing: Boolean = false,
        @StringRes val syncErrorRes: Int? = null
    ) : FooDetailPattern2UiState
    data class Error(@StringRes val messageRes: Int) : FooDetailPattern2UiState
}

/**
 * ViewModel for Pattern 2 (Dedicated Detail Model - vrickey123 specification).
 * Consumes itemId from SavedStateHandle, observes typed Result stream via [ObserveFooDetailUseCase],
 * and maps [com.example.core.utils.DataError] failures via [toStringRes].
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

    private val isRefreshing = MutableStateFlow(false)
    private val syncError = MutableStateFlow<Int?>(null)

    val uiState: StateFlow<FooDetailPattern2UiState> = combine(
        observeFooDetailUseCase(itemId),
        isRefreshing,
        syncError
    ) { dbResult, refreshing, transientSyncError ->
        when (dbResult) {
            is Result.Success -> FooDetailPattern2UiState.Success(
                detail = dbResult.data,
                isRefreshing = refreshing,
                syncErrorRes = transientSyncError
            )
            is Result.Error -> FooDetailPattern2UiState.Error(
                messageRes = transientSyncError ?: dbResult.error.toStringRes()
            )
        }
    }.stateIn(
        scope = viewModelScope,
        started = SharingStarted.WhileSubscribed(5_000),
        initialValue = FooDetailPattern2UiState.Loading
    )

    fun onLikeClicked() {
        viewModelScope.launch {
            when (val result = performFooActionUseCase(itemId = itemId, kind = FooActionKind.LIKE)) {
                is Result.Success -> Unit
                is Result.Error -> syncError.value = result.error.toStringRes()
            }
        }
    }

    fun onRetry() {
        viewModelScope.launch {
            isRefreshing.value = true
            syncError.value = null
            try {
                when (val result = refreshFooDetailUseCase(itemId)) {
                    is Result.Success -> Unit
                    is Result.Error -> syncError.value = result.error.toStringRes()
                }
            } finally {
                isRefreshing.value = false
            }
        }
    }
}
```
