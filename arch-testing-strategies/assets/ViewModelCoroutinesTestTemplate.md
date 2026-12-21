package com.example.fooapp.feature.foo_list.ui

import com.example.fooapp.core.network.observer.NetworkObserver
import com.example.fooapp.core.testing.rule.MainDispatcherRule
import com.example.fooapp.core.ui.R
import com.example.fooapp.core.utils.DataError
import com.example.fooapp.core.utils.Result
import com.example.fooapp.feature.foo_list.api.model.FooActionKind
import com.example.fooapp.feature.foo_list.api.model.FooItem
import com.example.fooapp.feature.foo_list.api.repository.fake.FakeFooItemsRepository
import com.example.fooapp.feature.foo_list.api.usecase.ObserveFooItemsUseCase
import com.example.fooapp.feature.foo_list.api.usecase.PerformFooActionUseCase
import com.example.fooapp.feature.foo_list.api.usecase.RefreshFooItemsUseCase
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.launch
import kotlinx.coroutines.test.UnconfinedTestDispatcher
import kotlinx.coroutines.test.advanceUntilIdle
import kotlinx.coroutines.test.runTest
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Rule
import org.junit.Test

/**
 * Layer 2: ViewModel & Coroutine State Test (Return Zero 5-Layer Test Pyramid).
 *
 * Invariants:
 * - Execution Environment: Plain host JVM (src/test).
 * - Execution Time: < 50ms per test method.
 * - Dispatcher Injection: Uses [MainDispatcherRule] to bind StandardTestDispatcher.
 * - Reactive Stream Testing: Uses kotlinx-coroutines-test (backgroundScope + UnconfinedTestDispatcher)
 *   to collect StateFlow emissions and assert state transitions without asynchronous timing races.
 * - WhileSubscribed(5_000) Invariant: Collecting via backgroundScope keeps upstream
 *   SharingStarted.WhileSubscribed active for the duration of the test method.
 * - Complete UiState Test Coverage: Must include test cases covering Loading, Success, and Error states.
 */
class FooListViewModelTest {

    @get:Rule
    val mainDispatcherRule = MainDispatcherRule()

    private lateinit var fakeRepository: FakeFooItemsRepository
    private lateinit var observeUseCase: ObserveFooItemsUseCase
    private lateinit var refreshUseCase: RefreshFooItemsUseCase
    private lateinit var performUseCase: PerformFooActionUseCase
    private lateinit var fakeNetworkObserver: FakeNetworkObserver
    private lateinit var viewModel: FooListViewModel

    @Before
    fun setUp() {
        fakeRepository = FakeFooItemsRepository()
        observeUseCase = ObserveFooItemsUseCase(fooItemsRepository = fakeRepository)
        refreshUseCase = RefreshFooItemsUseCase(fooItemsRepository = fakeRepository)
        performUseCase = PerformFooActionUseCase(repository = fakeRepository)
        fakeNetworkObserver = FakeNetworkObserver(initiallyOnline = true)

        viewModel = FooListViewModel(
            observeFooItemsUseCase = observeUseCase,
            refreshFooItemsUseCase = refreshUseCase,
            performFooActionUseCase = performUseCase,
            networkObserver = fakeNetworkObserver
        )
    }

    @Test
    fun uiState_initiallyEmitsLoading_thenSuccessWhenRepositoryEmits() = runTest {
        val states = mutableListOf<FooListUiState>()
        backgroundScope.launch(UnconfinedTestDispatcher(testScheduler)) {
            viewModel.uiState.collect { states.add(it) }
        }

        // Initial state defined in stateIn initialValue
        assertEquals(FooListUiState.Loading(isRefreshing = false), states.first())

        // Emit items into the fake repository
        val sampleItems = listOf(
            FooItem(id = "item-1", authorId = "author-1"),
            FooItem(id = "item-2", authorId = "author-2")
        )
        fakeRepository.emitItems(sampleItems)
        advanceUntilIdle()

        // UI state transitions to Success with the emitted items
        assertEquals(FooListUiState.Success(items = sampleItems), states.last())
    }

    @Test
    fun uiState_whenRepositoryEmitsLocalError_emitsErrorState() = runTest {
        val states = mutableListOf<FooListUiState>()
        backgroundScope.launch(UnconfinedTestDispatcher(testScheduler)) {
            viewModel.uiState.collect { states.add(it) }
        }

        // Simulate typed local DB failure
        fakeRepository.emitError(DataError.Local.CORRUPTED)
        advanceUntilIdle()

        assertEquals(
            FooListUiState.Error(messageRes = R.string.error_local_corrupted),
            states.last()
        )
    }

    @Test
    fun onRefresh_whenNetworkFails_keepsCachedItemsAndSurfacesSyncError() = runTest {
        val states = mutableListOf<FooListUiState>()
        backgroundScope.launch(UnconfinedTestDispatcher(testScheduler)) {
            viewModel.uiState.collect { states.add(it) }
        }

        val cachedItems = listOf(FooItem(id = "item-1", authorId = "author-1"))
        fakeRepository.emitItems(cachedItems)
        fakeRepository.refreshResult = Result.Error(DataError.Network.NO_INTERNET)

        viewModel.onRefresh()
        advanceUntilIdle()

        assertEquals(
            FooListUiState.Success(
                items = cachedItems,
                syncErrorRes = R.string.error_no_internet
            ),
            states.last()
        )
        assertEquals(1, fakeRepository.refreshCallCount)
    }

    @Test
    fun onLikeClicked_delegatesDirectlyToUseCase() = runTest {
        viewModel.onLikeClicked(itemId = "item-1")
        advanceUntilIdle()

        assertEquals(
            listOf(Triple("item-1", FooActionKind.LIKE, null)),
            fakeRepository.performedActions
        )
    }

    @Test
    fun isOffline_reflectsNetworkObserverChanges() = runTest {
        val isOfflineValues = mutableListOf<Boolean>()
        backgroundScope.launch(UnconfinedTestDispatcher(testScheduler)) {
            viewModel.isOffline.collect { isOfflineValues.add(it) }
        }

        // Initially online -> isOffline = false
        assertFalse(isOfflineValues.last())

        // Simulate losing connection
        fakeNetworkObserver.setOnline(false)
        assertTrue(isOfflineValues.last())

        // Simulate reconnection
        fakeNetworkObserver.setOnline(true)
        assertFalse(isOfflineValues.last())
    }

    // -------------------------------------------------------------------------
    // Local In-Memory Fake for NetworkObserver
    // -------------------------------------------------------------------------
    private class FakeNetworkObserver(initiallyOnline: Boolean) : NetworkObserver {
        private val onlineFlow = MutableStateFlow(initiallyOnline)

        override val isOnline: Flow<Boolean> = onlineFlow

        fun setOnline(online: Boolean) {
            onlineFlow.value = online
        }
    }
}
