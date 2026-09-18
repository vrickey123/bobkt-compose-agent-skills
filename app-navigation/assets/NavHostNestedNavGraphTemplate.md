```kotlin
@Serializable data object OnboardingGraph
@Serializable data object Welcome
@Serializable data object Permissions
@Serializable data class  Account(val email: String?)
 
NavHost(controller, startDestination = OnboardingGraph) {
    navigation<OnboardingGraph>(startDestination = Welcome) {
        composable<Welcome>     { WelcomeScreen(...) }
        composable<Permissions> { PermissionsScreen(...) }
        composable<Account>     { AccountScreen(...) }
    }
    composable<FooList> { FooListRoute(...) }
}
```