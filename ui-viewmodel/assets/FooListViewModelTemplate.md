```kotlin
package com.example.feature.foo_list.ui

import androidx.annotation.StringRes
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.core.network.observer.NetworkObserver
import com.example.core.ui.error.toStringRes
import com.example.core.utils.Result
import com.example.feature.foo_list.api.model.FooActionKind
import com.example.feature.foo_list.api.model.FooItem
import com.example.feature.foo_list.api.usecase.ObserveFooItemsUseCase
import com.example.feature.foo_list.api.usecase.PerformFooActionUseCase
import com.example.feature.foo_list.api.usecase.RefreshFooItemsUseCase
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import javax.inject.Inject

sealed interface FooListUiState {
    data class Loading(val isRefreshing: Boolean = false) : FooListUiState
    data class Success(
        val items: List<FooItem>,
        @StringRes val syncErrorRes: Int? = null
    ) : FooListUiState
    data class Error(@StringRes val messageRes: Int) : FooListUiState
}

@HiltViewModel
class FooListViewModel @Inject constructor(
    observeFooItemsUseCase: ObserveFooItemsUseCase,
    private val refreshFooItemsUseCase: RefreshFooItemsUseCase,
    private val performFooActionUseCase: PerformFooActionUseCase,
    networkObserver: NetworkObserver
) : ViewModel() {

    private val isRefreshing = MutableStateFlow(false)
    private val syncError = MutableStateFlow<Int?>(null)

    // Drives top-level non-blocking offline banner (Return Zero DD4)
    val isOffline: StateFlow<Boolean> = networkObserver.isOnline
        .map { isOnline -> !isOnline }
        .stateIn(
            scope = viewModelScope,
            started = SharingStarted.WhileSubscribed(5_000),
            initialValue = false
        )

    /**
     * Hot StateFlow holding the screen state.
     * SharingStarted.WhileSubscribed(5_000) keeps upstream cold Room Flow active across
     * rotation/config changes for 5 seconds before cancelling to conserve battery.
     */
    val uiState: StateFlow<FooListUiState> = combine(
        observeFooItemsUseCase(),
        isRefreshing,
        syncError
    ) { dbResult, refreshing, transientSyncError ->
        when {
            refreshing && dbResult !is Result.Success -> FooListUiState.Loading(isRefreshing = true)
            dbResult is Result.Success -> FooListUiState.Success(
                items = dbResult.data,
                syncErrorRes = transientSyncError
            )
            dbResult is Result.Error -> FooListUiState.Error(
                messageRes = dbResult.error.toStringRes()
            )
            else -> FooListUiState.Loading(isRefreshing = refreshing)
        }
    }.stateIn(
        scope = viewModelScope,
        started = SharingStarted.WhileSubscribed(5_000),
        initialValue = FooListUiState.Loading(isRefreshing = false)
    )

    fun onRefresh() {
        viewModelScope.launch {
            isRefreshing.value = true
            syncError.value = null
            try {
                when (val result = refreshFooItemsUseCase()) {
                    is Result.Success -> {
                        // Room Flow emits updated items automatically
                    }
                    is Result.Error -> {
                        // Keep cached items visible and surface non-blocking error resource
                        syncError.value = result.error.toStringRes()
                    }
                }
            } finally {
                // Always reset refreshing state while letting CancellationException propagate
                isRefreshing.value = false
            }
        }
    }

    fun onLikeClicked(itemId: String) {
        viewModelScope.launch {
            // Optimistic update executes in <16ms via Repository + Outbox (DD3)
            when (val result = performFooActionUseCase(itemId = itemId, kind = FooActionKind.LIKE)) {
                is Result.Success -> Unit
                is Result.Error -> syncError.value = result.error.toStringRes()
            }
        }
    }
}
```
