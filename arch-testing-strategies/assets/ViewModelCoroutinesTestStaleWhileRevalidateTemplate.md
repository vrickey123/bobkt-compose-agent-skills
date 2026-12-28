```kotlin
package com.example.fooapp.feature.foo_list.ui

import com.example.fooapp.core.network.observer.NetworkObserver
import com.example.fooapp.core.testing.rule.MainDispatcherRule
import com.example.fooapp.core.ui.R
import com.example.fooapp.core.utils.DataError
import com.example.fooapp.core.utils.Result
import com.example.fooapp.feature.foo_list.api.model.FooActionKind
import com.example.fooapp.feature.foo_list.api.model.FooActions
import com.example.fooapp.feature.foo_list.api.model.FooCounters
import com.example.fooapp.feature.foo_list.api.model.FooItem
import com.example.fooapp.feature.foo_list.api.repository.fake.FakeFooItemsRepository
import com.example.fooapp.feature.foo_list.api.usecase.ObserveFooItemsUseCase
import com.example.fooapp.feature.foo_list.api.usecase.PerformFooActionUseCase
import com.example.fooapp.feature.foo_list.api.usecase.RefreshFooItemsUseCase
import kotlinx.coroutines.CompletableDeferred
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.launch
import kotlinx.coroutines.test.UnconfinedTestDispatcher
import kotlinx.coroutines.test.advanceUntilIdle
import kotlinx.coroutines.test.runCurrent
import kotlinx.coroutines.test.runTest
import kotlinx.datetime.Clock
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Rule
import org.junit.Test

/**
 * Layer 2: ViewModel & Coroutine State Test for Discriminated Stale-While-Revalidate Pull-to-Refresh.
 *
 * Covers:
 * - Empty when local cache emits Result.Error
 * - Live when local cache emits Result.Success while online
 * - Cached(refreshing = true) while refresh is in flight, returning to Live in finally
 * - Deduplicating overlapping onRefresh() calls while a refresh is already in flight
 * - Pure isOffline StateFlow + Offline(items, snackbarMessage = null) when NetworkObserver emits offline
 * - Mapping any Result.Error via result.error.toStringRes() into short-duration UserMessage
 * - Clearing snackbarMessage via onSnackbarMessageShown(messageId) with ID race protection
 */
class FooListPullToRefreshViewModelTest {

    @get:Rule
    val mainDispatcherRule = MainDispatcherRule()

    private lateinit var fakeRepository: FakeFooItemsRepository
    private lateinit var observeUseCase: ObserveFooItemsUseCase
    private lateinit var refreshUseCase: RefreshFooItemsUseCase
    private lateinit var performUseCase: PerformFooActionUseCase
    private lateinit var fakeNetworkObserver: FakeNetworkObserver
    private lateinit var viewModel: FooListPullToRefreshViewModel

    @Before
    fun setUp() {
        fakeRepository = FakeFooItemsRepository()
        observeUseCase = ObserveFooItemsUseCase(fooItemsRepository = fakeRepository)
        refreshUseCase = RefreshFooItemsUseCase(fooItemsRepository = fakeRepository)
        performUseCase = PerformFooActionUseCase(repository = fakeRepository)
        fakeNetworkObserver = FakeNetworkObserver(initiallyOnline = true)

        viewModel = FooListPullToRefreshViewModel(
            observeFooItemsUseCase = observeUseCase,
            refreshFooItemsUseCase = refreshUseCase,
            performFooActionUseCase = performUseCase,
            networkObserver = fakeNetworkObserver
        )
    }

    @Test
    fun uiState_whenRepositoryEmitsLocalError_emitsEmpty() = runTest {
        val states = mutableListOf<FooListUiState>()
        backgroundScope.launch(UnconfinedTestDispatcher(testScheduler)) {
            viewModel.uiState.collect { states.add(it) }
        }

        fakeRepository.emitError(DataError.Local.NOT_FOUND)
        advanceUntilIdle()

        assertEquals(FooListUiState.Empty, states.last())
    }

    @Test
    fun uiState_whenOnlineAndCacheAvailable_emitsLive() = runTest {
        val states = mutableListOf<FooListUiState>()
        backgroundScope.launch(UnconfinedTestDispatcher(testScheduler)) {
            viewModel.uiState.collect { states.add(it) }
        }

        val sampleItems = listOf(sampleItem(id = "item-1", authorId = "author-1"))
        fakeRepository.emitItems(sampleItems)
        advanceUntilIdle()

        assertEquals(FooListUiState.Live(items = sampleItems), states.last())
    }

    @Test
    fun onRefresh_emitsCachedRefreshingTrue_thenLiveOnCompletion() = runTest {
        val states = mutableListOf<FooListUiState>()
        backgroundScope.launch(UnconfinedTestDispatcher(testScheduler)) {
            viewModel.uiState.collect { states.add(it) }
        }

        val sampleItems = listOf(sampleItem(id = "item-1", authorId = "author-1"))
        fakeRepository.emitItems(sampleItems)
        advanceUntilIdle()

        val before = fakeRepository.refreshCallCount
        val refreshGate = CompletableDeferred<Unit>()
        fakeRepository.onRefreshHook = { refreshGate.await() }

        viewModel.onRefresh()
        runCurrent()
        assertEquals(
            FooListUiState.Cached(items = sampleItems, refreshing = true),
            states.last()
        )

        refreshGate.complete(Unit)
        advanceUntilIdle()

        assertEquals(FooListUiState.Live(items = sampleItems), states.last())
        assertEquals(before + 1, fakeRepository.refreshCallCount)
    }

    @Test
    fun onRefresh_whileRefreshInFlight_ignoresDuplicateCall() = runTest {
        val states = mutableListOf<FooListUiState>()
        backgroundScope.launch(UnconfinedTestDispatcher(testScheduler)) {
            viewModel.uiState.collect { states.add(it) }
        }

        val sampleItems = listOf(sampleItem(id = "item-1", authorId = "author-1"))
        fakeRepository.emitItems(sampleItems)
        advanceUntilIdle()

        val before = fakeRepository.refreshCallCount
        val refreshGate = CompletableDeferred<Unit>()
        fakeRepository.onRefreshHook = { refreshGate.await() }

        viewModel.onRefresh()
        viewModel.onRefresh()
        runCurrent()
        assertEquals(
            FooListUiState.Cached(items = sampleItems, refreshing = true),
            states.last()
        )

        refreshGate.complete(Unit)
        advanceUntilIdle()

        assertEquals(FooListUiState.Live(items = sampleItems), states.last())
        assertEquals(before + 1, fakeRepository.refreshCallCount)
    }

    @Test
    fun isOffline_transitionsUiStateToOfflineWithoutSnackbar_andReturnsToLiveWhenOnline() = runTest {
        val states = mutableListOf<FooListUiState>()
        val offlineFlags = mutableListOf<Boolean>()
        backgroundScope.launch(UnconfinedTestDispatcher(testScheduler)) {
            viewModel.uiState.collect { states.add(it) }
        }
        backgroundScope.launch(UnconfinedTestDispatcher(testScheduler)) {
            viewModel.isOffline.collect { offlineFlags.add(it) }
        }

        val sampleItems = listOf(sampleItem(id = "item-1", authorId = "author-1"))
        fakeRepository.emitItems(sampleItems)
        fakeNetworkObserver.setOnline(false)
        advanceUntilIdle()

        assertTrue(offlineFlags.last())
        assertEquals(
            FooListUiState.Offline(items = sampleItems, snackbarMessage = null),
            states.last()
        )

        fakeNetworkObserver.setOnline(true)
        advanceUntilIdle()

        assertFalse(offlineFlags.last())
        assertEquals(
            FooListUiState.Live(items = sampleItems, snackbarMessage = null),
            states.last()
        )
    }

    @Test
    fun onRefresh_whenNetworkFails_mapsErrorViaToStringRes_andClearsByMessageId() = runTest {
        val states = mutableListOf<FooListUiState>()
        backgroundScope.launch(UnconfinedTestDispatcher(testScheduler)) {
            viewModel.uiState.collect { states.add(it) }
        }

        val sampleItems = listOf(sampleItem(id = "item-1", authorId = "author-1"))
        fakeRepository.emitItems(sampleItems)
        advanceUntilIdle()

        fakeRepository.refreshResult = Result.Error(DataError.Network.SERVER_ERROR)
        viewModel.onRefresh()
        advanceUntilIdle()

        val liveState = states.last() as FooListUiState.Live
        assertEquals(sampleItems, liveState.items)
        assertEquals(R.string.error_server, liveState.snackbarMessage?.messageResId)

        val messageId = requireNotNull(liveState.snackbarMessage?.id)
        viewModel.onSnackbarMessageShown(messageId + 1L) // stale/unrelated ID must not clear active message
        advanceUntilIdle()
        assertEquals(messageId, (states.last() as FooListUiState.Live).snackbarMessage?.id)

        viewModel.onSnackbarMessageShown(messageId)
        advanceUntilIdle()
        assertEquals(
            FooListUiState.Live(items = sampleItems, snackbarMessage = null),
            states.last()
        )
    }

    @Test
    fun onLikeClicked_whenNetworkFails_mapsErrorViaToStringRes() = runTest {
        val states = mutableListOf<FooListUiState>()
        backgroundScope.launch(UnconfinedTestDispatcher(testScheduler)) {
            viewModel.uiState.collect { states.add(it) }
        }

        val sampleItems = listOf(sampleItem(id = "item-1", authorId = "author-1"))
        fakeRepository.emitItems(sampleItems)
        advanceUntilIdle()

        fakeRepository.actionResult = Result.Error(DataError.Network.NO_INTERNET)
        viewModel.onLikeClicked(itemId = "item-1")
        advanceUntilIdle()

        val liveState = states.last() as FooListUiState.Live
        assertEquals(R.string.error_no_internet, liveState.snackbarMessage?.messageResId)
        assertEquals(
            listOf(Triple("item-1", FooActionKind.LIKE, null)),
            fakeRepository.performedActions
        )
    }

    private fun sampleItem(id: String, authorId: String): FooItem = FooItem(
        id = id,
        authorId = authorId,
        createdAt = Clock.System.now(),
        content = "Sample content for $id",
        counters = FooCounters(likes = 0, comments = 0),
        actions = FooActions(liked = false)
    )

    private class FakeNetworkObserver(initiallyOnline: Boolean) : NetworkObserver {
        private val onlineFlow = MutableStateFlow(initiallyOnline)

        override val isOnline: Flow<Boolean> = onlineFlow

        fun setOnline(online: Boolean) {
            onlineFlow.value = online
        }
    }
}
```
