```kotlin
AsyncImage(
    model = item.imageUrl,
    contentDescription = null,
    modifier = Modifier
        .fillMaxWidth()
        .aspectRatio(item.imageAspectRatio),    // Sets container aspect ratio to prevent layout shift
    contentScale = ContentScale.Crop,
)
```