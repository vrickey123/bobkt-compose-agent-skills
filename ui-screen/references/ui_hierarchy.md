# UI Hierarchy Architecture

The Android Jetpack Compose UI architecture in this library follows a strict 6-tier hierarchy:

$$\text{App} \longrightarrow \text{Screen} \longrightarrow \text{Page} \longrightarrow \text{Card} \longrightarrow \text{Component} \longrightarrow \text{Design Token}$$

```mermaid
graph TD
    subgraph Level_1["Level 1: App (Root Scaffold)"]
        App["AppNav / Root Composable<br/>• Single Root Scaffold<br/>• NavHost / Navigation3 Engine<br/>• Global BottomBar & SnackbarHost"]
    end

    subgraph Level_2["Level 2: Screen (Navigation Destination)"]
        Screen["*Route (Stateful) & *Screen (Stateless)<br/>• Collects StateFlow from ViewModel<br/>• Pull-to-refresh & Offline banner<br/>• NO nested Scaffold"]
    end

    subgraph Level_3["Level 3: Page (Pager / Tabs)"]
        Page["HorizontalPager / VerticalPager Pages<br/>• PagerState synchronization<br/>• Tab-scoped sub-views & lazy content"]
    end

    subgraph Level_4["Level 4: Card (Container / List Row)"]
        Card["Card / Surface / List Row<br/>• Recomposition-scoped with stable keys<br/>• Shape, elevation, and item border"]
    end

    subgraph Level_5["Level 5: Component (Atoms & Molecules)"]
        Component["Buttons, Avatars, Badges, Media<br/>• Domain-agnostic reusable widgets<br/>• AsyncImage (reserved aspect ratio)<br/>• Lambda event callbacks"]
    end

    subgraph Level_6["Level 6: Design Token (Foundations)"]
        Tokens["Design System Primitives (:core:designsystem)<br/>• ColorScheme (Primary, Surface, Error)<br/>• Typography (TitleMedium, BodyLarge)<br/>• Spacing (8.dp, 16.dp) & Shapes"]
    end

    App --> Screen
    Screen --> Page
    Page --> Card
    Card --> Component
    Component --> Tokens
```

---

## The 6 Tiers in Detail

### Tier 1: App (`AppNav` / App Composable)
* **Responsibility:** The root container of the application window.
* **Single Scaffold Rule:** Owns the **one and only** `Scaffold` in the application hierarchy. Hosts the shared `SnackbarHost`, top-level `AppBottomBar`, navigation rail, and navigation engine (`NavHost`).
* **Insets & Padding:** Consumes window insets and provides padding to the `NavHost`.
* **Example:** [`AppNavComposableTemplate_Scaffold.md`](../../app-navigation/assets/AppNavComposableTemplate_Scaffold.md).

### Tier 2: Screen (`*Route` / `*Screen`)
* **Responsibility:** Represents a distinct navigation destination on the backstack.
* **Stateful vs Stateless Split (Google Now in Android):**
  * `*Route`: Injects the `@HiltViewModel`, collects `StateFlow<UiState>` with `collectAsStateWithLifecycle()`, and binds navigation callbacks.
  * `*Screen`: Pure function of immutable `UiState` and event lambdas. Contains screen-level interactions (pull-to-refresh, connectivity offline banner, lazy list state).
* **Crucial Rule:** **NEVER declare a nested `Scaffold`** inside a Screen. Screens accept `modifier = Modifier.fillMaxSize()` and render directly within the parent App Scaffold.
* **Examples:** [`FooListScreenTemplate.md`](../assets/FooListScreenTemplate.md), [`FooDetailScreenTemplate.md`](../assets/FooDetailScreenTemplate.md).

### Tier 3: Page (Compose View Pager)
* **Responsibility:** Tabbed or swipeable sub-views within a screen.
* **Pager Management:** Hosts `HorizontalPager` or `VerticalPager` powered by `rememberPagerState()`.
* **Scroll Isolation:** Manages independent scroll and list states per page index (e.g. "For You" vs "Following" feeds, category carousels, or multi-step onboarding).
* **Example:** `FeedCategoryPager(pagerState, categories)`.

### Tier 4: Card (Container / List Row)
* **Responsibility:** A visually distinct, actionable surface representing a single domain item within a list or grid.
* **Recomposition Boundary:** Scopes recomposition using Compose `Card` or `Surface`.
* **Stable Keys:** Items rendered in a `LazyColumn` must always provide a stable key (`key = { it.id }`) to prevent unnecessary item recompositions.
* **Example:** `FeedItemCard(item: Item, onClick: () -> Unit, onLike: () -> Unit)`.

### Tier 5: Component (Atoms & Molecules)
* **Responsibility:** Granular, reusable UI widgets embedded within Cards or Pages.
* **Domain Purity:** Components are UI-only and **domain-agnostic**. They accept primitive values or value objects (e.g. `isLiked: Boolean`, `likeCount: Int`) rather than whole domain aggregates.
* **Examples:**
  * `AsyncImage` with `Modifier.aspectRatio()` (Return Zero DD7 layout-shift-free image).
  * `LikeButton(isLiked: Boolean, count: Int, onClick: () -> Unit)`.
  * `UserAvatar(imageUrl: String?, name: String)`.
  * `EngagementRow(likes: Int, comments: Int, isLiked: Boolean, onLike: () -> Unit)`.

### Tier 6: Design Token (Foundations)
* **Responsibility:** The atomic visual language of the application defined in `:core:designsystem`.
* **Zero Hardcoding Rule:** Never hardcode raw colors (`Color(0xFF123456)`) or arbitrary margins. Always reference:
  * **Color:** `MaterialTheme.colorScheme.*` (e.g. `primary`, `surfaceVariant`, `errorContainer`).
  * **Typography:** `MaterialTheme.typography.*` (e.g. `titleMedium`, `bodySmall`).
  * **Spacing:** Centralized spacing tokens (e.g. `Spacing.small = 8.dp`, `Spacing.medium = 16.dp`).
  * **Shape:** `MaterialTheme.shapes.*` (e.g. `roundedCornerShape(12.dp)`).

---

## Architectural Rules & Anti-Patterns

### Rules
1. **Single Root Scaffold:** Only Tier 1 (`AppNav`) may declare a `Scaffold`. Tiers 2–5 must never declare nested `Scaffold`s.
2. **Unidirectional Data Flow:** State flows down (`App -> Screen -> Page -> Card -> Component`); events flow up as lambdas (`Component -> Card -> Screen -> ViewModel`).
3. **Recomposition Isolation:** Leaf components and cards must accept stable, immutable parameters to allow the Compose compiler to skip recomposition when unaffected state changes.

### Anti-Patterns
1. **Nested Scaffolds in Screens:** Wrapping `FeedScreen` or `DetailScreen` in an internal `Scaffold` causes double padding insets, broken snackbars, and clashing bottom navigation bars.
2. **ViewModel Drilling:** Passing `ViewModel` instances down into `Card` or `Component` tiers. Only the `*Route` composable may interact with the `ViewModel`.
3. **NavController Leaks:** Passing `NavController` into `Screen`, `Card`, or `Component` composables breaks Compose `@Preview`s and ties visual code to navigation routing.
4. **Hardcoded Style Primitives:** Bypassing Design Tokens with ad-hoc colors or padding breaks dynamic theme support (Dark Theme, Dynamic Color) and visual consistency.
