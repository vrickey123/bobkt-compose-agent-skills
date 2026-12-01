```kotlin
package com.example.feature.foo_detail.ui

import androidx.annotation.StringRes
import androidx.lifecycle.SavedStateHandle
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.core.ui.error.toStringRes
import com.example.core.utils.Result
import com.example.feature.foo_detail.api.model.FooItemDetail
import com.example.feature.foo_detail.api.usecase.GetFooItemDetailUseCase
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

sealed interface FooDetailUiState {
    data object Loading : FooDetailUiState
    data class Success(
        val fooItemDetail: FooItemDetail,
        @StringRes val actionErrorRes: Int? = null
    ) : FooDetailUiState
    data class Error(@StringRes val messageRes: Int) : FooDetailUiState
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

    private val actionError = MutableStateFlow<Int?>(null)

    val uiState: StateFlow<FooDetailUiState> = combine(
        getFooItemDetailUseCase(itemId),
        actionError
    ) { result, transientActionError ->
        when (result) {
            is Result.Success -> FooDetailUiState.Success(
                fooItemDetail = result.data,
                actionErrorRes = transientActionError
            )
            is Result.Error -> FooDetailUiState.Error(
                messageRes = result.error.toStringRes()
            )
        }
    }.stateIn(
        scope = viewModelScope,
        started = SharingStarted.WhileSubscribed(5_000),
        initialValue = FooDetailUiState.Loading
    )

    fun onLikeClicked() {
        viewModelScope.launch {
            actionError.value = null
            when (val result = performFooActionUseCase(itemId = itemId, kind = FooActionKind.LIKE)) {
                is Result.Success -> Unit
                is Result.Error -> actionError.value = result.error.toStringRes()
            }
        }
    }
}
```
