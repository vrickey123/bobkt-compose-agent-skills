# App Navigation Acceptance Criteria

**Domain**: `app-navigation`
**Purpose**: Skill testing acceptance criteria for type-safe Compose Navigation 3 (default) and preserving existing Navigation 2 route definitions.

---

## 1. Correct Import Patterns

### 1.1 Type-Safe Navigation 3 (Default) & Serialization Imports
#### ✅ CORRECT: Navigation 3 Imports (Default for New Projects)
```kotlin
import kotlinx.serialization.Serializable
import androidx.navigation3.runtime.NavKey
import androidx.navigation3.runtime.entryProvider
import androidx.navigation3.runtime.rememberNavBackStack
import androidx.navigation3.runtime.rememberSaveableStateHolderNavEntryDecorator
import androidx.navigation3.ui.NavDisplay
import androidx.lifecycle.viewmodel.navigation3.rememberViewModelStoreNavEntryDecorator
```

#### ✅ CORRECT: Navigation 2 Imports (Only When Already Used in the Project)
```kotlin
import kotlinx.serialization.Serializable
import androidx.navigation.NavHostController
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
```

### 1.2 Anti-Patterns (ERRORS)
#### ❌ INCORRECT: Fragile String-Concatenated Routes
```kotlin
// WRONG - Manual string URL concatenation for routes
val route = "detail_screen/" + itemId
```

---

## 2. Construction & Initialization Patterns

### 2.1 ✅ CORRECT: Kotlinx Serializable NavKey Route Objects (Navigation 3 Default)
```kotlin
@Serializable
data object FooListNavKey : NavKey

@Serializable
data class FooDetailNavKey(val itemId: String) : NavKey
```

### 2.2 ❌ INCORRECT: Non-Serializable Route Classes
```kotlin
// WRONG - Missing @Serializable annotation prevents type-safe argument passing
data class FooDetailNavKey(val itemId: String) : NavKey
```

---

## 3. Code Generation & Idiomatic Usage Patterns

### 3.1 ✅ CORRECT: Navigation 3 `NavDisplay` + `entryProvider` (Default)
```kotlin
val backStack = rememberNavBackStack(FooListNavKey)
NavDisplay(
    backStack = backStack,
    onBack = { backStack.removeLastOrNull() },
    entryDecorators = listOf(
        rememberSaveableStateHolderNavEntryDecorator(),
        rememberViewModelStoreNavEntryDecorator(),
    ),
    entryProvider = entryProvider {
        entry<FooListNavKey> {
            FooListRoute(onFooItemClick = { id -> backStack.add(FooDetailNavKey(id)) })
        }
        entry<FooDetailNavKey> { key ->
            FooDetailRoute(itemId = key.itemId, onBackClick = { backStack.removeLastOrNull() })
        }
    }
)
```

### 3.2 ✅ CORRECT: Type-Safe NavHost Composable Destination (Existing Navigation 2 Only)
```kotlin
composable<FooDetailRoute> { backStackEntry ->
    val route: FooDetailRoute = backStackEntry.toRoute()
    FooDetailRoute(
        itemId = route.itemId,
        onBackClick = { navController.popBackStack() },
    )
}
```

### 3.3 ❌ INCORRECT: String-Based Route Parsing or Mixing Nav 2 and Nav 3
```kotlin
// WRONG - String route pattern with manual string arguments
composable("detail/{id}") { entry ->
    val id = entry.arguments?.getString("id")
}
```
