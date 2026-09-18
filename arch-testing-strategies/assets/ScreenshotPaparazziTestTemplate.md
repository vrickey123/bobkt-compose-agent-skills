```kotlin
package com.example.feature.foo_list.ui.screenshot

import app.cash.paparazzi.DeviceConfig
import app.cash.paparazzi.Paparazzi
import com.example.core.ui.theme.AppTheme
import com.example.feature.foo_list.FooListScreen
import com.example.feature.foo_list.FooListUiState
import com.example.feature.foo_list.api.model.FooActions
import com.example.feature.foo_list.api.model.FooCounters
import com.example.feature.foo_list.api.model.FooItem
import com.example.feature.foo_list.api.model.FooItemContent
import com.example.feature.foo_list.ui.FooListItemCard
import org.junit.Rule
import org.junit.Test

/**
 * Layer 4: Paparazzi JVM Screenshot Test (Return Zero 5-Layer Test Pyramid).
 *
 * Invariants:
 * - Execution Environment: Plain host JVM (src/test via Android Studio LayoutLib).
 * - Execution Time: 100–300ms per screenshot (zero emulator or device required).
 * - Pixel-Diff Verification: Compares rendered frame buffer against committed golden PNGs.
 * - Determinism Rule: Must NEVER snapshot non-deterministic states (live clocks, animations, shimmers).
 *   Pin all strings, mock time, and disable transitions.
 */
class FooListItemCardScreenshotTest {

    @get:Rule
    val paparazzi = Paparazzi(
        deviceConfig = DeviceConfig.PIXEL_5,
        theme = "android:Theme.Material.Light.NoActionBar",
        maxPercentDifference = 0.1 // Allow maximum 0.1% anti-aliasing tolerance
    )

    private val sampleItem = FooItem(
        id = "item-1",
        authorId = "author-1",
        content = FooItemContent.Text("Deterministic Golden Screenshot Verification on JVM"),
        counters = FooCounters(likes = 42, comments = 7),
        actions = FooActions(liked = true)
    )

    @Test
    fun snapshot_lightTheme() {
        paparazzi.snapshot {
            AppTheme(darkTheme = false) {
                FooListItemCard(
                    item = sampleItem,
                    onClick = {},
                    onLikeClick = {}
                )
            }
        }
    }

    @Test
    fun snapshot_darkTheme() {
        paparazzi.snapshot {
            AppTheme(darkTheme = true) {
                FooListItemCard(
                    item = sampleItem,
                    onClick = {},
                    onLikeClick = {}
                )
            }
        }
    }

    @Test
    fun snapshot_emptyState() {
        paparazzi.snapshot {
            AppTheme(darkTheme = false) {
                FooListScreen(
                    uiState = FooListUiState.Success(items = emptyList()),
                    isOffline = false,
                    onFooItemClick = {},
                    onLikeClick = {},
                    onRefresh = {}
                )
            }
        }
    }

    @Test
    fun snapshot_offlineBannerActive() {
        paparazzi.snapshot {
            AppTheme(darkTheme = false) {
                FooListScreen(
                    uiState = FooListUiState.Success(items = listOf(sampleItem)),
                    isOffline = true,
                    onFooItemClick = {},
                    onLikeClick = {},
                    onRefresh = {}
                )
            }
        }
    }
}
```
