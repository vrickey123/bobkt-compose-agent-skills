```kotlin
@Composable
fun FooList(
    items: List<FooItem>,
    onLike: (itemId: String) -> Unit
) {
    LazyColumn {
        items(
            items = items,
            key = { item -> item.id } // Best practice: Provides stable keys for efficient recomposition
        ) { item ->
            FooListItem(
                item = item,
                onLike = onLike
            )
        }
    }
}
```