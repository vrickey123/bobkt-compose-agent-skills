```kotlin
@Composable
fun AppNav() {
    val controller = rememberNavController()
    val currentEntry by controller.currentBackStackEntryAsState()
 
    Scaffold(
        bottomBar = { AppBottomBar(currentEntry, onTabClick = { ... }) },
        snackbarHost = { /* SnackbarHost used by all screens */ },
    ) { padding ->
        NavHost(controller, startDestination = FooList, modifier = Modifier.padding(padding)) {
            composable<FooList>   { FooListRoute(...) }
            composable<FooDetail> { FooDetailRoute(...) }
        }
    }
}
```