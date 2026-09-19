```kotlin
package com.example.app.navigation

import androidx.compose.runtime.Composable
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import com.example.feature.foo_detail.FooDetailRoute
import com.example.feature.foo_list.FooListRoute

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