```kotlin
@Composable
fun FooListItem(
    item: FooItem,
    onLike: (String) -> Unit
) {
    Column {
        if (item.content.text.isNotEmpty()) Text(item.content.text)

        if (item.imageUrl != null && item.imageAspectRatio != null) {
            Box(
                Modifier
                    .aspectRatio(item.imageAspectRatio)
            ) {
                AsyncImage(model = item.imageUrl, contentDescription = null)
            }
        }

        // Pass the item and lambda down to the engagement row
        EngagementRow(item = item, onLike = onLike)
    }
}

@Composable
private fun EngagementRow(
    item: FooItem,
    onLike: (String) -> Unit
) {
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.End, // Right-aligns the heart icon
        verticalAlignment = Alignment.CenterVertically
    ) {
        IconButton(onClick = { onLike(item.id) }) {
            Icon(
                imageVector = Icons.Default.FavoriteBorder,
                contentDescription = "Like Item"
            )
        }
    }
}
```