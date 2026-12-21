---
name: app-navigation
description: Type-safe Jetpack Compose navigation and Google Navigation 3 architecture (NavDisplay, NavKey, rememberNavBackStack, EntryProviderInstaller), nested graphs, and deep links.
license: Apache-2.0
metadata:
  author: vrickey123
  last-updated: '2026-09-15'
  keywords:
  - Navigation 3
  - NavDisplay
  - NavKey
  - EntryProviderInstaller
  - Type-Safe Routes
  - Compose Navigation
---

# Presentation: Jetpack Compose & Navigation 3

## Key Concepts

| Class / Concept | Purpose & Responsibility |
| :--- | :--- |
| `NavDisplay` | Google Navigation 3 visual display container decoupling backstack state from UI. |
| `NavKey` | Marker interface for type-safe `@Serializable` destination route keys. |
| `rememberNavBackStack` | Observable snapshot state collection (`NavBackStack<NavKey>`) for backstack history. |
| `EntryProviderInstaller` | Hilt multibinding scope (`EntryProviderScope<Any>.() -> Unit`) for decoupled feature routes. |
| `UriDeepLinkMatcher` | Type-safe deep link resolver binding URI templates to typed `NavKey` serializers. |

## Core Rules & Guardrails
1. **Navigation 3 Default (Preserve Existing Navigation 2)**: Default to **Navigation 3** (`androidx.navigation3`, `NavDisplay`, `NavKey`, `rememberNavBackStack`, `entryProvider`, `rememberViewModelStoreNavEntryDecorator`) for greenfield projects and projects without an existing navigation library. Only use **Navigation 2** (`NavHost` + `NavHostNestedNavGraphTemplate.md`) when `androidx.navigation:navigation-compose` or `NavHost` is already present in the project, or when explicitly requested. Never mix Navigation 2 and Navigation 3 in the same project.
2. **Type-Safe NavKey Routes**: Declare routes as `@Serializable data object` or `data class` implementing `NavKey`.
3. **Single Root Scaffold**: Feature screens never declare nested `Scaffold` composables; root `AppNav` manages top/bottom bars.
4. **Decoupled Backstack State**: In Navigation 3, backstacks are observable collections (`add()`, `removeLastOrNull()`).
5. **Hilt Multibinding Isolation**: Features contribute routes via `@IntoSet EntryProviderInstaller` without cross-feature coupling.
6. **SavedStateHandle Extraction**: ViewModels extract parameters via `savedStateHandle.toRoute<T>()` (Nav 2) or `NavKey` constructor/assisted injection (Nav 3) without coupling to `NavHost`.
7. **Feature UI Route Registration**: Every new feature UI module MUST be registered in root `AppNav` / `AppNavHost` — via Navigation 3 `entry<*NavKey>` / `EntryProviderInstaller` ([`AppNavComposableTemplate_Navigation3.md`](assets/AppNavComposableTemplate_Navigation3.md) / [`Nav3ModularHiltInstallerTemplate.md`](assets/Nav3ModularHiltInstallerTemplate.md)) by default, or nested `NavHost` ([`NavHostNestedNavGraphTemplate.md`](assets/NavHostNestedNavGraphTemplate.md)) when Navigation 2 is already in use.

## Code Templates & Assets
- [AppNavComposableTemplate_Navigation3.md](assets/AppNavComposableTemplate_Navigation3.md): Root NavDisplay container with NavKey backstack.
- [Nav3ModularHiltInstallerTemplate.md](assets/Nav3ModularHiltInstallerTemplate.md): Multibinding navigation installer via Hilt @IntoSet.
- [Nav3DeepLinkTemplate.md](assets/Nav3DeepLinkTemplate.md): UriDeepLinkMatcher and DeepLinkRequest integration.
- [AppNavComposableTemplate_Navigation2.md](assets/AppNavComposableTemplate_Navigation2.md): Legacy Navigation 2 type-safe NavHost.
- [AppNavComposableTemplate_Scaffold.md](assets/AppNavComposableTemplate_Scaffold.md): Single root Scaffold with bottom bar.
- [bottomNavLaunchSingleTopRestoreStateTemplate.md](assets/bottomNavLaunchSingleTopRestoreStateTemplate.md): Multiple backstack tab state restoration.
- [detailDeepLinkTemplate.md](assets/detailDeepLinkTemplate.md): Navigation 2 navDeepLink pattern.
- [DetailViewModelSavedStateTemplate.md](assets/DetailViewModelSavedStateTemplate.md): SavedStateHandle toRoute argument extraction.
- [NavHostNestedNavGraphTemplate.md](assets/NavHostNestedNavGraphTemplate.md): Nested feature graph encapsulation.

## References
- [Navigation Reference Documentation](references/documentation.md)
- [Google Navigation 3 Guide](https://developer.android.com/guide/navigation/navigation-3)
- [Android Developers Type-Safe Navigation Guide](https://developer.android.com/guide/navigation/design/type-safety)

## Trigger Phrases
- "NavDisplay", "rememberNavBackStack", "NavKey"
- "Navigation 3", "EntryProviderInstaller", "modular navigation Hilt"
- "type-safe deep link", "UriDeepLinkMatcher", "single root Scaffold"
