```kotlin
composable<FooDetail>(
    deepLinks = listOf(navDeepLink { uriPattern = "https://app.example.com/foos/{itemId}" }),
) { entry ->
    val detail: FooDetail = entry.toRoute()
    FooDetailRoute(onBackClick = { ... })
}
```