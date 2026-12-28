```kotlin
package com.example.fooapp.feature.foo_list

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.SnackbarHost
import androidx.compose.material3.SnackbarHostState
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.tooling.preview.Preview
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import coil3.compose.AsyncImage
import com.example.fooapp.core.ui.component.EmptyState
import com.example.fooapp.core.ui.component.EngagementRow
import com.example.fooapp.core.ui.component.ErrorState
import com.example.fooapp.core.ui.component.OfflineBanner
import com.example.fooapp.feature.foo_list.api.model.FooActions
import com.example.fooapp.feature.foo_list.api.model.FooCounters
import com.example.fooapp.feature.foo_list.api.model.FooItem
import com.example.fooapp.feature.foo_list.ui.FooListUiState
import com.example.fooapp.feature.foo_list.ui.FooListViewModel
import kotlinx.datetime.Clock

/**
 * Stateful Route Composable (Google Now in Android pattern).
 * Injects [FooListViewModel], collects LCE [FooListUiState] and [FooListViewModel.isOffline]
 * with lifecycle awareness, and hoists user & navigation callbacks.
 *
 * For pull-to-refresh + discriminated stale-while-revalidate feeds (`Live`, `Cached`, `Offline`, `Empty`),
 * use `FooListScreenStaleWhileRevalidateTemplate.md` paired with
 * `FooListPullToRefreshViewModelTemplate.md`.
 */
@Composable
fun FooListRoute(
    onFooItemClick: (String) -> Unit,
    modifier: Modifier = Modifier,
    viewModel: FooListViewModel = hiltViewModel()
) {
    val uiState by viewModel.uiState.collectAsStateWithLifecycle()
    val isOffline by viewModel.isOffline.collectAsStateWithLifecycle()

    FooListScreen(
        uiState = uiState,
        isOffline = isOffline,
        onFooItemClick = onFooItemClick,
        onLikeClick = viewModel::onLike,
        onRetry = viewModel::onRefresh,
        onSnackbarMessageShown = viewModel::onSnackbarMessageShown,
        modifier = modifier
    )
}

/**
 * Stateless Screen Composable for standard LCE list screens (without pull-to-refresh).
 * Pure visual function of immutable [FooListUiState], [isOffline], and hoisted callbacks.
 * Note: Does NOT declare a Scaffold because root AppNav owns the single Scaffold;
 * persistent connectivity loss renders via [OfflineBanner], while transient UserMessage
 * errors render via an overlaid [SnackbarHost].
 */
@Composable
fun FooListScreen(
    uiState: FooListUiState,
    isOffline: Boolean,
    onFooItemClick: (String) -> Unit,
    onLikeClick: (String) -> Unit,
    onRetry: () -> Unit,
    onSnackbarMessageShown: (Long) -> Unit = {},
    modifier: Modifier = Modifier
) {
    val listState = rememberLazyListState()
    val snackbarHostState = remember { SnackbarHostState() }
    val currentOnSnackbarMessageShown by rememberUpdatedState(onSnackbarMessageShown)

    val snackbarMessage = (uiState as? FooListUiState.Success)?.snackbarMessage
    val messageText = snackbarMessage?.let { stringResource(it.messageResId) }

    LaunchedEffect(snackbarMessage?.id) {
        if (snackbarMessage != null && messageText != null) {
            snackbarHostState.showSnackbar(messageText)
            currentOnSnackbarMessageShown(snackbarMessage.id)
        }
    }

    Box(modifier = modifier.fillMaxSize()) {
        Column(modifier = Modifier.fillMaxSize()) {
            if (isOffline) {
                OfflineBanner()
            }

            when (uiState) {
                is FooListUiState.Loading -> {
                    Box(
                        modifier = Modifier.fillMaxSize(),
                        contentAlignment = Alignment.Center
                    ) {
                        CircularProgressIndicator()
                    }
                }
                is FooListUiState.Success -> {
                    if (uiState.items.isEmpty()) {
                        EmptyState()
                    } else {
                        LazyColumn(
                            state = listState,
                            contentPadding = PaddingValues(horizontal = 16.dp, vertical = 8.dp),
                            verticalArrangement = Arrangement.spacedBy(12.dp),
                            modifier = Modifier.fillMaxSize()
                        ) {
                            items(
                                items = uiState.items,
                                key = { it.id } // Stable key ensures recomposition isolation
                            ) { item ->
                                FooListItemCard(
                                    item = item,
                                    onClick = { onFooItemClick(item.id) },
                                    onLikeClick = { onLikeClick(item.id) }
                                )
                            }
                        }
                    }
                }
                is FooListUiState.Error -> {
                    ErrorState(
                        messageRes = uiState.messageRes,
                        onRetry = onRetry
                    )
                }
            }
        }

        SnackbarHost(
            hostState = snackbarHostState,
            modifier = Modifier.align(Alignment.BottomCenter)
        )
    }
}

/**
 * Material3 Card representing a single item in the list.
 * Conforms to UI Hierarchy Tier 7 (Component / Card).
 * Outer list padding and inter-item spacing are owned by the parent [LazyColumn].
 */
@Composable
fun FooListItemCard(
    item: FooItem,
    onClick: () -> Unit,
    onLikeClick: () -> Unit,
    modifier: Modifier = Modifier
) {
    Card(
        onClick = onClick,
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surfaceVariant
        ),
        shape = MaterialTheme.shapes.medium,
        modifier = modifier.fillMaxWidth()
    ) {
        Column {
            // Layout-shift-free image with reserved aspect ratio (Return Zero DD7)
            if (item.imageUrl != null && item.imageAspectRatio != null) {
                AsyncImage(
                    model = item.imageUrl,
                    contentDescription = null,
                    contentScale = ContentScale.Crop,
                    modifier = Modifier
                        .fillMaxWidth()
                        .aspectRatio(item.imageAspectRatio)
                )
            }

            Column(modifier = Modifier.padding(16.dp)) {
                Text(
                    text = item.authorId,
                    style = MaterialTheme.typography.labelMedium,
                    color = MaterialTheme.colorScheme.secondary
                )
                Spacer(modifier = Modifier.height(4.dp))
                Text(
                    text = item.content,
                    style = MaterialTheme.typography.bodyMedium
                )
                Spacer(modifier = Modifier.height(8.dp))
                EngagementRow(
                    isLiked = item.actions.liked,
                    likeCount = item.counters.likes,
                    onLikeClick = onLikeClick
                )
            }
        }
    }
}

@Preview(showBackground = true)
@Composable
private fun FooListItemCardPreview() {
    MaterialTheme {
        FooListItemCard(
            item = FooItem(
                id = "1",
                authorId = "alex",
                createdAt = Clock.System.now(),
                content = "Offline-first UDF Compose card preview.",
                counters = FooCounters(likes = 12, comments = 3),
                actions = FooActions(liked = true)
            ),
            onClick = {},
            onLikeClick = {}
        )
    }
}
```
