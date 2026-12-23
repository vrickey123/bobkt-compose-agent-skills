```kotlin
package com.example.fooapp.feature.foo_list.ui

import androidx.annotation.StringRes
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.fooapp.core.ui.error.toStringRes
import com.example.fooapp.core.utils.DataError
import com.example.fooapp.core.utils.Result
import com.example.fooapp.feature.foo_list.api.model.FooItem
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.Job
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.onStart
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import java.util.UUID
import javax.inject.Inject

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

/**
 * Network-only fetch contract (lift into `:feature:foo-list-api` in multi-module setups).
 * Distinct from offline-first `RefreshFooItemsUseCase` (`Result<Unit, DataError.Network>`),
 * which writes to Room rather than returning items directly.
 */
fun interface FetchFooItemsUseCase {
    suspend operator fun invoke(): Result<List<FooItem>, DataError.Network>
}

/**
 * Read-only network-only MVVM List ViewModel (no Room / L2 cache, no pull-to-refresh).
 * Triggers a one-shot initial fetch lazily on first UI subscription via [onStart] and supports
 * Error Retry via [onRefresh] guarded by [refreshJob]. Compatible with `FooListScreen`
 * (pass `isOffline = false, onLikeClick = {}`).
 *
 * For mutable screens or offline-first feeds, use `FooListViewModelTemplate.md` or
 * `FooListPullToRefreshViewModelTemplate.md`.
 */
@HiltViewModel
class FooListViewModelNetworkOnly @Inject constructor(
    private val fetchFooItems: FetchFooItemsUseCase,
) : ViewModel() {

    private var initialRefresh = true
    private var refreshJob: Job? = null

    private val _uiState = MutableStateFlow<FooListUiState>(FooListUiState.Loading)
    val uiState: StateFlow<FooListUiState> = _uiState
        .onStart {
            if (initialRefresh) {
                initialRefresh = false
                onRefresh()
            }
        }
        .stateIn(
            scope = viewModelScope,
            started = SharingStarted.WhileSubscribed(5_000),
            initialValue = FooListUiState.Loading,
        )

    fun onRefresh() {
        if (refreshJob?.isActive == true) return
        refreshJob = viewModelScope.launch {
            _uiState.update { FooListUiState.Loading }
            when (val result = fetchFooItems()) {
                is Result.Success -> _uiState.update { FooListUiState.Success(items = result.data) }
                is Result.Error -> _uiState.update {
                    FooListUiState.Error(messageRes = result.error.toStringRes())
                }
            }
        }
    }
}
```
