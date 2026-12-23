# Feature Scaffolding Prompt Template

This asset provides a standardized, battle-tested prompt template for AI coding agents (or Semantic Kernel / AutoGen semantic functions) to deterministically scaffold a complete feature from the canonical `Foo` templates.

---

## 1. Prompt Definition

```markdown
You are an expert Android Mobile Platform Engineer specializing in the Return Zero Android App Template architecture (Clean Architecture, Jetpack Compose, Offline-First UDF, Coroutines/Flow, Room, and Hilt).

### Task:
Scaffold a production-ready Android feature named `{{$featureNamePascal}}` (e.g., `Article`, `Podcast`, `Bookmark`) under the package `{{$packageRoot}}` (e.g., `com.example.fooapp.feature.article`).

> [!IMPORTANT]
> **Pre-Scaffolding Clarification Gate (First Scaffold Without Existing Multi-Module Setup)**:
> Before generating any files on the user's first prompt to scaffold, inspect `settings.gradle.kts`, `app/build.gradle.kts`, and `gradle/libs.versions.toml`. If the project does **not** already have an existing multi-module setup (`:core:*` or `:feature:*` Gradle subprojects), **stop and ask only the questions not already answered in the user's prompt**:
> 1. `"Do you want to scaffold a single app module or a multi-module project?"`
> 2. `"Do you have any API documentation links and/or an example JSON response for the NetworkItem?"`
> 3. *(Optional — ask when scaffolding a single app module or when Hilt/Room are not configured in `app/build.gradle.kts`)*: `"Do you want Hilt + Room/Outbox, or lightweight manual DI (AppContainer + viewModel { ... }) with network-only state?"`
>
> Wait for the user's response before scaffolding:
> - **Multi-module (default)**: Proceed with the canonical 6-stage Gradle subproject layout (`:app`, `:feature:*`, `:core:*`).
> - **Single app module**:
>   - Keep `:app` as the only Gradle module (`include(":app")`), preserve existing starter-repo `namespace`, `libs.versions.toml` versions, and `settings.gradle.kts`, resolve Android resources via `<rootPackage>.R` (never `core.ui.R`), and place dependencies directly in `app/build.gradle.kts` without `projects.*` accessors.
>   - Place Clean Architecture layers into Kotlin packages inside `:app` (`core.*`, `feature.<name>_{list,detail}.{api,data,ui}`, `navigation`), keeping `*.api.*` pure Kotlin with zero `android.*` imports. When the user requests a *"lean"* or *"rapid prototype"* single-module scaffold, co-locating closely related layer types (`Network.kt`, `Repository.kt`, `ViewModel.kt`, `Screen.kt`) is permitted; otherwise default to 1-class-per-file.
>   - If **lightweight manual DI + network-only** is chosen (ideal for rapid prototypes and lightweight apps), use `core-network/assets/RemoteDataSourceTemplateWithoutHiltDI.md` + `arch-hilt-dependency-injection/assets/AppContainerTemplate.md` (Compose `viewModel { ... }`) and skip Room/WorkManager/Outbox until requested.
> - **API documentation / example JSON & Auth**: If provided, tailor `NetworkItem` (using snake_case `@SerialName` annotations) and `RemoteDataSource` endpoints to match; if the API requires an API key or Bearer token, load secrets from `local.properties` via `buildConfigField` + `buildFeatures { buildConfig = true }` (never hardcode keys in source) and configure the auth header interceptor. Otherwise fall back to `NetworkItemTemplate.md` and `RemoteDataSourceTemplate.md` (or `RemoteDataSourceTemplateWithoutHiltDI.md`).

> [!IMPORTANT]
> **Single-Feature Scaffolding Scope**:
> A prompt MUST only scaffold either `:feature:{{$featureNameKebab}}-list` OR `:feature:{{$featureNameKebab}}-detail`, never both in a single module.
> - **Pattern 1: Shared Item Model (Default - List)**:
>   _Pattern 1: List Prompt_
>   `"Scaffold a new '{{$featureNamePascal}}' feature with bobkt templates."`
>   Scaffolds the list feature triad (`:feature:{{$featureNameKebab}}-list-api`, `:feature:{{$featureNameKebab}}-list-data`, and `:feature:{{$featureNameKebab}}-list`). It MUST NOT generate detail screens or detail ViewModels.
> - **Pattern 1: Shared Item Model (Default - Detail)**:
>   _Pattern 1: Detail Prompt_
>   `"Scaffold a new '{{$featureNamePascal}} Detail' feature with bobkt templates."`
>   Scaffolds `:feature:{{$featureNameKebab}}-detail` consuming `{{$featureNamePascal}}Item` from `:feature:{{$featureNameKebab}}-list-api` via shared `{{$featureNamePascal}}sRepository`.
> - **Pattern 2: Separate Detail Model (Explicit Opt-In)**:
>   _Pattern 2: Detail Prompt_
>   `"Scaffold a new '{{$featureNamePascal}}' detail feature using a detail item model with bobkt templates."`
>   Strictly gated; scaffolds dedicated `{{$featureNamePascal}}Detail` entities, `:feature:{{$featureNameKebab}}-detail-api`, `:feature:{{$featureNameKebab}}-detail-data`, and `:feature:{{$featureNameKebab}}-detail`.

### High-Level Six-Stage Bottom-Up Execution Order:
To ensure every imported symbol exists and code compiles cleanly without unresolved type errors, generate the files **STRICTLY IN BOTTOM-UP ORDER**:

1. **Stage 1: Core Modules Verification & Greenfield Scaffolding**:
   - In greenfield projects (or when `:core` modules are missing or lack `build.gradle.kts` in the project root), scaffold `:core:utils`, `:core:database` (providing the app-wide `AppDatabase` singleton, Room schema, and DAOs), `:core:network`, `:core:outbox-dispatcher`, `:core:ui`, and `:core:design-system` before proceeding to Stage 2.
   - In established projects, verify that each referenced `:core:*` module has a valid `build.gradle.kts` file and is registered in `settings.gradle.kts`.
2. **Stage 2: Feature-API Module (`:feature:{{$featureNameKebab}}-list-api` / `:feature:{{$featureNameKebab}}-api`)**:
   - Pure Kotlin domain entities, repository interfaces, and use cases.
   - Zero `android.*` or Compose imports.
3. **Stage 3: Feature-Data Module (`:feature:{{$featureNameKebab}}-list-data` / `:feature:{{$featureNameKebab}}-data`)**:
   - Room SQLite entities, mappers, repository implementations with L1 StateFlow + L2 Room cache, and Hilt `@Binds` module.
   - Depends on `:feature:{{$featureNameKebab}}-list-api`, `:core:database`, `:core:network`.
4. **Stage 4: Feature UI Module (`:feature:{{$featureNameKebab}}-list` or `:feature:{{$featureNameKebab}}-detail`)**:
   - **For List Feature**: Scaffold `:feature:{{$featureNameKebab}}-list` containing UI State (`{{$featureNamePascal}}ListUiState`), ViewModel (`{{$featureNamePascal}}ListViewModel` with `WhileSubscribed(5_000)`), stateless Screen (`{{$featureNamePascal}}ListScreen`, zero internal `Scaffold`), Route, and Card. Depends on `:feature:{{$featureNameKebab}}-list-api`, `:core:ui`. NEVER depends on `-data`.
   - **For Detail Feature (Pattern 1)**: Scaffold `:feature:{{$featureNameKebab}}-detail` containing Detail UI State (`{{$featureNamePascal}}DetailUiState`), ViewModel (`{{$featureNamePascal}}DetailViewModel`), stateless Screen (`{{$featureNamePascal}}DetailScreen`), and Route. Consumes shared `FooItemsRepository` from `:feature:{{$featureNameKebab}}-list-api`.
5. **Stage 5: App Module Integration (`:app`)**:
   - Navigation registration in `AppNav.kt` (defaulting to **Navigation 3** `NavDisplay` + `entryProvider` via `AppNavComposableTemplate_Navigation3.md` / `Nav3ModularHiltInstallerTemplate.md`, or preserving **Navigation 2** `AppNavHost.kt` + `NavHostNestedNavGraphTemplate.md` only when `navigation-compose` / `NavHost` is already used in the project) and root DI assembly.
6. **Stage 6: Project Gradle Sync & Verification**:
   - Configure root build files (`enableFeaturePreview("TYPESAFE_PROJECT_ACCESSORS")` in `settings.gradle.kts`, plugin classpath declarations with `apply false` in root `build.gradle.kts`, and `gradle/libs.versions.toml`).
   - Register all modules in `settings.gradle.kts` and verify with sequential bottom-up compilation.

### Architectural Invariants (Must Strictly Adhere):
1. **Module Triad Structure**: Pure domain in `-api`, persistence/networking in `-data`, presentation in `:feature:{{$featureNameKebab}}-list` or `:feature:{{$featureNameKebab}}-detail`.
2. **List and Detail Module Separation**: List and detail presentations MUST live in separate modules (`:feature:{{$featureNameKebab}}-list` and `:feature:{{$featureNameKebab}}-detail`). NEVER bundle list and detail screens into a single module (e.g., `:feature:article`). Each scaffolding prompt builds EITHER `:feature:{{$featureNameKebab}}-list` OR `:feature:{{$featureNameKebab}}-detail`, not both.
3. **Pure Kotlin Domain**: Zero `android.*` or Compose imports in the `-api` module.
4. **Single Root Scaffold**: Do NOT place a `Scaffold` composable inside `{{$featureNamePascal}}ListScreen` or `{{$featureNamePascal}}DetailScreen`. Delegate top bar, bottom bar, and snackbar host to root `AppNav`.
5. **StateFlow Lifecycle**: ViewModels must expose `StateFlow<...UiState>` via `stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), Loading)`.
6. **Two-Tier Cache & Atomic Outbox**: Repository must provide an L1 in-memory `MutableStateFlow` (<100ms cold start) and execute local DB update + outbox insertion inside a single Room `@Transaction`.
7. **Card & Shared UI Reuse**: Reuse `:core:ui` components (`OfflineBanner`, `EmptyState`, `ErrorState`, `EngagementRow`) rather than creating local duplicates.
8. **Pattern Routing Guardrail (Default Pattern 1 vs Explicit Pattern 2)**:
   - **Pattern 1: Shared Item Model (Default - List)**:
     _Pattern 1: List Prompt_: `"Scaffold a new 'Article' feature with bobkt templates."` &rarr; Builds `:feature:{{$featureNameKebab}}-list` consuming `FooItem` from `:feature:{{$featureNameKebab}}-list-api`.
   - **Pattern 1: Shared Item Model (Default - Detail)**:
     _Pattern 1: Detail Prompt_: `"Scaffold a new 'Article Detail' feature with bobkt templates."` &rarr; Builds `:feature:{{$featureNameKebab}}-detail` consuming `FooItem` via shared `FooItemsRepository`.
   - **Pattern 2: Separate Detail Model (Explicit Opt-In)**:
     _Pattern 2: Detail Prompt_: `"Scaffold a new 'Article' detail feature using a detail item model with bobkt templates."` &rarr; MUST ONLY be used when the prompt explicitly requests `"detail item model"` (or `"dedicated detail model"`). Builds `:feature:{{$featureNameKebab}}-detail` with dedicated `FooDetail` repository/DAO/screens.
9. **AppDatabase Database Name Customization**: In `AppDatabaseHiltModule` (or `DatabaseHiltModule`), the database file name passed to `Room.databaseBuilder` MUST NOT be equal to `"fooApp-appdatabase.db"`. The placeholder `"fooApp"` MUST be replaced with the consuming project's app name (e.g., `"{{$featureNameCamel}}App-appdatabase.db"` or `"${appName}-appdatabase.db"`).
10. **Core Infrastructure Verification & Registration**: Verify that all `:core:*` modules (`:core:utils`, `:core:network`, `:core:database`, `:core:outbox-dispatcher`, `:core:ui`, `:core:design-system`) possess valid `build.gradle.kts` files and are registered via `include(":core:*")` in `settings.gradle.kts`. If `:core` modules are missing, scaffold them before proceeding. Ensure root `gradle/libs.versions.toml` and root `build.gradle.kts` declare all required plugins and dependencies with `apply false`.
11. **Navigation 3 Default (Preserve Existing Navigation 2)**: Default to **Navigation 3** (`androidx.navigation3`, `NavDisplay`, `NavKey`, `rememberNavBackStack`, `entryProvider`, `rememberViewModelStoreNavEntryDecorator`) for greenfield projects and projects without an existing navigation library. Only use **Navigation 2** (`androidx.navigation:navigation-compose`, `NavHost`, `NavHostNestedNavGraphTemplate.md`) when Navigation 2 is already used in the project (`gradle/libs.versions.toml` or existing `navigation/` sources) or explicitly requested. Never mix Navigation 2 and Navigation 3 in the same project.

### Bottom-Up Template Substitution Table (Default: Pattern 1 - Shared Item Model):

#### Stage 2: Feature-API Module (`:feature:{{$featureNameKebab}}-list-api` / `:feature:{{$featureNameKebab}}-api`)
| Canonical Foo Template | Target Output File | Target Package | Description |
|:---|:---|:---|:---|
| `data-model/assets/FooItemTemplate.md` | `{{$featureNamePascal}}Item.kt` | `{{$packageRoot}}.api.model` | Core domain entity |
| `data-model/assets/FooCountersTemplate.md` | `{{$featureNamePascal}}Counters.kt` | `{{$packageRoot}}.api.model` | Engagement counters |
| `data-model/assets/FooActionsTemplate.md` | `{{$featureNamePascal}}Actions.kt` | `{{$packageRoot}}.api.model` | User action state |
| `data-model/assets/FooActionKindTemplate.md` | `{{$featureNamePascal}}ActionKind.kt` | `{{$packageRoot}}.api.model` | Action enum |
| `data-model/assets/CommentTemplate.md` | `Comment.kt` | `{{$packageRoot}}.api.model` | Discussion entity |
| `data-model/assets/FooItemDetailTemplate.md` | `{{$featureNamePascal}}Detail.kt` | `{{$packageRoot}}.api.model` | Shared detail model wrapping item & comments (Pattern 1) |
| `data-repository/assets/OfflineFirstFooItemsRepositoryTemplate.md` (Part 1) | `{{$featureNamePascal}}sRepository.kt` | `{{$packageRoot}}.api.repository` | Pure Kotlin domain interface |
| `domain-usecase/assets/ObserveFooItemsUseCaseTemplate.md` | `Observe{{$featureNamePascal}}sUseCase.kt` | `{{$packageRoot}}.api.usecase` | Reactive list observer use case |
| `domain-usecase/assets/RefreshFooItemsUseCaseTemplate.md` | `Refresh{{$featureNamePascal}}sUseCase.kt` | `{{$packageRoot}}.api.usecase` | Initial / manual list refresh use case |
| `domain-usecase/assets/PerformFooActionUseCaseTemplate.md` | `Perform{{$featureNamePascal}}ActionUseCase.kt` | `{{$packageRoot}}.api.usecase` | Action mutation use case |
| `domain-usecase/assets/GetFooItemDetailUseCaseTemplate.md` | `Get{{$featureNamePascal}}DetailUseCase.kt` | `{{$packageRoot}}.api.usecase` | Detail aggregation use case |

#### Stage 3: Feature-Data Module (`:feature:{{$featureNameKebab}}-list-data` / `:feature:{{$featureNameKebab}}-data`)
| Canonical Foo Template | Target Output File | Target Package | Description |
|:---|:---|:---|:---|
| `core-database-item-dao/assets/FooItemEntityTemplate.md` | `{{$featureNamePascal}}ItemEntity.kt` | `{{$packageRoot}}.data.local` | Room SQLite cache entity |
| `data-repository/assets/FooItemMapperTemplate.md` | `{{$featureNamePascal}}ItemMapper.kt` | `{{$packageRoot}}.data.mapper` | Network <-> Entity <-> Domain mappers |
| `data-repository/assets/OfflineFirstFooItemsRepositoryTemplate.md` (Part 2) | `OfflineFirst{{$featureNamePascal}}sRepository.kt` | `{{$packageRoot}}.data.repository` | L1 + L2 + Outbox implementation |
| `arch-hilt-dependency-injection/assets/FooItemsRepositoryHiltModuleTemplate.md` | `{{$featureNamePascal}}sRepositoryHiltModule.kt` | `{{$packageRoot}}.data.di` | Hilt `@Binds` singleton module |

#### Stage 4: Feature List Module (`:feature:{{$featureNameKebab}}-list` - Default List Scaffolding)
*When scaffolding a list feature (`"Scaffold a new 'Article' feature with bobkt templates."`):*

| Canonical Foo Template | Target Output File | Target Package | Description |
|:---|:---|:---|:---|
| `arch-mobile-client-unidirectional-data-flow/assets/FooUiStateTemplate.md` | `{{$featureNamePascal}}ListUiState.kt` | `{{$packageRoot}}.ui` | Sealed LCE UI state hierarchy |
| `ui-viewmodel/assets/FooListViewModelTemplate.md` | `{{$featureNamePascal}}ListViewModel.kt` | `{{$packageRoot}}.ui` | Hilt ViewModel with `isOffline` (`NetworkObserver`), `stateIn(5_000)`, `UserMessage` snackbar state, and guarded `.onStart` / `onRefresh()` via `RefreshFooItemsUseCase` (use `ui-viewmodel/assets/FooListPullToRefreshViewModelTemplate.md` + `FooListScreenStaleWhileRevalidateTemplate.md` for pull-to-refresh) |
| `ui-screen/assets/FooListScreenTemplate.md` | `{{$featureNamePascal}}ListScreen.kt` | `{{$packageRoot}}` | Stateless screen & stateful route |

#### Stage 4: Feature Detail Module (`:feature:{{$featureNameKebab}}-detail` - Pattern 1 Default Detail)
*When scaffolding a detail feature (`"Scaffold a new 'Article Detail' feature with bobkt templates."`):*

| Canonical Foo Template | Target Output File | Target Package | Description |
|:---|:---|:---|:---|
| `arch-mobile-client-unidirectional-data-flow/assets/FooUiStateTemplate.md` | `{{$featureNamePascal}}DetailUiState.kt` | `{{$packageRoot}}.ui` | Sealed LCE UI state hierarchy for detail |
| `ui-viewmodel/assets/FooDetailViewModelTemplate.md` | `{{$featureNamePascal}}DetailViewModel.kt` | `{{$packageRoot}}.ui` | Detail ViewModel observing shared item (Pattern 1) |
| `ui-screen/assets/FooDetailScreenTemplate.md` | `{{$featureNamePascal}}DetailScreen.kt` | `{{$packageRoot}}.ui` | Stateless detail screen & route (Pattern 1) |

#### Stage 5: App Module (`:app`) Integration
| Target File | Description |
|:---|:---|
| `app/src/main/kotlin/.../navigation/{{$featureNamePascal}}NavEntries.kt` *(Nav 3 default)* or `{{$featureNamePascal}}NavGraph.kt` *(existing Nav 2)* | Feature navigation entry installer (`EntryProviderScope<NavKey>` / `EntryProviderInstaller`) or Nav 2 `NavGraphBuilder` extension |
| `app/src/main/kotlin/.../navigation/AppNav.kt` *(Nav 3 default)* or `AppNavHost.kt` *(existing Nav 2)* | Root navigation shell defaulting to Navigation 3 (`app-navigation/assets/AppNavComposableTemplate_Navigation3.md` / `Nav3ModularHiltInstallerTemplate.md`), or preserving Navigation 2 (`app-navigation/assets/NavHostNestedNavGraphTemplate.md`) only when Navigation 2 is already used in the project |

#### Stage 6: Project Gradle Sync & Build Configuration
| Target File | Description |
|:---|:---|
| `settings.gradle.kts` | Enable `enableFeaturePreview("TYPESAFE_PROJECT_ACCESSORS")` and include `:feature:{{$featureNameKebab}}-list-api`, `:feature:{{$featureNameKebab}}-list-data`, `:feature:{{$featureNameKebab}}-list` (or `:feature:{{$featureNameKebab}}-detail` for detail scaffolding), plus `:core:*` modules |
| `build.gradle.kts` (root) | Root plugin classpath declarations with `apply false` following `build-gradle-kts/assets/project_build_gradle_kts_template.md` |
| `app/build.gradle.kts` | App module dependencies and Compose/Hilt configuration following `build-gradle-kts/assets/app_build_gradle_kts_template.md` |
| `gradle/libs.versions.toml` | Version Catalog defining dependencies and plugins following `build-gradle-kts/assets/libs_versions_toml_template.md` |
| `gradle-sync/verification_plan.md` | Ephemeral verification checklist (including Rule 8 AppNavHost NavGraph registration) and bottom-up compilation sequence; auto-ignored via `gradle-sync/.gitignore` and safe to delete after Gradle sync succeeds (do not commit `gradle-sync/`) |

##### Stage 6 Reference: `gradle/libs.versions.toml` (Merge missing plugins, libraries, and versions)
```toml
[versions]
agp = "9.5.3" # https://developer.android.com/build/releases/gradle-plugin
kotlin = "2.5.0" # https://github.com/JetBrains/kotlin/releases
ksp = "2.3.16" # https://github.com/google/ksp/releases
hilt = "2.61" # https://github.com/google/dagger/releases
room = "2.8.5" # https://developer.android.com/jetpack/androidx/releases/room
paging = "3.5.3" # https://developer.android.com/jetpack/androidx/releases/paging
coroutines = "1.11.0" # https://github.com/Kotlin/kotlinx.coroutines/releases
datetime = "0.8.0" # https://github.com/Kotlin/kotlinx-datetime/releases
serialization = "1.13.0" # https://github.com/Kotlin/kotlinx.serialization/releases
coil = "3.7.0" # https://github.com/coil-kt/coil/releases
retrofit = "3.0.0" # https://github.com/square/retrofit/releases
okhttp = "5.5.1" # https://github.com/square/okhttp/releases
work = "2.12.0" # https://developer.android.com/jetpack/androidx/releases/work
hiltWork = "1.4.0" # https://developer.android.com/jetpack/androidx/releases/hilt
hiltNavigationCompose = "1.4.0" # https://developer.android.com/jetpack/androidx/releases/hilt
navigation3 = "1.2.2" # https://developer.android.com/jetpack/androidx/releases/navigation3
# navigationCompose = "2.10.2" # https://developer.android.com/jetpack/androidx/releases/navigation
coreKtx = "1.20.0" # https://developer.android.com/jetpack/androidx/releases/core
annotation = "1.11.0" # https://developer.android.com/jetpack/androidx/releases/annotation
lifecycle = "2.11.1" # https://developer.android.com/jetpack/androidx/releases/lifecycle
activityCompose = "1.13.1" # https://developer.android.com/jetpack/androidx/releases/activity
composeBom = "2026.12.00" # https://developer.android.com/develop/ui/compose/bom
# firebaseBom = "35.3.0" # https://firebase.google.com/support/release-notes/android
junit = "4.13.2" # https://github.com/junit-team/junit4/releases
junitVersion = "1.3.0" # https://developer.android.com/jetpack/androidx/releases/test
espressoCore = "3.7.0" # https://developer.android.com/jetpack/androidx/releases/test
androidxTestCore = "1.7.0" # https://developer.android.com/jetpack/androidx/releases/test
mockk = "1.14.13" # https://github.com/mockk/mockk/releases
robolectric = "4.18.1" # https://github.com/robolectric/robolectric/releases

[libraries]
androidx-core-ktx = { group = "androidx.core", name = "core-ktx", version.ref = "coreKtx" }
androidx-annotation = { group = "androidx.annotation", name = "annotation", version.ref = "annotation" }
kotlinx-coroutines-core = { group = "org.jetbrains.kotlinx", name = "kotlinx-coroutines-core", version.ref = "coroutines" }
kotlinx-coroutines-android = { group = "org.jetbrains.kotlinx", name = "kotlinx-coroutines-android", version.ref = "coroutines" }
kotlinx-coroutines-test = { group = "org.jetbrains.kotlinx", name = "kotlinx-coroutines-test", version.ref = "coroutines" }
kotlinx-datetime = { group = "org.jetbrains.kotlinx", name = "kotlinx-datetime", version.ref = "datetime" }
kotlinx-serialization-json = { group = "org.jetbrains.kotlinx", name = "kotlinx-serialization-json", version.ref = "serialization" }
javax-inject = { group = "javax.inject", name = "javax.inject", version = "1" }
androidx-activity-compose = { group = "androidx.activity", name = "activity-compose", version.ref = "activityCompose" }
androidx-compose-bom = { group = "androidx.compose", name = "compose-bom", version.ref = "composeBom" }
androidx-compose-foundation = { group = "androidx.compose.foundation", name = "foundation" }
androidx-compose-material3 = { group = "androidx.compose.material3", name = "material3" }
androidx-compose-material-icons-core = { group = "androidx.compose.material", name = "material-icons-core" }
androidx-compose-material-icons-extended = { group = "androidx.compose.material", name = "material-icons-extended" }
androidx-compose-ui = { group = "androidx.compose.ui", name = "ui" }
androidx-compose-ui-tooling-preview = { group = "androidx.compose.ui", name = "ui-tooling-preview" }
androidx-lifecycle-runtime-ktx = { group = "androidx.lifecycle", name = "lifecycle-runtime-ktx", version.ref = "lifecycle" }
androidx-lifecycle-viewmodel-ktx = { group = "androidx.lifecycle", name = "lifecycle-viewmodel-ktx", version.ref = "lifecycle" }
androidx-lifecycle-viewmodel-savedstate = { group = "androidx.lifecycle", name = "lifecycle-viewmodel-savedstate", version.ref = "lifecycle" }
androidx-lifecycle-viewmodel-compose = { group = "androidx.lifecycle", name = "lifecycle-viewmodel-compose", version.ref = "lifecycle" }
androidx-lifecycle-runtime-compose = { group = "androidx.lifecycle", name = "lifecycle-runtime-compose", version.ref = "lifecycle" }
androidx-hilt-navigation-compose = { group = "androidx.hilt", name = "hilt-navigation-compose", version.ref = "hiltNavigationCompose" }
androidx-navigation3-runtime = { group = "androidx.navigation3", name = "navigation3-runtime", version.ref = "navigation3" }
androidx-navigation3-ui = { group = "androidx.navigation3", name = "navigation3-ui", version.ref = "navigation3" }
androidx-lifecycle-viewmodel-navigation3 = { group = "androidx.lifecycle", name = "lifecycle-viewmodel-navigation3", version.ref = "lifecycle" }
# androidx-navigation-compose = { group = "androidx.navigation", name = "navigation-compose", version.ref = "navigationCompose" }
coil-compose = { group = "io.coil-kt.coil3", name = "coil-compose", version.ref = "coil" }
coil-network-okhttp = { group = "io.coil-kt.coil3", name = "coil-network-okhttp", version.ref = "coil" }
okhttp = { group = "com.squareup.okhttp3", name = "okhttp", version.ref = "okhttp" }
mockwebserver = { group = "com.squareup.okhttp3", name = "mockwebserver", version.ref = "okhttp" }
retrofit = { group = "com.squareup.retrofit2", name = "retrofit", version.ref = "retrofit" }
retrofit-converter-kotlinx-serialization = { group = "com.squareup.retrofit2", name = "converter-kotlinx-serialization", version.ref = "retrofit" }
androidx-room-runtime = { group = "androidx.room", name = "room-runtime", version.ref = "room" }
androidx-room-ktx = { group = "androidx.room", name = "room-ktx", version.ref = "room" }
androidx-room-paging = { group = "androidx.room", name = "room-paging", version.ref = "room" }
androidx-room-compiler = { group = "androidx.room", name = "room-compiler", version.ref = "room" }
androidx-paging-runtime = { group = "androidx.paging", name = "paging-runtime", version.ref = "paging" }
androidx-paging-compose = { group = "androidx.paging", name = "paging-compose", version.ref = "paging" }
androidx-work-runtime-ktx = { group = "androidx.work", name = "work-runtime-ktx", version.ref = "work" }
androidx-work-testing = { group = "androidx.work", name = "work-testing", version.ref = "work" }
androidx-hilt-work = { group = "androidx.hilt", name = "hilt-work", version.ref = "hiltWork" }
androidx-hilt-compiler = { group = "androidx.hilt", name = "hilt-compiler", version.ref = "hiltWork" }
# firebase-bom = { group = "com.google.firebase", name = "firebase-bom", version.ref = "firebaseBom" }
# firebase-messaging = { group = "com.google.firebase", name = "firebase-messaging" }
hilt-android = { group = "com.google.dagger", name = "hilt-android", version.ref = "hilt" }
hilt-compiler = { group = "com.google.dagger", name = "hilt-compiler", version.ref = "hilt" }
hilt-android-testing = { group = "com.google.dagger", name = "hilt-android-testing", version.ref = "hilt" }
kotlin-metadata-jvm = { group = "org.jetbrains.kotlin", name = "kotlin-metadata-jvm", version.ref = "kotlin" }
junit = { group = "junit", name = "junit", version.ref = "junit" }
androidx-junit = { group = "androidx.test.ext", name = "junit", version.ref = "junitVersion" }
androidx-espresso-core = { group = "androidx.test.espresso", name = "espresso-core", version.ref = "espressoCore" }
androidx-test-core = { group = "androidx.test", name = "core-ktx", version.ref = "androidxTestCore" }
mockk = { group = "io.mockk", name = "mockk", version.ref = "mockk" }
robolectric = { group = "org.robolectric", name = "robolectric", version.ref = "robolectric" }

[plugins]
android-application = { id = "com.android.application", version.ref = "agp" }
android-library = { id = "com.android.library", version.ref = "agp" }
kotlin-jvm = { id = "org.jetbrains.kotlin.jvm", version.ref = "kotlin" }
kotlin-serialization = { id = "org.jetbrains.kotlin.plugin.serialization", version.ref = "kotlin" }
compose = { id = "org.jetbrains.kotlin.plugin.compose", version.ref = "kotlin" }
hilt = { id = "com.google.dagger.hilt.android", version.ref = "hilt" }
ksp = { id = "com.google.devtools.ksp", version.ref = "ksp" }
```

##### Stage 6 Reference: Root `build.gradle.kts` (Declare subproject plugins with `apply false`)
```kotlin
// Top-level build file where you can add configuration options common to all sub-projects/modules.
plugins {
    alias(libs.plugins.android.application) apply false
    alias(libs.plugins.android.library) apply false
    alias(libs.plugins.kotlin.jvm) apply false
    alias(libs.plugins.kotlin.serialization) apply false
    alias(libs.plugins.compose) apply false
    alias(libs.plugins.hilt) apply false
    alias(libs.plugins.ksp) apply false
}
```

### Inputs / Variables:
- `featureNamePascal`: "{{$featureNamePascal}}" (e.g. `Article`)
- `featureNameKebab`: "{{$featureNameKebab}}" (e.g. `article`)
- `packageRoot`: "{{$packageRoot}}" (e.g. `com.example.fooapp.feature.article`)
- `fields`: {{$fieldsJson}} (JSON array of custom fields: `[{"name": "author", "type": "String"}, {"name": "readTimeMin", "type": "Int"}]`)

### Generation Directive:
Generate each file in full with exact imports and annotations in the strict 6-stage bottom-up order. Do NOT use placeholder comments (e.g., `// TODO: implement`).
```

---

## 2. Dedicated Detail Model Prompt Extension (Pattern 2 - Explicit Opt-In)

### _Pattern 2: Detail Prompt_
When the user prompt explicitly requests a **"detail item model"** (or **"dedicated detail model"**) (e.g., *"Scaffold a new 'Article' detail feature using a detail item model with bobkt templates."*), the agent **MUST** activate Pattern 2 (vrickey123 specification) and substitute the following dedicated detail templates in place of the default Pattern 1 templates:

### Pattern 2 Bottom-Up Template Substitution Table:

| Compilation Stage | Pattern 2 Canonical Foo Template | Target Output File | Target Package | Role & Description |
|:---|:---|:---|:---|:---|
| **Stage 2: Feature-API** | `data-model/assets/FooDetailTemplate.md` | `{{$featureNamePascal}}Detail.kt` | `{{$packageRoot}}.api.model` | Dedicated full-content domain entity with polymorphic insets |
| **Stage 2: Feature-API** | `data-model/assets/DetailInsetItemTemplate.md` | `DetailInsetItem.kt` | `{{$packageRoot}}.api.model` | Heterogeneous polymorphic content blocks (Paragraph, Image, Video, Header, Quote) |
| **Stage 2: Feature-API** | `data-repository/assets/OfflineFirstFooDetailRepositoryTemplate.md` (Part 1) | `{{$featureNamePascal}}DetailRepository.kt` | `{{$packageRoot}}.api.repository` | Dedicated detail repository interface |
| **Stage 2: Feature-API** | `domain-usecase/assets/RefreshFooDetailUseCaseTemplate.md` | `Refresh{{$featureNamePascal}}DetailUseCase.kt` | `{{$packageRoot}}.api.usecase` | Dedicated detail refresh use case |
| **Stage 3: Feature-Data** | `core-network/assets/NetworkDetailTemplate.md` | `Network{{$featureNamePascal}}Detail.kt` | `com.example.fooapp.core.network.model` | Wire model with polymorphic insets |
| **Stage 3: Feature-Data** | `core-database-item-dao/assets/DetailEntityTemplate.md` | `{{$featureNamePascal}}DetailEntity.kt` | `com.example.fooapp.core.database.entity` | Room table for full detail payload |
| **Stage 3: Feature-Data** | `core-database-item-dao/assets/FooDetailEntityDaoTemplate.md` | `{{$featureNamePascal}}DetailEntityDao.kt` | `com.example.fooapp.core.database.dao` | Room DAO for detail queries |
| **Stage 3: Feature-Data** | `data-repository/assets/OfflineFirstFooDetailRepositoryTemplate.md` (Part 2) | `OfflineFirst{{$featureNamePascal}}DetailRepository.kt` | `{{$packageRoot}}.data.repository` | L1 StateFlow + L2 Room detail repository implementation |
| **Stage 3: Feature-Data** | `data-repository/assets/FooDetailMapperTemplate.md` | `{{$featureNamePascal}}DetailMapper.kt` | `{{$packageRoot}}.data.mapper` | Network <-> Entity <-> Domain detail mappers |
| **Stage 3: Feature-Data** | `arch-hilt-dependency-injection/assets/FooDetailHiltModuleTemplate.md` | `{{$featureNamePascal}}DetailHiltModule.kt` | `{{$packageRoot}}.data.di` | Hilt `@Binds` module for detail repository |
| **Stage 4: Feature Detail UI** | `ui-viewmodel/assets/FooDetailViewModelTemplate_Pattern2.md` | `{{$featureNamePascal}}DetailViewModel.kt` | `{{$packageRoot}}.ui` | ViewModel exposing `FooDetailPattern2UiState` in `:feature:{{$featureNameKebab}}-detail` |
| **Stage 4: Feature Detail UI** | `ui-screen/assets/FooDetailScreenTemplate_Pattern2.md` | `{{$featureNamePascal}}DetailScreen.kt` | `{{$packageRoot}}.ui` | Screen rendering polymorphic insets via `LazyColumn` in `:feature:{{$featureNameKebab}}-detail` |

> [!IMPORTANT]
> **Enforcement Rule**:
> 1. List and detail presentations MUST be in separate modules (`:feature:{{$featureNameKebab}}-list` vs `:feature:{{$featureNameKebab}}-detail`). NEVER generate both screens in one module.
> 2. If the prompt does NOT contain `"detail item model"` (or `"dedicated detail model"`), the agent MUST NEVER generate the Pattern 2 files above. It must strictly adhere to the default Pattern 1 substitution table.
