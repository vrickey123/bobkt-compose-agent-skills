```kotlin
package com.example.fooapp.feature.foo_list.ui

import androidx.annotation.StringRes
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.fooapp.core.network.observer.NetworkObserver
import com.example.fooapp.core.ui.R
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
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.launchIn
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.onEach
import kotlinx.coroutines.flow.onStart
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import java.util.UUID
import javax.inject.Inject

data class UserMessage(
    val id: Long = UUID.randomUUID().mostSignificantBits,
    @StringRes val messageResId: Int
)

/**
 * Discriminated freshness & connectivity state (Return Zero Stale-While-Revalidate).
 * Avoids showing a loading spinner while offline when cached items are available.
 */
sealed interface FooListUiState {
    data class Live(
        val items: List<FooItem>,
        val snackbarMessage: UserMessage? = null
    ) : FooListUiState

    data class Cached(
        val items: List<FooItem>,
        val refreshing: Boolean
    ) : FooListUiState

    data class Offline(
        val items: List<FooItem>,
        val snackbarMessage: UserMessage? = null
    ) : FooListUiState

    data object Empty : FooListUiState
}

@HiltViewModel
class FooListPullToRefreshViewModel @Inject constructor(
    observeFooItemsUseCase: ObserveFooItemsUseCase,
    private val refreshFooItemsUseCase: RefreshFooItemsUseCase,
    private val performFooActionUseCase: PerformFooActionUseCase,
    private val networkObserver: NetworkObserver
) : ViewModel() {

    private var initialRefresh = true
    private val isRefreshing = MutableStateFlow(false)
    private val userMessage = MutableStateFlow<UserMessage?>(null)

    // Drives offline handling (Return Zero DD4)
    val isOffline: StateFlow<Boolean> = networkObserver.isOnline
        .map { isOnline -> !isOnline }
        .stateIn(
            scope = viewModelScope,
            started = SharingStarted.WhileSubscribed(5_000),
            initialValue = false
        )

    init {
        // Emit a new UserMessage when transitioning offline; clear it when back online
        networkObserver.isOnline
            .map { isOnline -> !isOnline }
            .onEach { offline ->
                userMessage.value = if (offline) {
                    UserMessage(messageResId = R.string.error_no_internet)
                } else {
                    null
                }
            }
            .launchIn(viewModelScope)
    }

    /**
     * Hot StateFlow holding the discriminated stale-while-revalidate screen state.
     * SharingStarted.WhileSubscribed(5_000) keeps upstream cold Room Flow active across
     * rotation/config changes for 5 seconds before cancelling to conserve battery.
     */
    val uiState: StateFlow<FooListUiState> = combine(
        observeFooItemsUseCase(),
        isRefreshing,
        isOffline,
        userMessage
    ) { result, refreshing, offline, message ->
        when (result) {
            is Result.Success -> when {
                offline -> FooListUiState.Offline(
                    items = result.data,
                    snackbarMessage = message
                )
                refreshing -> FooListUiState.Cached(
                    items = result.data,
                    refreshing = true
                )
                else -> FooListUiState.Live(
                    items = result.data,
                    snackbarMessage = message
                )
            }
            is Result.Error -> FooListUiState.Empty
        }
    }
        .onStart {
            if (initialRefresh) {
                initialRefresh = false
                if (networkObserver.isOnline.first()) {
                    onRefresh()
                }
            }
        }
        .stateIn(
            scope = viewModelScope,
            started = SharingStarted.WhileSubscribed(5_000),
            initialValue = FooListUiState.Empty
        )

    fun onRefresh() {
        viewModelScope.launch {
            isRefreshing.value = true
            try {
                // Returns typed Result; map any DataError.Network to localized UserMessage
                when (val result = refreshFooItemsUseCase()) {
                    is Result.Success -> Unit
                    is Result.Error -> {
                        userMessage.value = UserMessage(messageResId = result.error.toStringRes())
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
                is Result.Error -> {
                    userMessage.value = UserMessage(messageResId = result.error.toStringRes())
                }
            }
        }
    }

    // Called by the UI after SnackbarHostState.showSnackbar() completes
    fun onSnackbarMessageShown(messageId: Long) {
        userMessage.update { current ->
            if (current?.id == messageId) null else current
        }
    }
}
```
