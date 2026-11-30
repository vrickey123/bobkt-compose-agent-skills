```kotlin
package com.example.feature.foo_detail.ui

import androidx.lifecycle.SavedStateHandle
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.feature.foo_detail.api.model.FooItemDetail
import com.example.feature.foo_detail.api.usecase.GetFooItemDetailUseCase
import com.example.feature.foo_list.api.model.FooActionKind
import com.example.feature.foo_list.api.usecase.PerformFooActionUseCase
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.catch
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import javax.inject.Inject

sealed interface FooDetailUiState {
    data object Loading : FooDetailUiState
    data class Success(val fooItemDetail: FooItemDetail) : FooDetailUiState
    data class Error(val message: String) : FooDetailUiState
}

@HiltViewModel
class FooDetailViewModel @Inject constructor(
    savedStateHandle: SavedStateHandle,
    getFooItemDetailUseCase: GetFooItemDetailUseCase,
    private val performFooActionUseCase: PerformFooActionUseCase
) : ViewModel() {

    // Extract itemId passed via navigation arguments or deep link
    private val itemId: String = checkNotNull(savedStateHandle["itemId"]) {
        "itemId navigation argument missing"
    }

    val uiState: StateFlow<FooDetailUiState> = getFooItemDetailUseCase(itemId)
        .map<FooItemDetail, FooDetailUiState> { fooItemDetail ->
            FooDetailUiState.Success(fooItemDetail = fooItemDetail)
        }
        .catch { error ->
            emit(FooDetailUiState.Error(message = error.message ?: "Failed to load detail"))
        }
        .stateIn(
            scope = viewModelScope,
            started = SharingStarted.WhileSubscribed(5_000),
            initialValue = FooDetailUiState.Loading
        )

    fun onLikeClicked() {
        viewModelScope.launch {
            performFooActionUseCase(itemId = itemId, kind = FooActionKind.LIKE)
        }
    }
}
```
