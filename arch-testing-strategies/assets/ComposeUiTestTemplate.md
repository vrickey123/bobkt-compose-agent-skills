```kotlin
package com.example.fooapp.feature.foo_list.ui

import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.example.fooapp.core.ui.R
import com.example.fooapp.core.ui.theme.AppTheme
import com.example.fooapp.feature.foo_list.FooListItemCard
import com.example.fooapp.feature.foo_list.FooListScreen
import com.example.fooapp.feature.foo_list.api.model.FooActions
import com.example.fooapp.feature.foo_list.api.model.FooCounters
import com.example.fooapp.feature.foo_list.api.model.FooItem
import kotlinx.datetime.Clock
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

/**
 * Layer 4: Instrumented Compose UI & Semantics Test (src/androidTest).
 * Follows official Android Compose UI Testing documentation:
 * https://developer.android.com/develop/ui/compose/testing
 *
 * Invariants:
 * - Execution Directory: src/androidTest/kotlin/
 * - Execution Environment: Real device, emulator, or Gradle Managed Device (GMD).
 * - Test Runner: @RunWith(AndroidJUnit4::class) with [createComposeRule] or [createAndroidComposeRule].
 * - Focus: Verifies Composable rendering, semantics tree accessibility nodes, and user interaction dispatching.
 */
@RunWith(AndroidJUnit4::class)
class FooListItemCardComposeTest {

    @get:Rule
    val composeTestRule = createComposeRule()

    private val sampleItem = FooItem(
        id = "item-101",
        authorId = "author-42",
        createdAt = Clock.System.now(),
        content = "Architecture-driven testing in Jetpack Compose",
        counters = FooCounters(likes = 12, comments = 3),
        actions = FooActions(liked = false)
    )

    @Test
    fun itemContent_isDisplayedInSemanticsTree() {
        composeTestRule.setContent {
            AppTheme {
                FooListItemCard(
                    item = sampleItem,
                    onClick = {},
                    onLikeClick = {}
                )
            }
        }

        // Assert text node is present and displayed
        composeTestRule
            .onNodeWithText("Architecture-driven testing in Jetpack Compose")
            .assertIsDisplayed()

        // Assert engagement like counter string rendered by EngagementRow
        composeTestRule
            .onNodeWithText("12")
            .assertIsDisplayed()
    }

    @Test
    fun clickingCard_invokesOnClickCallback() {
        var clickedItemId: String? = null

        composeTestRule.setContent {
            AppTheme {
                FooListItemCard(
                    item = sampleItem,
                    onClick = { clickedItemId = sampleItem.id },
                    onLikeClick = {}
                )
            }
        }

        composeTestRule
            .onNodeWithText("Architecture-driven testing in Jetpack Compose")
            .performClick()

        assertEquals("item-101", clickedItemId)
    }

    @Test
    fun clickingLikeButton_invokesOnLikeClickCallback() {
        var likedItemId: String? = null

        composeTestRule.setContent {
            AppTheme {
                FooListItemCard(
                    item = sampleItem,
                    onClick = {},
                    onLikeClick = { likedItemId = sampleItem.id }
                )
            }
        }

        composeTestRule
            .onNodeWithContentDescription("Like")
            .performClick()

        assertEquals("item-101", likedItemId)
    }

    @Test
    fun errorState_clickingRetryInvokesOnRetry() {
        var retried = false

        composeTestRule.setContent {
            AppTheme {
                FooListScreen(
                    uiState = FooListUiState.Error(messageRes = R.string.error_no_internet),
                    isOffline = false,
                    onFooItemClick = {},
                    onLikeClick = {},
                    onRetry = { retried = true }
                )
            }
        }

        composeTestRule
            .onNodeWithText("Retry")
            .performClick()

        assertTrue(retried)
    }

    @Test
    fun offlineBanner_isDisplayedWhenIsOfflineIsTrue() {
        composeTestRule.setContent {
            AppTheme {
                FooListScreen(
                    uiState = FooListUiState.Success(items = listOf(sampleItem)),
                    isOffline = true,
                    onFooItemClick = {},
                    onLikeClick = {},
                    onRetry = {}
                )
            }
        }

        // Return Zero DD4: persistent non-blocking OfflineBanner while cached items stay visible
        composeTestRule
            .onNodeWithText("Architecture-driven testing in Jetpack Compose")
            .assertIsDisplayed()
        composeTestRule
            .onNodeWithText("No internet connection. Browsing cached content.")
            .assertIsDisplayed()
    }

    @Test
    fun successStateWithSnackbar_invokesOnSnackbarMessageShown() {
        val shownMessageIds = mutableListOf<Long>()

        composeTestRule.setContent {
            AppTheme {
                FooListScreen(
                    uiState = FooListUiState.Success(
                        items = listOf(sampleItem),
                        snackbarMessage = UserMessage(id = 42L, messageResId = R.string.error_server)
                    ),
                    isOffline = false,
                    onFooItemClick = {},
                    onLikeClick = {},
                    onRetry = {},
                    onSnackbarMessageShown = { shownMessageIds.add(it) }
                )
            }
        }

        composeTestRule.mainClock.advanceTimeBy(5_000)
        composeTestRule.waitForIdle()
        assertEquals(listOf(42L), shownMessageIds)
    }
}
```
