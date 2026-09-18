```kotlin
sealed interface FooListUiState {
    data object Loading : FooListUiState
    data class Success(val items: List<FooItem>) : FooListUiState
    data class Error(val error: DomainError) : FooListUiState
}
```