```kotlin
package com.example.feature.foo_list.ui

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.core.network.observer.NetworkObserver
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
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import javax.inject.Inject

sealed interface FooListUiState {
    data class Loading(val isRefreshing: Boolean = false) : FooListUiState
    data class Success(val items: List<FooItem>) : FooListUiState
    data class Error(val message: String) : FooListUiState
}

@HiltViewModel
class FooListViewModel @Inject constructor(
    observeFooItemsUseCase: ObserveFooItemsUseCase,
    private val refreshFooItemsUseCase: RefreshFooItemsUseCase,
    private val performFooActionUseCase: PerformFooActionUseCase,
    networkObserver: NetworkObserver
) : ViewModel() {

    private val isRefreshing = MutableStateFlow(false)

    // Drives top-level non-blocking offline banner (Return Zero DD4)
    val isOffline: StateFlow<Boolean> = networkObserver.isOnline
        .combine(isRefreshing) { isOnline, _ -> !isOnline }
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
        isRefreshing
    ) { items, refreshing ->
        if (refreshing) {
            FooListUiState.Loading(isRefreshing = true)
        } else {
            FooListUiState.Success(items = items ?: emptyList())
        }
    }.stateIn(
        scope = viewModelScope,
        started = SharingStarted.WhileSubscribed(5_000),
        initialValue = FooListUiState.Loading(isRefreshing = false)
    )

    fun onRefresh() {
        viewModelScope.launch {
            isRefreshing.value = true
            try {
                refreshFooItemsUseCase()
            } catch (e: Exception) {
                // Network error handled via repository/retry; UI can surface toast if needed
            } finally {
                isRefreshing.value = false
            }
        }
    }

    fun onLikeClicked(itemId: String) {
        viewModelScope.launch {
            // Optimistic update executes in <16ms via Repository + Outbox (DD3)
            performFooActionUseCase(itemId = itemId, kind = FooActionKind.LIKE)
        }
    }
}
```
