```kotlin
package com.example.fooapp.feature.foo_list

import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.tooling.preview.Preview
import com.example.fooapp.core.ui.R
import com.example.fooapp.feature.foo_list.api.model.FooActions
import com.example.fooapp.feature.foo_list.api.model.FooCounters
import com.example.fooapp.feature.foo_list.api.model.FooItem
import com.example.fooapp.feature.foo_list.ui.FooListUiState
import com.example.fooapp.feature.foo_list.ui.UserMessage
import kotlinx.datetime.Clock

@Preview(name = "Foo List Screen - Loading", showBackground = true)
@Composable
fun FooListScreenLoadingPreview() {
    MaterialTheme {
        FooListScreen(
            uiState = FooListUiState.Loading,
            isOffline = false,
            onFooItemClick = {},
            onLikeClick = {},
            onRetry = {},
            onSnackbarMessageShown = {}
        )
    }
}

@Preview(name = "Foo List Screen - Success", showBackground = true)
@Composable
fun FooListScreenSuccessPreview() {
    MaterialTheme {
        FooListScreen(
            uiState = FooListUiState.Success(items = sampleItems),
            isOffline = false,
            onFooItemClick = {},
            onLikeClick = {},
            onRetry = {},
            onSnackbarMessageShown = {}
        )
    }
}

@Preview(name = "Foo List Screen - Offline Banner", showBackground = true)
@Composable
fun FooListScreenOfflinePreview() {
    MaterialTheme {
        FooListScreen(
            uiState = FooListUiState.Success(items = sampleItems),
            isOffline = true,
            onFooItemClick = {},
            onLikeClick = {},
            onRetry = {},
            onSnackbarMessageShown = {}
        )
    }
}

@Preview(name = "Foo List Screen - Transient Error Snackbar", showBackground = true)
@Composable
fun FooListScreenSnackbarPreview() {
    MaterialTheme {
        FooListScreen(
            uiState = FooListUiState.Success(
                items = sampleItems,
                snackbarMessage = UserMessage(messageResId = R.string.error_no_internet)
            ),
            isOffline = false,
            onFooItemClick = {},
            onLikeClick = {},
            onRetry = {},
            onSnackbarMessageShown = {}
        )
    }
}

@Preview(name = "Foo List Screen - Error", showBackground = true)
@Composable
fun FooListScreenErrorPreview() {
    MaterialTheme {
        FooListScreen(
            uiState = FooListUiState.Error(messageRes = R.string.error_no_internet),
            isOffline = false,
            onFooItemClick = {},
            onLikeClick = {},
            onRetry = {},
            onSnackbarMessageShown = {}
        )
    }
}

private val sampleItems = listOf(
    FooItem(
        id = "1",
        authorId = "alex",
        createdAt = Clock.System.now(),
        content = "Previewing Return Zero UDF Compose Screen",
        counters = FooCounters(likes = 10, comments = 2),
        actions = FooActions(liked = true)
    ),
    FooItem(
        id = "2",
        authorId = "sam",
        createdAt = Clock.System.now(),
        content = "Offline-first optimistic updates deliver instant UX.",
        counters = FooCounters(likes = 25, comments = 5),
        actions = FooActions(liked = false)
    )
)
```
