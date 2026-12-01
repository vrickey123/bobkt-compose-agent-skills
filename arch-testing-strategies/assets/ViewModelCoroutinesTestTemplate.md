package com.example.feature.foo_list.ui

import com.example.core.network.observer.NetworkObserver
import com.example.core.testing.rule.MainDispatcherRule
import com.example.feature.foo_list.FooListUiState
import com.example.feature.foo_list.FooListViewModel
import com.example.feature.foo_list.api.model.FooActionKind
import com.example.feature.foo_list.api.model.FooItem
import com.example.feature.foo_list.api.repository.fake.FakeFooItemsRepository
import com.example.feature.foo_list.api.usecase.PerformFooActionUseCase
import com.google.common.truth.Truth.assertThat
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.launch
import kotlinx.coroutines.test.UnconfinedTestDispatcher
import kotlinx.coroutines.test.advanceUntilIdle
import kotlinx.coroutines.test.runTest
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
    private lateinit var performUseCase: PerformFooActionUseCase
    private lateinit var fakeNetworkObserver: FakeNetworkObserver
    private lateinit var viewModel: FooListViewModel

    @Before
    fun setUp() {
        fakeRepository = FakeFooItemsRepository()
        performUseCase = PerformFooActionUseCase(repository = fakeRepository)
        fakeNetworkObserver = FakeNetworkObserver(initiallyOnline = true)

        viewModel = FooListViewModel(
            fooItemsRepository = fakeRepository,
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
        assertThat(states.last()).isEqualTo(FooListUiState.Loading(isRefreshing = false))

        // Emit items into the fake repository
        val sampleItems = listOf(
            FooItem(id = "item-1", authorId = "author-1"),
            FooItem(id = "item-2", authorId = "author-2")
        )
        fakeRepository.emitItems(sampleItems)

        // UI state transitions to Success with the emitted items
        val successState = states.last() as FooListUiState.Success
        assertThat(successState.items).hasSize(2)
        assertThat(successState.items.map { it.id }).containsExactly("item-1", "item-2")
    }

    @Test
    fun uiState_whenRepositoryThrowsError_emitsErrorState() = runTest {
        val states = mutableListOf<FooListUiState>()
        backgroundScope.launch(UnconfinedTestDispatcher(testScheduler)) {
            viewModel.uiState.collect { states.add(it) }
        }

        // Simulate repository error
        fakeRepository.emitError(RuntimeException("Failed to load feed"))
        advanceUntilIdle()

        val errorState = states.last() as FooListUiState.Error
        assertThat(errorState.message).contains("Failed to load feed")
    }

    @Test
    fun onRefresh_triggersRepositoryRefresh_andTogglesRefreshingState() = runTest {
        val states = mutableListOf<FooListUiState>()
        backgroundScope.launch(UnconfinedTestDispatcher(testScheduler)) {
            viewModel.uiState.collect { states.add(it) }
        }

        // Initial Loading state
        assertThat(states.last()).isEqualTo(FooListUiState.Loading(isRefreshing = false))

        // Emit baseline data
        fakeRepository.emitItems(listOf(FooItem(id = "item-1", authorId = "author-1")))
        assertThat(states.last()).isInstanceOf(FooListUiState.Success::class.java)

        // Trigger swipe-to-refresh
        viewModel.onRefresh()

        // State emits Loading with isRefreshing = true
        val refreshingState = states.last() as FooListUiState.Loading
        assertThat(refreshingState.isRefreshing).isTrue()

        // Advance coroutines on virtual clock to finish repository.refresh()
        advanceUntilIdle()

        // State returns to Success after refresh completes
        val finishedState = states.last() as FooListUiState.Success
        assertThat(finishedState.items).hasSize(1)
        assertThat(fakeRepository.refreshCallCount).isEqualTo(1)
    }

    @Test
    fun onPerformAction_delegatesDirectlyToUseCase() = runTest {
        viewModel.onPerformAction(itemId = "item-1", kind = FooActionKind.LIKE)
        advanceUntilIdle()

        assertThat(fakeRepository.performedActions).containsExactly(
            Triple("item-1", FooActionKind.LIKE, null)
        )
    }

    @Test
    fun isOffline_reflectsNetworkObserverChanges() = runTest {
        val isOfflineValues = mutableListOf<Boolean>()
        backgroundScope.launch(UnconfinedTestDispatcher(testScheduler)) {
            viewModel.isOffline.collect { isOfflineValues.add(it) }
        }

        // Initially online -> isOffline = false
        assertThat(isOfflineValues.last()).isFalse()

        // Simulate losing connection
        fakeNetworkObserver.setOnline(false)
        assertThat(isOfflineValues.last()).isTrue()

        // Simulate reconnection
        fakeNetworkObserver.setOnline(true)
        assertThat(isOfflineValues.last()).isFalse()
    }

    // -------------------------------------------------------------------------
    // Local In-Memory Fake for NetworkObserver
    // -------------------------------------------------------------------------
    private class FakeNetworkObserver(initiallyOnline: Boolean) : NetworkObserver {
        private val onlineFlow = MutableStateFlow(initiallyOnline)

        override fun observe(): Flow<Boolean> = onlineFlow

        fun setOnline(online: Boolean) {
            onlineFlow.value = online
        }
    }
}
```
