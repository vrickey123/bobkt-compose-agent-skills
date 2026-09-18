```kotlin
package com.example.feature.foo_list.ui

import app.cash.turbine.test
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
 * - Reactive Stream Testing: Uses CashApp Turbine (flow.test { ... }) to sequentially
 *   assert emissions without asynchronous timing races.
 * - WhileSubscribed(5_000) Invariant: Collecting via Turbine keeps the upstream
 *   SharingStarted.WhileSubscribed active for the duration of the assertion block.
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
        viewModel.uiState.test {
            // Initial state defined in stateIn initialValue
            assertThat(awaitItem()).isEqualTo(FooListUiState.Loading(isRefreshing = false))

            // Emit items into the fake repository
            val sampleItems = listOf(
                FooItem(id = "item-1", authorId = "author-1"),
                FooItem(id = "item-2", authorId = "author-2")
            )
            fakeRepository.emitItems(sampleItems)

            // UI state transitions to Success with the emitted items
            val successState = awaitItem() as FooListUiState.Success
            assertThat(successState.items).hasSize(2)
            assertThat(successState.items.map { it.id }).containsExactly("item-1", "item-2")
        }
    }

    @Test
    fun onRefresh_triggersRepositoryRefresh_andTogglesRefreshingState() = runTest {
        viewModel.uiState.test {
            // Consume initial Loading
            assertThat(awaitItem()).isEqualTo(FooListUiState.Loading(isRefreshing = false))

            // Emit baseline data
            fakeRepository.emitItems(listOf(FooItem(id = "item-1", authorId = "author-1")))
            assertThat(awaitItem()).isInstanceOf(FooListUiState.Success::class.java)

            // Trigger swipe-to-refresh
            viewModel.onRefresh()

            // State emits Loading with isRefreshing = true
            val refreshingState = awaitItem() as FooListUiState.Loading
            assertThat(refreshingState.isRefreshing).isTrue()

            // Advance coroutines on virtual clock to finish repository.refresh()
            advanceUntilIdle()

            // State returns to Success after refresh completes
            val finishedState = awaitItem() as FooListUiState.Success
            assertThat(finishedState.items).hasSize(1)
            assertThat(fakeRepository.refreshCallCount).isEqualTo(1)
        }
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
        viewModel.isOffline.test {
            // Initially online -> isOffline = false
            assertThat(awaitItem()).isFalse()

            // Simulate losing connection
            fakeNetworkObserver.setOnline(false)
            assertThat(awaitItem()).isTrue()

            // Simulate reconnection
            fakeNetworkObserver.setOnline(true)
            assertThat(awaitItem()).isFalse()
        }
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
