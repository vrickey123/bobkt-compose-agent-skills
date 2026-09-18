```kotlin
@HiltViewModel
class FooDetailViewModel @Inject constructor(
    savedStateHandle: SavedStateHandle,
    repo: FooItemsRepository,
) : ViewModel() {
    private val itemId: String = savedStateHandle.toRoute<FooDetail>().itemId
    val state: StateFlow<FooDetailUiState> = repo.observeItem(itemId)
        .map(::toUiState)
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), FooDetailUiState.Loading)
}
```