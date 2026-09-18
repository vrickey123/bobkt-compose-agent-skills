```kotlin
// Bottom navigation tab selection: pops backstack, prevents duplicate top destinations, and restores saved state such as on-screen scroll position.
controller.navigate(Profile) {
    popUpTo(controller.graph.startDestinationId) { saveState = true }
    launchSingleTop = true
    restoreState = true
}
```