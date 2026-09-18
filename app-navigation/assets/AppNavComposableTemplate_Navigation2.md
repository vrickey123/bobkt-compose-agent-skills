```kotlin
@Composable
fun AppNav() {
    val controller = rememberNavController()
    NavHost(navController = controller, startDestination = "foo-list") {
        composable("foo-list") {
            FooListRoute(onFooItemClick = { id -> controller.navigate("foo-detail/$id") })
        }
        composable("foo-detail/{itemId}") {
            FooDetailRoute(onBackClick = { controller.popBackStack() })
        }
    }
}
```