# Plan: Add `UserMessage` Snackbar State to `FooListViewModelTemplate_NetworkOnly.md`

> **Target Repository:** `bobkt-compose-agent-skills`  
> **Target File:** `ui-viewmodel/assets/FooListViewModelTemplate_NetworkOnly.md` (plus aligned `ui-viewmodel` docs)  
> **Status:** Planning / Awaiting decision on `isOffline` (`NetworkObserver`)

---

## 1. Question & Answer

### Question
> I think that `FooListViewModelNetworkOnly` should implement the `userMessage` with a `MutableStateFlow` so that it can drive the Screen Template's snackbar. Does it reuse a Screen template or have its own Screen template?

### Answer
It **reuses [`ui-screen/assets/FooListScreenTemplate.md`](../ui-screen/assets/FooListScreenTemplate.md)** (`FooListScreen`) — it does **not** have its own dedicated Screen template. That is why [`ui-viewmodel/assets/FooListViewModelTemplate_NetworkOnly.md`](../ui-viewmodel/assets/FooListViewModelTemplate_NetworkOnly.md) declares the exact same `UserMessage` and `FooListUiState` (`Loading`, `Success(items, snackbarMessage)`, `Error(messageRes)`).

### How `_userMessage` Fits into `FooListViewModelNetworkOnly`

1. **Combine `_uiState` and `_userMessage`** (placing `private val _userMessage` *above* `private val _uiState` so `_uiState` stays immediately above `val uiState` per `verify_skills.py` Rule 18):
   ```kotlin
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
   ```
2. **Preserve already-loaded items on subsequent `onRefresh()` failures**: Currently `onRefresh()` unconditionally sets `_uiState` to `FooListUiState.Loading` and then `FooListUiState.Error` on failure, so `Success.snackbarMessage` is never reached. If `onRefresh()` only emits `Loading` / `Error` when `_uiState.value !is FooListUiState.Success`, and otherwise keeps existing items while setting `_userMessage.value = UserMessage(messageResId = result.error.toStringRes())`, then refresh failures after an initial load actively drive `FooListScreen`'s `SnackbarHost` (and clear via `onSnackbarMessageShown(messageId: Long)`).
3. **`FooListRoute` caveat**: `FooListRoute` in [`FooListScreenTemplate.md`](../ui-screen/assets/FooListScreenTemplate.md) is wired to `FooListViewModel` (which exposes `viewModel.isOffline` and `viewModel::onLike`). A feature using `FooListViewModelNetworkOnly` reuses the stateless `FooListScreen` composable with its own thin `*Route`, passing `isOffline = false` (or `viewModel.isOffline` if `NetworkObserver` is also added), `onLikeClick = {}`, `onRetry = viewModel::onRefresh`, and `onSnackbarMessageShown = viewModel::onSnackbarMessageShown`.

---

## 2. Open Design Decision

Before executing the edits below, confirm whether `FooListViewModelNetworkOnly` should:

| Option | Connectivity Handling | Tradeoff |
| :--- | :--- | :--- |
| **Option A (Default / Lightweight)** | No `NetworkObserver` injection; thin `*Route` passes `isOffline = false` to `FooListScreen`. | Keeps the network-only template minimal with a single `FetchFooItemsUseCase` dependency (easy manual DI / `AppContainer` usage). |
| **Option B (With `OfflineBanner`)** | Inject `private val networkObserver: NetworkObserver`, expose `val isOffline: StateFlow<Boolean>`, and pass `isOffline = isOffline` in `*Route`. | Displays persistent `OfflineBanner` on network loss even without Room caching, matching `FooListViewModelTemplate.md`. |

---

## 3. File-by-File Implementation Plan

### 3.1 `ui-viewmodel/assets/FooListViewModelTemplate_NetworkOnly.md`

Update `FooListViewModelNetworkOnly` to:
- Add `import kotlinx.coroutines.flow.combine`.
- Declare `private val _userMessage = MutableStateFlow<UserMessage?>(null)` **above** `private val _uiState` (preserving Rule 18 adjacency between `_uiState` and `val uiState`).
- Combine `_uiState` and `_userMessage` in `val uiState: StateFlow<FooListUiState>` so `FooListUiState.Success` carries `snackbarMessage = userMessage`.
- Update `onRefresh()`:
  - Keep `if (refreshJob?.isActive == true) return` concurrency guard.
  - Check `val hasLoadedItems = _uiState.value is FooListUiState.Success`.
  - Only emit `FooListUiState.Loading` when `!hasLoadedItems` (so a refresh after data is already loaded does not wipe the list).
  - On `Result.Success`: clear `_userMessage.value = null` and update `_uiState` to `FooListUiState.Success(items = result.data)`.
  - On `Result.Error`: if `hasLoadedItems`, set `_userMessage.value = UserMessage(messageResId = result.error.toStringRes())` to trigger `FooListScreen`'s snackbar while preserving loaded items; otherwise emit `FooListUiState.Error(messageRes = result.error.toStringRes())`.
- Add `fun onSnackbarMessageShown(messageId: Long)` using atomic `_userMessage.update { current -> if (current?.id == messageId) null else current }` (Rule 17).
- Update KDoc to document `UserMessage` snackbar handling and how a thin `*Route` reuses `FooListScreen`.

#### Target Kotlin Template (Option A — Lightweight)

```kotlin
package com.example.fooapp.feature.foo_list.ui

import androidx.annotation.StringRes
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.fooapp.core.ui.error.toStringRes
import com.example.fooapp.core.utils.DataError
import com.example.fooapp.core.utils.Result
import com.example.fooapp.feature.foo_list.api.model.FooItem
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
 * Network-only fetch contract (lift into `:feature:foo-list-api` in multi-module setups).
 * Distinct from offline-first `RefreshFooItemsUseCase` (`Result<Unit, DataError.Network>`),
 * which writes to Room rather than returning items directly.
 */
fun interface FetchFooItemsUseCase {
    suspend operator fun invoke(): Result<List<FooItem>, DataError.Network>
}

/**
 * Read-only network-only MVVM List ViewModel (no Room / L2 cache, no pull-to-refresh).
 * Triggers a one-shot initial fetch lazily on first UI subscription via [onStart], supports
 * Retry / refresh via [onRefresh] guarded by [refreshJob], and combines transient refresh
 * errors as ID-tagged [UserMessage] snackbars when items are already loaded.
 *
 * Reuses stateless `FooListScreen` from `ui-screen/assets/FooListScreenTemplate.md` via a thin
 * `*Route` (pass `isOffline = false`, `onLikeClick = {}`, `onRetry = viewModel::onRefresh`,
 * and `onSnackbarMessageShown = viewModel::onSnackbarMessageShown`).
 *
 * For mutable screens or offline-first feeds, use `FooListViewModelTemplate.md` or
 * `FooListPullToRefreshViewModelTemplate.md`.
 */
@HiltViewModel
class FooListViewModelNetworkOnly @Inject constructor(
    private val fetchFooItems: FetchFooItemsUseCase,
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
            val hasLoadedItems = _uiState.value is FooListUiState.Success
            if (!hasLoadedItems) {
                _uiState.update { FooListUiState.Loading }
            }
            when (val result = fetchFooItems()) {
                is Result.Success -> {
                    _userMessage.value = null
                    _uiState.update { FooListUiState.Success(items = result.data) }
                }
                is Result.Error -> {
                    if (hasLoadedItems) {
                        _userMessage.value = UserMessage(
                            messageResId = result.error.toStringRes()
                        )
                    } else {
                        _uiState.update {
                            FooListUiState.Error(messageRes = result.error.toStringRes())
                        }
                    }
                }
            }
        }
    }

    fun onSnackbarMessageShown(messageId: Long) {
        _userMessage.update { current -> if (current?.id == messageId) null else current }
    }
}
```

*(If Option B is selected, also inject `private val networkObserver: NetworkObserver`, expose `val isOffline: StateFlow<Boolean>` identical to `FooListViewModelTemplate.md`, guard `.onStart` with `if (networkObserver.isOnline.first())`, and pass `isOffline = isOffline` from `*Route`.)*

---

### 3.2 Documentation Updates

1. [`ui-viewmodel/SKILL.md`](../ui-viewmodel/SKILL.md): Update the `FooListViewModelTemplate_NetworkOnly.md` bullet under `## Code Templates & Assets` to note `UserMessage` snackbar state (`_userMessage` + `onSnackbarMessageShown`) and `FooListScreen` reuse.
2. [`ui-viewmodel/references/state_combining_patterns.md`](../ui-viewmodel/references/state_combining_patterns.md): Update the **Read-only network-only list** row in the Decision Matrix from `Private _uiState + .onStart { onRefresh() }` to `combine(_uiState, _userMessage) + .onStart { onRefresh() }.stateIn(WhileSubscribed(5_000), Loading)`.
3. [`ui-viewmodel/references/snackbar_user_message_pattern.md`](../ui-viewmodel/references/snackbar_user_message_pattern.md): Add `FooListViewModelTemplate_NetworkOnly.md` to the `## References` list.
4. [`ui-viewmodel/references/documentation.md`](../ui-viewmodel/references/documentation.md): Confirm `onSnackbarMessageShown()` (List VMs) covers `FooListViewModelNetworkOnly` and keep total line count $\le$ 160 lines (hard budget: 165 lines).

---

## 4. Guardrails & Cleanup

1. **Rule 17 (Atomic `MutableStateFlow` RMW)**: Use `_userMessage.update { ... }` for conditional clear in `onSnackbarMessageShown`; unconditional `_userMessage.value = null` / `_userMessage.value = UserMessage(...)` replacements are atomic and permitted.
2. **Rule 18 (Backing `MutableStateFlow` placement & naming)**: Both `_userMessage` and `_uiState` must be `private` and `_`-prefixed, and `private val _uiState` must sit **immediately above** `val uiState: StateFlow<FooListUiState>` (with `_userMessage` placed above `_uiState`).
3. **Rule 13 (No unsafe casts)**: Avoid `as FooListUiState` casts inside `combine`.
4. **Optional post-implementation cleanup**: Once implemented and verified, delete `docs/FooListViewModelNetworkOnly_SnackbarPlan.md` before final merge if keeping `docs/` free of temporary handoff plans.

---

## 5. Verification Plan

Run from `bobkt-compose-agent-skills` root after implementing the changes:

```bash
python3 arch-testing-strategies/scripts/verify_skills.py --skill ui-viewmodel
python3 arch-testing-strategies/scripts/verify_skills.py --rules
python3 arch-testing-strategies/scripts/verify_skills.py --readme
python3 -m unittest tests/test_harness.py -v
```

### Expected Outcomes
- `verify_skills.py --skill ui-viewmodel`: **0 failures** (including Rules 13, 17, 18, and documentation line-count budget).
- `verify_skills.py --readme`: **0 failures**.
- `python3 -m unittest tests/test_harness.py -v`: **all 28 unit tests pass**.
