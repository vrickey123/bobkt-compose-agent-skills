# Bug-Fix Specification: `:feature:foo-list` Screen & ViewModel Templates (Option A)

> **Target Repository:** `bobkt-compose-agent-skills`  
> **Target Branch:** `fix/foo-list-screen-template-bugs`  
> **Strategy:** **Option A — Clean Non-PTR LCE + `UserMessage` Snackbar alignment**  
> **Scope Boundary:** Modify files **only** inside `bobkt-compose-agent-skills`. Do **not** modify any consuming project files outside this repository.

---

## 1. Architectural Context & Multi-Module Triad Packaging Invariants

`bobkt-compose-agent-skills` models a **multi-module Clean Architecture feature triad** (`:feature:foo-list`, `:feature:foo-list-data`, `:feature:foo-list-api`, plus leaf `:core:*` modules). Do **not** conflate this with a single-module `:app` layout.

### Canonical Two-Pair Split for `:feature:foo-list`

Per [FeatureScaffoldingPromptTemplate.md](../arch-template-driven-agent-framework/assets/FeatureScaffoldingPromptTemplate.md), `:feature:foo-list` intentionally defines two non-overlapping ViewModel/Screen pairings:

| Feature Variant | ViewModel Template | Screen Template | `FooListUiState` Contract |
| :--- | :--- | :--- | :--- |
| **Standard LCE + `UserMessage` Snackbar (Default)** | [FooListViewModelTemplate.md](../ui-viewmodel/assets/FooListViewModelTemplate.md) | [FooListScreenTemplate.md](../ui-screen/assets/FooListScreenTemplate.md) | `Loading` (`data object`), `Success(items, snackbarMessage)`, `Error(messageRes)` |
| **Stale-While-Revalidate + Pull-to-Refresh + `OfflineBanner`** | [FooListPullToRefreshViewModelTemplate.md](../ui-viewmodel/assets/FooListPullToRefreshViewModelTemplate.md) | [FooListScreenStaleWhileRevalidateTemplate.md](../ui-screen/assets/FooListScreenStaleWhileRevalidateTemplate.md) | `Live`, `Cached(items, refreshing, snackbarMessage)`, `Offline`, `Empty` + `isOffline` |

### Multi-Module Package Preservation Rule (CRITICAL)

- **KEEP `package com.example.fooapp.feature.foo_list`** in [FooListScreenTemplate.md](../ui-screen/assets/FooListScreenTemplate.md) and [FooScreenPreviewsTemplate.md](../ui-screen/assets/FooScreenPreviewsTemplate.md).
  - All 6 navigation templates in `app-navigation/assets/` import `com.example.fooapp.feature.foo_list.FooListRoute`.
  - [FooListScreenStaleWhileRevalidateTemplate.md](../ui-screen/assets/FooListScreenStaleWhileRevalidateTemplate.md) imports `com.example.fooapp.feature.foo_list.FooListItemCard`.
  - [scaffold_feature.py](../arch-template-driven-agent-framework/scripts/scaffold_feature.py) maps `package com.example.fooapp.feature.foo_list` → `package {package}` and `package com.example.fooapp.feature.foo_list.ui` → `package {package}.ui`.
- **EXPLICITLY IMPORT** `FooListUiState`, `FooListViewModel`, and `UserMessage` from `com.example.fooapp.feature.foo_list.ui` inside `package com.example.fooapp.feature.foo_list` files (matching [FooListViewModelTemplate.md](../ui-viewmodel/assets/FooListViewModelTemplate.md) and [FooUiStateTemplate.md](../arch-mobile-client-unidirectional-data-flow/assets/FooUiStateTemplate.md)).

```mermaid
flowchart LR
    AppNav[":app\napp-navigation/*\nimports feature.foo_list.FooListRoute"] --> ListScreen

    subgraph FeatureList[":feature:foo-list"]
        ListScreen["FooListScreenTemplate.md\npackage feature.foo_list\nFooListRoute, FooListScreen, FooListItemCard"]
        ListVM["FooListViewModelTemplate.md\npackage feature.foo_list.ui\nFooListViewModel, FooListUiState, UserMessage"]
        SWRScreen["FooListScreenStaleWhileRevalidateTemplate.md\npackage feature.foo_list.ui\nimports feature.foo_list.FooListItemCard"]
        SWRVM["FooListPullToRefreshViewModelTemplate.md\npackage feature.foo_list.ui"]
        ListScreen -->|"imports feature.foo_list.ui.*"| ListVM
        SWRScreen --> SWRVM
        SWRScreen -.->|"reuses FooListItemCard"| ListScreen
    end

    FeatureList --> FeatureApi[":feature:foo-list-api\npackage feature.foo_list.api.*"]
    FeatureList --> CoreUi[":core:ui\npackage core.ui.component.*"]
```

---

## 2. Verified Bug Inventory

| # | Bug / Invariant Violation | Affected File(s) | Root Cause |
| :--- | :--- | :--- | :--- |
| 1 | **Broken ViewModel & `UiState` contract (does not compile)** | [FooListScreenTemplate.md](../ui-screen/assets/FooListScreenTemplate.md) | References non-existent `FooListUiState.Loading.isRefreshing`, `viewModel.isOffline`, `viewModel::onLikeClicked`, and `viewModel::onRefresh`. `FooListViewModelTemplate.md` defines `data object Loading`, `Success(items, snackbarMessage)`, `Error(messageRes)`, `onLike`, and `onSnackbarMessageShown` (without `isOffline` or PTR). |
| 2 | **Pull-to-refresh unmounts `LazyColumn`** | [FooListScreenTemplate.md](../ui-screen/assets/FooListScreenTemplate.md) | `PullToRefreshBox(isRefreshing = uiState is FooListUiState.Loading && uiState.isRefreshing)` switches out of `Success` during refresh, unmounting `LazyColumn` and destroying scroll position. PTR belongs in `FooListScreenStaleWhileRevalidateTemplate.md`. |
| 3 | **Un-hoisted `rememberLazyListState()`** | [FooListScreenTemplate.md](../ui-screen/assets/FooListScreenTemplate.md), [FooListScreenStaleWhileRevalidateTemplate.md](../ui-screen/assets/FooListScreenStaleWhileRevalidateTemplate.md) | `rememberLazyListState()` is called inside the `Success` branch / `FooListItemsContent`, causing transient state transitions to dispose scroll state and jump to top. |
| 4 | **Missing `UserMessage` snackbar handling** | [FooListScreenTemplate.md](../ui-screen/assets/FooListScreenTemplate.md) | `FooListUiState.Success.snackbarMessage` and `onSnackbarMessageShown(messageId)` from [snackbar_user_message_pattern.md](../ui-viewmodel/references/snackbar_user_message_pattern.md) are never observed or cleared. |
| 5 | **Active `verify_skills.py` Rule 16 failure** | [FooListScreenTemplate.md](../ui-screen/assets/FooListScreenTemplate.md) | `python3 arch-testing-strategies/scripts/verify_skills.py --skill ui-screen` fails because `FooListItemCard` lacks a dedicated `@Preview` inside the template file. |
| 6 | **Outer card padding baked into reusable card** | [FooListScreenTemplate.md](../ui-screen/assets/FooListScreenTemplate.md), [FooListScreenStaleWhileRevalidateTemplate.md](../ui-screen/assets/FooListScreenStaleWhileRevalidateTemplate.md) | `FooListItemCard` hardcodes `.padding(horizontal = 16.dp, vertical = 8.dp)` (causing double 16dp vertical gaps and poor card reusability) instead of letting parent `LazyColumn` own `contentPadding` and `verticalArrangement`. |
| 7 | **Downstream preview, test, doc & scaffolder drift** | [FooScreenPreviewsTemplate.md](../ui-screen/assets/FooScreenPreviewsTemplate.md), [ComposeUiTestTemplate.md](../arch-testing-strategies/assets/ComposeUiTestTemplate.md), [ViewModelCoroutinesTestTemplate.md](../arch-testing-strategies/assets/ViewModelCoroutinesTestTemplate.md), [ui-screen/SKILL.md](../ui-screen/SKILL.md), [ui-screen/references/documentation.md](../ui-screen/references/documentation.md), [references/documentation.md](../references/documentation.md), [scaffold_feature.py](../arch-template-driven-agent-framework/scripts/scaffold_feature.py) | Previews & VM tests still assert `FooListUiState.Loading(isRefreshing = false)` / `syncErrorRes`; `ComposeUiTestTemplate.md` has inverted package imports (`FooListUiState` vs `FooListItemCard`) and missing `FooItem.createdAt`; `scaffold_feature.py` pairs `FooListViewModelTemplate_MVVM.md` with `FooListScreenTemplate.md` and lacks `.ui.` import rewriting. |
| 8 | **Missing in-flight refresh concurrency guard (`refreshJob`)** | [FooListViewModelTemplate.md](../ui-viewmodel/assets/FooListViewModelTemplate.md), [FooListPullToRefreshViewModelTemplate.md](../ui-viewmodel/assets/FooListPullToRefreshViewModelTemplate.md) | Overlapping `onRefresh()` calls (rapid Retry taps or `.onStart` + manual pull-to-refresh) can fire duplicate HTTP requests, race on `_userMessage` (stale error clobbering newer success), and in PTR ViewModels let call #1's `finally { isRefreshing = false }` clear the spinner while call #2 is still in flight. |

---

## 3. File-by-File Remediation Instructions

### 3.1 `ui-screen/assets/FooListScreenTemplate.md`

Replace the template content with the clean Option A LCE + `UserMessage` Snackbar screen below:
- Keeps `package com.example.fooapp.feature.foo_list` and explicitly imports `FooListUiState` and `FooListViewModel` from `com.example.fooapp.feature.foo_list.ui`.
- Removes `PullToRefreshBox`, `isOffline`, `OfflineBanner`, and `ExperimentalMaterial3Api` (all belong to [FooListScreenStaleWhileRevalidateTemplate.md](../ui-screen/assets/FooListScreenStaleWhileRevalidateTemplate.md)).
- Wires `viewModel::onLike`, `viewModel::onRefresh` (for `ErrorState(onRetry = onRetry)`), and `viewModel::onSnackbarMessageShown`.
- Hoists `val listState = rememberLazyListState()` above `when (uiState)`.
- Consumes `(uiState as? FooListUiState.Success)?.snackbarMessage` via `LaunchedEffect(snackbarMessage?.id)` + `SnackbarHost` inside the root `Box` (no nested `Scaffold`).
- Moves outer padding/spacing to `LazyColumn(contentPadding = PaddingValues(horizontal = 16.dp, vertical = 8.dp), verticalArrangement = Arrangement.spacedBy(12.dp))`.
- Adds a dedicated `@Preview` for `FooListItemCard` to satisfy `verify_skills.py` Rule 16.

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
import com.example.fooapp.feature.foo_list.api.model.FooActions
import com.example.fooapp.feature.foo_list.api.model.FooCounters
import com.example.fooapp.feature.foo_list.api.model.FooItem
import com.example.fooapp.feature.foo_list.ui.FooListUiState
import com.example.fooapp.feature.foo_list.ui.FooListViewModel
import kotlinx.datetime.Clock

/**
 * Stateful Route Composable (Google Now in Android pattern).
 * Injects [FooListViewModel], collects LCE [FooListUiState] with lifecycle awareness,
 * and hoists user & navigation callbacks.
 *
 * For pull-to-refresh + persistent OfflineBanner stale-while-revalidate feeds,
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

    FooListScreen(
        uiState = uiState,
        onFooItemClick = onFooItemClick,
        onLikeClick = viewModel::onLike,
        onRetry = viewModel::onRefresh,
        onSnackbarMessageShown = viewModel::onSnackbarMessageShown,
        modifier = modifier
    )
}

/**
 * Stateless Screen Composable for standard LCE list screens (without pull-to-refresh).
 * Pure visual function of immutable [FooListUiState] and hoisted callbacks.
 * Note: Does NOT declare a Scaffold because root AppNav owns the single Scaffold;
 * transient UserMessage errors render via an overlaid [SnackbarHost].
 */
@Composable
fun FooListScreen(
    uiState: FooListUiState,
    onFooItemClick: (String) -> Unit,
    onLikeClick: (String) -> Unit,
    onRetry: () -> Unit,
    onSnackbarMessageShown: (Long) -> Unit = {},
    modifier: Modifier = Modifier
) {
    val listState = rememberLazyListState()
    val snackbarHostState = remember { SnackbarHostState() }

    val snackbarMessage = (uiState as? FooListUiState.Success)?.snackbarMessage
    val messageText = snackbarMessage?.let { stringResource(it.messageResId) }

    LaunchedEffect(snackbarMessage?.id) {
        if (snackbarMessage != null && messageText != null) {
            snackbarHostState.showSnackbar(messageText)
            onSnackbarMessageShown(snackbarMessage.id)
        }
    }

    Box(modifier = modifier.fillMaxSize()) {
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

---

### 3.2 `ui-screen/assets/FooListScreenStaleWhileRevalidateTemplate.md`

Because `FooListItemCard` no longer hardcodes outer `.padding(horizontal = 16.dp, vertical = 8.dp)`:
1. Hoist `val listState = rememberLazyListState()` inside `FooListStaleWhileRevalidateScreen` above `when (uiState)` and pass `listState: LazyListState` into `FooListItemsContent`.
2. Add `contentPadding = PaddingValues(horizontal = 16.dp, vertical = 8.dp)` and `verticalArrangement = Arrangement.spacedBy(12.dp)` to `LazyColumn` inside `FooListItemsContent` (add `Arrangement`, `PaddingValues`, `LazyListState` imports).
3. Keep `package com.example.fooapp.feature.foo_list.ui` and `import com.example.fooapp.feature.foo_list.FooListItemCard` intact.

---

### 3.3 `ui-viewmodel/assets/FooListViewModelTemplate.md` (No Pull-to-Refresh Spinner)

Expose `fun onRefresh()` (reused by `.onStart` and bound to `ErrorState(onRetry = viewModel::onRefresh)` in `FooListRoute`) guarded by `private var refreshJob: Job? = null` (`if (refreshJob?.isActive == true) return`) alone—since this non-PTR ViewModel has no `isRefreshing` spinner flag:

```diff
+import kotlinx.coroutines.Job
 import kotlinx.coroutines.flow.MutableStateFlow
 ...
     private var initialRefresh = true
+    private var refreshJob: Job? = null
     private val _userMessage = MutableStateFlow<UserMessage?>(null)
 ...
         .onStart {
             if (initialRefresh) {
                 initialRefresh = false
-                viewModelScope.launch {
-                    when (val result = refreshFooItems()) {
-                        is Result.Success -> _userMessage.value = null
-                        is Result.Error -> _userMessage.value = UserMessage(
-                            messageResId = result.error.toStringRes()
-                        )
-                    }
-                }
+                onRefresh()
             }
         }
         .stateIn(
             scope = viewModelScope,
             started = SharingStarted.WhileSubscribed(5_000),
             initialValue = FooListUiState.Loading,
         )

+    fun onRefresh() {
+        if (refreshJob?.isActive == true) return
+        refreshJob = viewModelScope.launch {
+            when (val result = refreshFooItems()) {
+                is Result.Success -> _userMessage.value = null
+                is Result.Error -> _userMessage.value = UserMessage(
+                    messageResId = result.error.toStringRes()
+                )
+            }
+        }
+    }
```

---

### 3.3b `ui-viewmodel/assets/FooListPullToRefreshViewModelTemplate.md` (With Pull-to-Refresh Spinner)

Use **both** `refreshJob?.isActive == true` (concurrency guard) **and** `try { ... } finally { isRefreshing = false }` (UI spinner cleanup) together:

| Mechanism | Responsibility | Why Both Are Required Here |
| :--- | :--- | :--- |
| **`if (refreshJob?.isActive == true) return`** | **Execution / concurrency guard** | Drops overlapping `onRefresh()` calls synchronously (even before a queued `launch` body runs on `StandardTestDispatcher`), preventing duplicate requests and out-of-order completion. |
| **`try { ... } finally { isRefreshing = false }`** | **UI state cleanup** | Guarantees `isRefreshing` resets to `false` on success, failure, or cancellation without a first overlapping coroutine clearing the spinner while a second is still in flight. |

```diff
+import kotlinx.coroutines.Job
 import kotlinx.coroutines.flow.MutableStateFlow
 ...
     private var initialRefresh = true
+    private var refreshJob: Job? = null
     private val _localState = MutableStateFlow(LocalState())
 ...
     fun onRefresh() {
-        viewModelScope.launch {
+        if (refreshJob?.isActive == true) return
+        refreshJob = viewModelScope.launch {
             _localState.update { it.copy(isRefreshing = true) }
             try {
                 // Returns typed Result; map any DataError.Network to localized UserMessage
                 when (val result = refreshFooItemsUseCase()) {
                     is Result.Success -> Unit
                     is Result.Error -> _localState.update {
                         it.copy(userMessage = UserMessage(messageResId = result.error.toStringRes()))
                     }
                 }
             } finally {
                 // Always reset refreshing state while letting CancellationException propagate
                 _localState.update { it.copy(isRefreshing = false) }
             }
         }
     }
```

---

### 3.3c `[NEW]` `ui-viewmodel/assets/FooListViewModelTemplate_NetworkOnly.md` (Network-Only: Simple Retry-Button UX)

Create a new template at `ui-viewmodel/assets/FooListViewModelTemplate_NetworkOnly.md` for network-only list features (no Room / L2 cache, no pull-to-refresh). Keeps `FooListUiState` **100% identical** to [FooListViewModelTemplate.md](../ui-viewmodel/assets/FooListViewModelTemplate.md) and [FooUiStateTemplate.md](../arch-mobile-client-unidirectional-data-flow/assets/FooUiStateTemplate.md) (no `isRefreshing` flag), while giving `onRefresh()` a concise ~10-line Retry-button implementation guarded by `refreshJob?.isActive == true`. *(For pull-to-refresh feeds, use [FooListPullToRefreshViewModelTemplate.md](../ui-viewmodel/assets/FooListPullToRefreshViewModelTemplate.md).)*

```kotlin
package com.example.fooapp.feature.foo_list.ui

import androidx.annotation.StringRes
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.fooapp.core.ui.error.toStringRes
import com.example.fooapp.core.utils.Result
import com.example.fooapp.feature.foo_list.api.model.FooActionKind
import com.example.fooapp.feature.foo_list.api.model.FooItem
import com.example.fooapp.feature.foo_list.api.usecase.PerformFooActionUseCase
import com.example.fooapp.feature.foo_list.api.usecase.RefreshFooItemsUseCase
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.Job
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.onStart
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import java.util.UUID
import javax.inject.Inject

data class UserMessage(
    val id: Long = UUID.randomUUID().mostSignificantBits,
    @StringRes val messageResId: Int,
)

sealed interface FooListUiState {
    data object Loading : FooListUiState
    data class Success(
        val items: List<FooItem>,
        val snackbarMessage: UserMessage? = null,
    ) : FooListUiState
    data class Error(@StringRes val messageRes: Int) : FooListUiState
}

/**
 * Network-only MVVM List ViewModel (no Room / L2 cache, no pull-to-refresh).
 * Replaces `observeFooItems()` from `FooListViewModelTemplate.md` with a private [_uiState]
 * [MutableStateFlow], supports Error Retry via [onRefresh] guarded by [refreshJob] (where the
 * network-only [RefreshFooItemsUseCase] returns `Result<List<FooItem>, DataError.Network>` from
 * `fooItemsRepository.refresh()`), and shares the exact same [_userMessage], [onLike], and
 * [onSnackbarMessageShown] implementation.
 *
 * Omit [performFooAction] and [onLike] for read-only screens.
 */
@HiltViewModel
class FooListViewModelNetworkOnly @Inject constructor(
    private val refreshFooItems: RefreshFooItemsUseCase,
    private val performFooAction: PerformFooActionUseCase, // Omit for read-only screens
) : ViewModel() {

    private var initialRefresh = true
    private var refreshJob: Job? = null
    private val _userMessage = MutableStateFlow<UserMessage?>(null)

    private val _uiState = MutableStateFlow<FooListUiState>(FooListUiState.Loading)
    val uiState: StateFlow<FooListUiState> = combine(
        _uiState,
        _userMessage,
    ) { state, userMessage ->
        when (state) {
            is FooListUiState.Success -> state.copy(snackbarMessage = userMessage)
            else -> state
        }
    }
        .onStart {
            if (initialRefresh) {
                initialRefresh = false
                onRefresh()
            }
        }
        .stateIn(
            scope = viewModelScope,
            started = SharingStarted.WhileSubscribed(5_000),
            initialValue = FooListUiState.Loading,
        )

    fun onRefresh() {
        if (refreshJob?.isActive == true) return
        refreshJob = viewModelScope.launch {
            _uiState.update { FooListUiState.Loading }
            when (val result = refreshFooItems()) {
                is Result.Success -> {
                    _userMessage.value = null
                    _uiState.update { FooListUiState.Success(items = result.data) }
                }
                is Result.Error -> _uiState.update {
                    FooListUiState.Error(messageRes = result.error.toStringRes())
                }
            }
        }
    }

    // Identical to FooListViewModelTemplate.md (omit for read-only network screens)
    fun onLike(itemId: String) {
        viewModelScope.launch {
            when (val result = performFooAction(itemId, FooActionKind.LIKE)) {
                is Result.Success -> Unit
                is Result.Error -> _userMessage.value = UserMessage(
                    messageResId = result.error.toStringRes()
                )
            }
        }
    }

    fun onSnackbarMessageShown(messageId: Long) {
        _userMessage.update { current -> if (current?.id == messageId) null else current }
    }
}
```

---

### 3.3d Narrow `verify_skills.py` Rule 17 — Atomic `MutableStateFlow` Read-Modify-Write Invariant

Add **Rule 17** to [verify_skills.py](../arch-testing-strategies/scripts/verify_skills.py) inside `verify_architectural_rules(...)` to catch non-atomic read-modify-write mutations on `MutableStateFlow.value` (such as `_localState.value = _localState.value.copy(...)`, `_items.value = _items.value + item`, or `_count.value += 1`) while allowing already-atomic unconditional replacements (such as `_userMessage.value = null`, `_userMessage.value = UserMessage(...)`, or `l1.value = result`):

1. **Scope:** Check Kotlin code blocks in skill **asset templates** (`md_file.parent.name == "assets"` and not `md_file.name.endswith("Test.md")`), skipping `references/` docs so intentional `// Avoid:` anti-pattern examples in [state_combining_patterns.md](../ui-viewmodel/references/state_combining_patterns.md) do not false-positive. Also apply the same check to consuming project `*ViewModel.kt` files (excluding `build/` and `agents/skills/`).
2. **Detection regexes (on non-comment lines):**
   - Self-referential read-modify-write: `r"\b([a-zA-Z_][a-zA-Z0-9_]*)\.value\s*=\s*[^\n]*\b\1\.value\b"`
   - Compound assignment on `.value`: `r"\b([a-zA-Z_][a-zA-Z0-9_]*)\.value\s*(?:\+=|-=|\*=|/=)"`
3. **Failure message:** Instruct the author/agent to replace `<var>.value = <var>.value...` with atomic `<var>.update { ... }`.
4. **Unit test in [test_harness.py](../tests/test_harness.py):** Add a unit test verifying Rule 17:
   - **Fails** on `_localState.value = _localState.value.copy(isRefreshing = true)` and `_count.value += 1`.
   - **Passes** on `_localState.update { it.copy(isRefreshing = true) }` and `_userMessage.value = null`.

---

### 3.3e `verify_skills.py` Rule 18 — ViewModel Backing `MutableStateFlow` Naming, Visibility & Placement Invariant

Add **Rule 18** to [verify_skills.py](../arch-testing-strategies/scripts/verify_skills.py) inside `verify_architectural_rules(...)` to enforce Kotlin's backing-property convention for ViewModel `MutableStateFlow` fields:

1. **Scope:** Check ViewModel asset templates (`md_file.parent.name == "assets"` and `"ViewModel" in md_file.name` and not `md_file.name.endswith("Test.md")`) and consuming project `*ViewModel.kt` files (excluding `build/`, `agents/skills/`, and `*Test.kt`).
2. **Visibility & underscore-prefix check:**
   - Match `MutableStateFlow` property declarations:
     `r"^\s*(?:(private|internal|protected|public)\s+)?val\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*(?::\s*MutableStateFlow\b[^=]*)?=\s*MutableStateFlow\b"`
   - Require visibility to be `private` **and** the property name to start with `_` (e.g., `_uiState`, `_userMessage`, `_localState`, `_state`).
3. **Adjacent placement check:**
   - Whenever a ViewModel declares both `private val _<name> = MutableStateFlow(...)` and a matching public `val <name>: StateFlow<...>` (e.g., `_uiState` + `uiState` or `_state` + `state`), require that `val <name>` is the immediately following non-blank, non-comment declaration directly below `private val _<name>` (no other properties/methods between them).
4. **Unit test in [test_harness.py](../tests/test_harness.py):** Add a unit test verifying Rule 18:
   - **Fails** on `private val uiState = MutableStateFlow(...)`, `val uiState = MutableStateFlow(...)`, and `_uiState` separated from `val uiState` by another property (e.g., `_userMessage` placed between `_uiState` and `uiState`).
   - **Passes** on `private val _uiState = MutableStateFlow(...)` immediately followed by `val uiState: StateFlow<...>` (and helper flows like `private val _userMessage = MutableStateFlow(...)` with no paired public `val userMessage`).

---

### 3.4 `arch-mobile-client-unidirectional-data-flow/assets/FooUiStateTemplate.md`

Align with [FooListViewModelTemplate.md](../ui-viewmodel/assets/FooListViewModelTemplate.md) by adding `UserMessage` and default `snackbarMessage: UserMessage? = null` on `FooListUiState.Success` (keeps [FooListViewModelTemplate_MVVM.md](../arch-mobile-client-unidirectional-data-flow/assets/FooListViewModelTemplate_MVVM.md)'s `FooListUiState.Success(result.data)` 100% source-compatible):

```kotlin
package com.example.fooapp.feature.foo_list.ui

import androidx.annotation.StringRes
import com.example.fooapp.feature.foo_list.api.model.FooItem
import java.util.UUID

data class UserMessage(
    val id: Long = UUID.randomUUID().mostSignificantBits,
    @StringRes val messageResId: Int,
)

sealed interface FooListUiState {
    data object Loading : FooListUiState
    data class Success(
        val items: List<FooItem>,
        val snackbarMessage: UserMessage? = null,
    ) : FooListUiState
    data class Error(@StringRes val messageRes: Int) : FooListUiState
}
```

---

### 3.4b `arch-mobile-client-unidirectional-data-flow/assets/FooListViewModelTemplate_MVVM.md` & `FooListScreenTemplate_MVVM.md`

Give all four `:feature:foo-list` ViewModel templates distinct class names (`FooListViewModel`, `FooListPullToRefreshViewModel`, `FooListViewModelNetworkOnly`, `FooListViewModelMvvmBasic`):

1. In [FooListViewModelTemplate_MVVM.md](../arch-mobile-client-unidirectional-data-flow/assets/FooListViewModelTemplate_MVVM.md) (L23):
   ```diff
    @HiltViewModel
   -class FooListViewModel @Inject constructor(
   +class FooListViewModelMvvmBasic @Inject constructor(
        observeFooItems: ObserveFooItemsUseCase,
        private val refreshFooItems: RefreshFooItemsUseCase,
        private val performFooAction: PerformFooActionUseCase,
    ) : ViewModel() {
   ```
2. In [FooListScreenTemplate_MVVM.md](../arch-mobile-client-unidirectional-data-flow/assets/FooListScreenTemplate_MVVM.md) (L30):
   - Add `import com.example.fooapp.feature.foo_list.FooListViewModelMvvmBasic` and update `fun FooListScreen(vm: FooListViewModelMvvmBasic = hiltViewModel())`.
   - *(Note: `scaffold_feature.py` is already switched to `ui-viewmodel/assets/FooListViewModelTemplate.md` in Section 3.9, so no scaffolder conflict is introduced.)*

---

### 3.5 `ui-screen/assets/FooScreenPreviewsTemplate.md`

- Keep `package com.example.fooapp.feature.foo_list` (matching `FooListScreenTemplate.md`).
- Add `import com.example.fooapp.feature.foo_list.ui.FooListUiState` and `import com.example.fooapp.feature.foo_list.ui.UserMessage`.
- Replace `FooListUiState.Loading(isRefreshing = false)` with `FooListUiState.Loading`.
- Update all `FooListScreen(...)` invocations to the new signature: `(uiState, onFooItemClick, onLikeClick, onRetry, onSnackbarMessageShown)` — remove `isOffline` and `onRefresh`.
- Replace `FooListScreenOfflinePreview` with:
  - `FooListScreenSuccessPreview` (`FooListUiState.Success(items = sampleItems)`)
  - `FooListScreenSnackbarPreview` (`FooListUiState.Success(items = sampleItems, snackbarMessage = UserMessage(messageResId = R.string.error_no_internet))`)
  *(Offline banner previews remain in [FooScreenPreviewsStaleWhileRevalidateTemplate.md](../ui-screen/assets/FooScreenPreviewsStaleWhileRevalidateTemplate.md).)*

---

### 3.6 `arch-testing-strategies/assets/ComposeUiTestTemplate.md`

- Keep `package com.example.fooapp.feature.foo_list.ui`.
- Fix inverted imports for the multi-module triad:
  - Remove erroneous `import com.example.fooapp.feature.foo_list.FooListUiState` (`FooListUiState` and `UserMessage` live in `com.example.fooapp.feature.foo_list.ui`, the test's own package).
  - Replace `import com.example.fooapp.feature.foo_list.ui.FooListItemCard` with `import com.example.fooapp.feature.foo_list.FooListItemCard`.
  - Keep `import com.example.fooapp.feature.foo_list.FooListScreen`.
  - Add `import com.example.fooapp.core.ui.R` and `import kotlinx.datetime.Clock`.
- Add `createdAt = Clock.System.now()` to `sampleItem` to match [FooItemTemplate.md](../data-model/assets/FooItemTemplate.md).
- Replace `offlineBanner_isDisplayedWhenIsOfflineIsTrue` (already covered in [ComposeUiTestStaleWhileRevalidateTemplate.md](../arch-testing-strategies/assets/ComposeUiTestStaleWhileRevalidateTemplate.md)) with two tests covering the updated `FooListScreen` contract:
  1. `errorState_clickingRetryInvokesOnRetry`: renders `FooListScreen(uiState = FooListUiState.Error(R.string.error_no_internet), onFooItemClick = {}, onLikeClick = {}, onRetry = { retried = true })`, clicks `"Retry"`, and asserts `retried == true`.
  2. `successStateWithSnackbar_invokesOnSnackbarMessageShown`: renders `FooListScreen(uiState = FooListUiState.Success(items = listOf(sampleItem), snackbarMessage = UserMessage(id = 42L, messageResId = R.string.error_server)), ...)`, advances `mainClock` by `5_000` + `waitForIdle()`, and asserts `listOf(42L)` was reported.

---

### 3.7 `arch-testing-strategies/assets/ViewModelCoroutinesTestTemplate.md`

Align with [FooListViewModelTemplate.md](../ui-viewmodel/assets/FooListViewModelTemplate.md) (no `NetworkObserver` / `isOffline` — those are tested in [ViewModelCoroutinesTestStaleWhileRevalidateTemplate.md](../arch-testing-strategies/assets/ViewModelCoroutinesTestStaleWhileRevalidateTemplate.md)):
- Construct `FooListViewModel(observeFooItems = observeUseCase, refreshFooItems = refreshUseCase, performFooAction = performUseCase)`.
- Replace `assertEquals(FooListUiState.Loading(isRefreshing = false), states.first())` with `assertEquals(FooListUiState.Loading, states.first())`.
- Update `onRefresh_whenNetworkFails_keepsCachedItemsAndSurfacesSyncError` (or rename to `onRefresh_whenNetworkFails_keepsCachedItemsAndEmitsUserMessage`):
  - **Call `advanceUntilIdle()` after subscribing to `uiState`** so the `.onStart` initial refresh completes cleanly before setting `fakeRepository.refreshResult = Result.Error(...)` and calling `viewModel.onRefresh()` (otherwise `refreshJob?.isActive == true` deduplicates the second call).
  - Assert `val state = states.last() as FooListUiState.Success`, `assertEquals(cachedItems, state.items)`, `assertEquals(R.string.error_no_internet, state.snackbarMessage?.messageResId)`.
  - Also assert `viewModel.onSnackbarMessageShown(state.snackbarMessage!!.id)` clears `snackbarMessage` to `null` (and calling with a stale ID does not clear a newer `UserMessage`).
- Add `onRefresh_whileRefreshInFlight_ignoresDuplicateCall()` verifying that invoking `viewModel.onRefresh()` twice while a refresh is queued/in-flight (e.g., before `advanceUntilIdle()` or behind a `CompletableDeferred` gate) only invokes `refresh()` once.
- Update `onLikeClicked_delegatesDirectlyToUseCase` → `onLike_delegatesDirectlyToUseCase` calling `viewModel.onLike(itemId = "item-1")`.
- Remove `FakeNetworkObserver` and `isOffline_reflectsNetworkObserverChanges`.
- Supply required `FooItem` fields (`createdAt = Clock.System.now()`, `content`, `counters`, `actions`) via a small `sampleItem(...)` helper so the test compiles cleanly.
- Maintain complete coverage of `Loading`, `Success`, and `Error` (`verify_skills.py::verify_viewmodel_uistate_test_coverage`).

---

### 3.7b `arch-testing-strategies/assets/ViewModelCoroutinesTestStaleWhileRevalidateTemplate.md`

Align with the `refreshJob` guard added in Section 3.3b:
- In `onRefresh_whenNetworkFails_mapsErrorViaToStringRes_andClearsByMessageId`, call `advanceUntilIdle()` right after subscribing to `uiState` (before setting `fakeRepository.refreshResult = Result.Error(DataError.Network.SERVER_ERROR)` and calling `viewModel.onRefresh()`) so `.onStart`'s initial refresh settles first.
- Add `onRefresh_whileRefreshInFlight_ignoresDuplicateCall()` using `val refreshGate = CompletableDeferred<Unit>()` (`fakeRepository.onRefreshHook = { refreshGate.await() }`): drain `.onStart` first with `advanceUntilIdle()`, install `refreshGate`, call `viewModel.onRefresh()` twice while gated, confirm `FooListUiState.Cached(items = sampleItems, refreshing = true)`, complete `refreshGate`, call `advanceUntilIdle()`, and assert `FooListUiState.Live(items = sampleItems)` with only 1 additional refresh invocation (`refreshCallCount` incremented by 1).

---

### 3.8 Documentation Alignment

Update descriptions to reflect the clean Option A split (LCE + `UserMessage` snackbar in `FooListScreenTemplate.md`; PTR + `OfflineBanner` in `FooListScreenStaleWhileRevalidateTemplate.md`):
1. [ui-screen/SKILL.md](../ui-screen/SKILL.md): Update the `FooListScreenTemplate.md` bullet under `## Code Templates & Assets` (remove "pull-to-refresh", mention LCE `LazyColumn` + `UserMessage` snackbar).
2. [ui-screen/references/documentation.md](../ui-screen/references/documentation.md):
   - Update `FooListScreen` row in `## Public API` table to `uiState: FooListUiState, onFooItemClick: (String) -> Unit, onLikeClick: (String) -> Unit, onRetry: () -> Unit, onSnackbarMessageShown: (Long) -> Unit = {}, modifier: Modifier = Modifier`.
   - Update `FooListUiState` schema table: replace `FooListUiState.Success.isOffline` with `FooListUiState.Success.snackbarMessage` (`UserMessage?`, default `null`).
3. [references/documentation.md](../references/documentation.md): Update the `FooListScreenTemplate.md` row in `### Anatomy of a "Foo" Template in Action` (remove "with pull-to-refresh", describe standard LCE screen with `UserMessage` snackbar, stable `LazyColumn` keys, hoisted callbacks, and zero nested `Scaffold`).
4. Register the new `ui-viewmodel/assets/FooListViewModelTemplate_NetworkOnly.md` template across:
   - [README.md](../README.md): Add a bullet entry for `FooListViewModelTemplate_NetworkOnly.md` linking to `ui-viewmodel/assets/FooListViewModelTemplate_NetworkOnly.md` under `:feature:foo-list` in `## Template Classes & Composables` (required by `verify_skills.py --readme` and `tests/test_harness.py`).
   - [ui-viewmodel/SKILL.md](../ui-viewmodel/SKILL.md): Add `FooListViewModelTemplate_NetworkOnly.md` under `## Code Templates & Assets` noting it is a network-only LCE ViewModel with Error Retry (`onRefresh()` + `refreshJob`) and no Room/L2 persistence.
   - [ui-viewmodel/references/documentation.md](../ui-viewmodel/references/documentation.md): Link `../assets/FooListViewModelTemplate_NetworkOnly.md`.

---

### 3.9 `arch-template-driven-agent-framework/scripts/scaffold_feature.py`

Ensure `:feature:*-list` scaffolding produces 100% compilable Kotlin files without duplicate `FooListUiState` declarations:
1. In `substitute_template(...)`, add `.ui.` import substitution:
   ```python
   res = re.sub(
       r"import com\.example\.fooapp\.feature\.foo_list\.ui\.",
       f"import {package}.ui.",
       res,
   )
   ```
2. In Stage 4 (`:feature:*-list`, around lines 2149–2175):
   - Continue generating `{Pascal}ListUiState.kt` from [FooUiStateTemplate.md](../arch-mobile-client-unidirectional-data-flow/assets/FooUiStateTemplate.md) (which now includes `UserMessage` + `snackbarMessage`).
   - Switch `vm_tmpl` from `FooListViewModelTemplate_MVVM.md` to [ui-viewmodel/assets/FooListViewModelTemplate.md](../ui-viewmodel/assets/FooListViewModelTemplate.md) and strip the inline `data class UserMessage(...)` and `sealed interface FooListUiState { ... }` blocks (retaining package, imports, KDoc, and `@HiltViewModel class FooListViewModel`) before writing `{Pascal}ListViewModel.kt`, so `{Pascal}ListUiState.kt` remains the single declaration and `{Pascal}ListScreen.kt` resolves `viewModel::onLike`, `viewModel::onRefresh`, and `viewModel::onSnackbarMessageShown`.
   - Keep generated file paths unchanged (`feature/{kebab}-list/src/main/kotlin/{pkg_path}/ui/{Pascal}List{UiState,ViewModel,Screen}.kt`) so [test_harness.py](../tests/test_harness.py) continues to pass.
3. Also verify [FeatureScaffoldingPromptTemplate.md](../arch-template-driven-agent-framework/assets/FeatureScaffoldingPromptTemplate.md) Stage 4 table: update the ViewModel row from `FooListViewModelTemplate_MVVM.md` to `ui-viewmodel/assets/FooListViewModelTemplate.md` while preserving the three `_Pattern ..._` subheadings and both clarification questions asserted by `verify_prompt_scaffolding_patterns`.

---

### 3.10 Chore: Replace Legacy `GetFooItemsUseCase` References

`GetFooItemsUseCaseTemplate.md` does not exist in `domain-usecase/assets/` (list use cases are split into `ObserveFooItemsUseCase` and `RefreshFooItemsUseCase`). Clean up all 5 remaining legacy references:

1. [flowchart_six_stage_compilation_workflow.md](../arch-template-driven-agent-framework/assets/flowchart_six_stage_compilation_workflow.md) (L22): Replace `(GetFooItemsUseCase, PerformFooActionUseCase)` with `(ObserveFooItemsUseCase, RefreshFooItemsUseCase, PerformFooActionUseCase)`.
2. [MultiModuleProjectStructureTemplate_Pattern1_Shared-FooItemsRepository.md](../arch-multi-module-project-structure/assets/MultiModuleProjectStructureTemplate_Pattern1_Shared-FooItemsRepository.md) (L41): Replace `├── GetFooItemsUseCase      # UseCase (pure Kotlin)` with:
   - `├── ObserveFooItemsUseCase  # Reactive stream UseCase (pure Kotlin)`
   - `├── RefreshFooItemsUseCase  # List refresh UseCase (pure Kotlin)`
3. [MultiModuleProjectStructureTemplate_Pattern2_Separate-FooDetailItemsRepository.md](../arch-multi-module-project-structure/assets/MultiModuleProjectStructureTemplate_Pattern2_Separate-FooDetailItemsRepository.md) (L41): Same replacement (`ObserveFooItemsUseCase` + `RefreshFooItemsUseCase`).
4. [arch-mobile-system-design/references/documentation.md](../arch-mobile-system-design/references/documentation.md) (L35 & L79):
   - L35: Replace `GetFooItemsUseCase` with `ObserveFooItemsUseCase`, `RefreshFooItemsUseCase`.
   - L79: Update the Cold Start step to observe a cached `Flow` via `ObserveFooItemsUseCase` and trigger initial background sync via `RefreshFooItemsUseCase`.
5. [scaffold_feature.py](../arch-template-driven-agent-framework/scripts/scaffold_feature.py) (L346, L405, L444): Remove the dead `GetFooItemsUseCase` / `getFooItemsUseCase` substitution entries (leaving `ObserveFooItemsUseCase`, `RefreshFooItemsUseCase`, `observeFooItems`, and `refreshFooItems` intact).

---

## 4. Guardrails & Mandatory Cleanup

1. **No nested `Scaffold`** in feature screens (`ui-screen/SKILL.md` Rule 3).
2. **Stable `LazyColumn` keys** (`key = { it.id }`) (`ui-screen/SKILL.md` Rule 2).
3. **No unsafe `as FooListUiState` casts** in ViewModel templates (`verify_skills.py` Rule 13).
4. **Dedicated `@Preview` in `ui-screen` templates containing Card/Component composables** (`verify_skills.py` Rule 16).
5. **Atomic `MutableStateFlow` read-modify-write updates** (`verify_skills.py` Rule 17): never mutate `_x.value = _x.value.copy(...)` or `_x.value += ...`; use `_x.update { ... }`.
6. **ViewModel backing `MutableStateFlow` convention** (`verify_skills.py` Rule 18): every `MutableStateFlow` in a ViewModel must be `private` and underscore-prefixed (`_<name>`), and when paired with a public `val <name>: StateFlow<...>` (e.g., `_uiState` + `uiState`), must sit immediately above it.
7. **Preserve multi-module triad packaging**: `FooListScreenTemplate.md` stays `package com.example.fooapp.feature.foo_list` (do not collapse packages to a single-module `:app` layout).
8. **Mandatory Final Cleanup Before Running Final Verification:**
   - **Delete `docs/FooList_Screen_And_ViewModel_BugFixPlan.md`** after all fixes above are complete and before running the final verification suite and committing.
   - *Why:* Keep the `fix/foo-list-screen-template-bugs` PR clean by removing the temporary handoff spec once all fixes are verified (leaving only the template, test, doc, and scaffolder updates).

---

## 5. Verification Plan (For Executing Agent)

After completing all edits and deleting `docs/FooList_Screen_And_ViewModel_BugFixPlan.md`, run all commands below from the `bobkt-compose-agent-skills` root:

```bash
python3 arch-testing-strategies/scripts/verify_skills.py --skill ui-screen
python3 arch-testing-strategies/scripts/verify_skills.py --skill ui-viewmodel
python3 arch-testing-strategies/scripts/verify_skills.py --skill arch-testing-strategies
python3 arch-testing-strategies/scripts/verify_skills.py --skill arch-mobile-client-unidirectional-data-flow
python3 arch-testing-strategies/scripts/verify_skills.py --skill arch-template-driven-agent-framework
python3 arch-testing-strategies/scripts/verify_skills.py --readme
python3 -m unittest tests/test_harness.py -v
```

### Expected Outcomes
- `verify_skills.py --skill ui-screen`: **0 failures** on `FooListScreenTemplate.md` (Rule 16 preview violation fixed; note pre-existing `FooDetailScreenTemplate*.md` Rule 16 failures are out of scope unless addressed separately).
- `verify_skills.py` on `ui-viewmodel`, `arch-testing-strategies`, `arch-mobile-client-unidirectional-data-flow`, `arch-template-driven-agent-framework`, and `--readme`: **0 failures**.
- `python3 -m unittest tests/test_harness.py -v`: **all unit tests pass** (including `test_readme_templates_all_listed_and_valid`, `test_scaffolder_cli_generates_isolated_list_and_detail_modules`, and the new Rule 17 & Rule 18 unit tests).
- `grep -rn "GetFooItemsUseCase" .`: **0 matches** across `bobkt-compose-agent-skills`.
- Spot-check scaffolded output from `scaffold_feature.py --name Article --package com.example.fooapp.feature.article --output /tmp/article-check --skip-core`: confirm `ArticleListScreen.kt`, `ArticleListViewModel.kt`, and `ArticleListUiState.kt` have matching packages/imports, zero duplicate `ArticleListUiState` declarations, and no leftover `FooListUiState.Loading(isRefreshing = ...)` or `isOffline` calls.
