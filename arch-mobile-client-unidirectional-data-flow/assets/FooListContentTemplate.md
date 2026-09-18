```kotlin
@Composable
fun FooListContent(
    state: FooListUiState,
    onLike: (itemId: String) -> Unit
) {
    Box(modifier = Modifier.fillMaxSize()) {
        FooList(
            items = state.items,
            onLike = onLike
        )
    }
}
```