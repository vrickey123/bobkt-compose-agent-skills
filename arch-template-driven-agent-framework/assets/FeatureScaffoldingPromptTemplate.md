# Feature Scaffolding Prompt Template

This asset provides a standardized, battle-tested prompt template for AI coding agents (or Semantic Kernel / AutoGen semantic functions) to deterministically scaffold a complete feature from the canonical `Foo` templates.

---

## 1. Prompt Definition

```markdown
You are an expert Android Mobile Platform Engineer specializing in the Return Zero Android App Template architecture (Clean Architecture, Jetpack Compose, Offline-First UDF, Coroutines/Flow, Room, and Hilt).

### Task:
Scaffold a production-ready Android feature named `{{$featureNamePascal}}` (e.g., `Article`, `Podcast`, `Bookmark`) under the package `{{$packageRoot}}` (e.g., `com.example.fooapp.feature.article`) using project structure mode `{{$projectStructure}}` (`"multi-module"` default | `"single-module"` opt-in).

> [!IMPORTANT]
> **Project Structure Selection (Multi-Module Default vs. Single-Module `:app` Opt-In)**:
> Choose the project layout based on the user's prompt:
> - **Multi-Module App (Default)**: When the prompt omits module topology or explicitly requests `"multi-module"`, create Gradle subprojects (`:app`, `:feature:{{$featureNameKebab}}-list-api`, `:feature:{{$featureNameKebab}}-list-data`, `:feature:{{$featureNameKebab}}-list`, `:feature:{{$featureNameKebab}}-detail`, and `:core:*`) following `arch-multi-module-project-structure/assets/MultiModuleProjectStructureTemplate_*`.
> - **Single-Module App (Explicit Opt-In)**: When the prompt explicitly requests a `"single-module"` app (e.g., `"single-module app"`, `"single-module"`, `"single :app module"`), create **ONE Android `:app` module** (`include(":app")` ONLY in `settings.gradle.kts`) and map the entire `arch-multi-module-project-structure` hierarchy into **Kotlin packages** under `app/src/main/kotlin/<rootPackage>/` instead of separate Gradle modules, following `arch-multi-module-project-structure/assets/SingleModuleProjectStructureTemplate_*`.
>   - Do **NOT** create `:core:*` or `:feature:*` subproject directories or submodule `build.gradle.kts` files.
>   - Preserve all Clean Architecture dependency boundaries at the package level (`feature.<name>_{list,detail}.ui -> feature.<name>_{list,detail}.api <- feature.<name>_{list,detail}.data`, zero `android.*` imports in `*.api.*`, and zero `feature.*` imports in `core.*`).
>   - Consolidate all runtime, Compose, Hilt, Room, Retrofit, OkHttp, WorkManager, and Coil dependencies into `app/build.gradle.kts`.

> [!IMPORTANT]
> **Scaffolding Scope & List/Detail Separation**:
> List and detail presentations MUST NEVER be merged into a single module or flat package (e.g. `:feature:article` or `feature.article.ui`).
> - In **Multi-Module** prompts (or feature-scoped single-module prompts), each prompt scaffolds either the list feature (`:feature:{{$featureNameKebab}}-list` / `feature.{{$featureNameSnake}}_list.*`) OR the detail feature (`:feature:{{$featureNameKebab}}-detail` / `feature.{{$featureNameSnake}}_detail.*`).
> - In a **Single-Module App** prompt (`"Scaffold a new single-module '{{$featureNamePascal}}' app with bobkt templates."`), scaffold the complete single `:app` module with `core.*`, `navigation/`, and separate `feature.{{$featureNameSnake}}_list.{api,data,ui}` and `feature.{{$featureNameSnake}}_detail.{api,ui}` packages.
>
> **Multi-Module Prompts (Default)**:
> - **Pattern 1: Shared Item Model (Default - List)**:
>   _Pattern 1: List Prompt_
>   `"Scaffold a new '{{$featureNamePascal}}' list feature with bobkt templates."` *(or `"Scaffold a new '{{$featureNamePascal}}' feature with bobkt templates."`)*
>   Scaffolds the list feature triad (`:feature:{{$featureNameKebab}}-list-api`, `:feature:{{$featureNameKebab}}-list-data`, and `:feature:{{$featureNameKebab}}-list`). It MUST NOT generate detail screens or detail ViewModels.
> - **Pattern 1: Shared Item Model (Default - Detail)**:
>   _Pattern 1: Detail Prompt_
>   `"Scaffold a new '{{$featureNamePascal}}' detail feature with bobkt templates."`
>   Scaffolds `:feature:{{$featureNameKebab}}-detail` consuming `{{$featureNamePascal}}Item` from `:feature:{{$featureNameKebab}}-list-api` via shared `{{$featureNamePascal}}sRepository`.
> - **Pattern 2: Separate Detail Model (Explicit Opt-In)**:
>   _Pattern 2: Detail Prompt_
>   `"Scaffold a new '{{$featureNamePascal}}' detail feature using a detail item model with bobkt templates."`
>   Strictly gated; scaffolds dedicated `{{$featureNamePascal}}Detail` entities, `:feature:{{$featureNameKebab}}-detail-api`, `:feature:{{$featureNameKebab}}-detail-data`, and `:feature:{{$featureNameKebab}}-detail`.
>
> **Single-Module Prompts (`:app` Only — Explicit Opt-In)**:
> - **Pattern 1: Shared Item Model (Default - Full Single-Module App)**:
>   _Single-Module Pattern 1: App Prompt_
>   `"Scaffold a new single-module '{{$featureNamePascal}}' app with bobkt templates."`
>   Scaffolds one `:app` module (`include(":app")` only) with `core.*` packages, `feature.{{$featureNameSnake}}_list.{api,data,ui}`, `feature.{{$featureNameSnake}}_detail.{api,ui}` (sharing `{{$featureNamePascal}}Item` and `{{$featureNamePascal}}sRepository` via `feature.{{$featureNameSnake}}_list.api`), and root `navigation/AppNavHost` under `app/src/main/kotlin/<rootPackage>/`.
> - **Pattern 1: Shared Item Model (Incremental Feature Scope)**:
>   _Single-Module Pattern 1: List Prompt_
>   `"Scaffold a new single-module '{{$featureNamePascal}}' list feature with bobkt templates."`
>   Scaffolds `:app` only with core packages (`core.*`) and list packages (`feature.{{$featureNameSnake}}_list.{api,data,ui}`). MUST NOT generate detail screens or detail ViewModels.
>   _Single-Module Pattern 1: Detail Prompt_
>   `"Scaffold a new single-module '{{$featureNamePascal}}' detail feature with bobkt templates."`
>   Scaffolds detail packages (`feature.{{$featureNameSnake}}_detail.{api,ui}`) inside `:app` consuming `{{$featureNamePascal}}Item` and `{{$featureNamePascal}}sRepository` from `feature.{{$featureNameSnake}}_list.api`.
> - **Pattern 2: Separate Detail Model (Explicit Opt-In)**:
>   _Single-Module Pattern 2: Detail Prompt_
>   `"Scaffold a new single-module '{{$featureNamePascal}}' app using a detail item model with bobkt templates."` *(or `"Scaffold a new single-module '{{$featureNamePascal}}' detail feature using a detail item model with bobkt templates."`)*
>   Strictly gated; scaffolds dedicated `{{$featureNamePascal}}Detail` and `DetailInsetItem` packages (`feature.{{$featureNameSnake}}_detail.{api,data,ui}`, plus `core.database.*` & `core.network.model.*`) inside `:app` only.

### High-Level Six-Stage Bottom-Up Execution Order:
To ensure every imported symbol exists and code compiles cleanly without unresolved type errors, generate the files **STRICTLY IN BOTTOM-UP ORDER** (using Gradle subprojects in Multi-Module mode, or packages inside `app/src/main/kotlin/<rootPackage>/` in Single-Module mode):

1. **Stage 1: Core Infrastructure Verification & Greenfield Scaffolding**:
   - **Multi-Module**: In greenfield projects (or when `:core` modules are missing or lack `build.gradle.kts`), scaffold `:core:concurrency`, `:core:utils`, `:core:database` (app-wide `AppDatabase` singleton, Room schema, and DAOs), `:core:network`, `:core:outbox-dispatcher`, `:core:ui`, and `:core:design-system` before proceeding to Stage 2. In established projects, verify each referenced `:core:*` module has a valid `build.gradle.kts` and is registered in `settings.gradle.kts`.
   - **Single-Module**: Scaffold (or verify) the exact same core packages directly inside `:app` under `app/src/main/kotlin/<rootPackage>/core/{concurrency,utils,database,network,outbox,ui,design_system}/` with zero submodule `build.gradle.kts` files.
2. **Stage 2: Feature-API Layer (`:feature:{{$featureNameKebab}}-list-api` module OR `feature.{{$featureNameSnake}}_list.api` package in `:app`)**:
   - Pure Kotlin domain entities, repository interfaces, and use cases.
   - Zero `android.*` or Compose imports (enforced by Gradle in multi-module mode and by strict package hygiene in single-module mode).
3. **Stage 3: Feature-Data Layer (`:feature:{{$featureNameKebab}}-list-data` module OR `feature.{{$featureNameSnake}}_list.data` + `core.{database,network}` packages in `:app`)**:
   - Room SQLite entities, DAOs, mappers, repository implementations with L1 StateFlow + L2 Room cache, and Hilt `@Binds` module.
   - Depends on/imports Feature-API and Core Database/Network/Outbox contracts.
4. **Stage 4: Feature UI Layer (`:feature:{{$featureNameKebab}}-list` / `-detail` module OR `feature.{{$featureNameSnake}}_list.ui` / `feature.{{$featureNameSnake}}_detail.ui` package in `:app`)**:
   - **For List Feature**: Scaffold UI State (`{{$featureNamePascal}}ListUiState`), ViewModel (`{{$featureNamePascal}}ListViewModel` with `WhileSubscribed(5_000)`), stateless Screen (`{{$featureNamePascal}}ListScreen`, zero internal `Scaffold`), Route, and Card. Imports Feature-API and Core UI; NEVER imports Feature-Data implementations.
   - **For Detail Feature (Pattern 1)**: Scaffold Detail UI State (`{{$featureNamePascal}}DetailUiState`), ViewModel (`{{$featureNamePascal}}DetailViewModel`), stateless Screen (`{{$featureNamePascal}}DetailScreen`), and Route. Consumes shared `FooItemsRepository` from the list feature's API contract.
5. **Stage 5: App Root & Navigation Integration (`:app`)**:
   - Navigation graph registration in `navigation/AppNavHost.kt` and `navigation/{{$featureNamePascal}}NavGraph.kt`, plus root Hilt assembly (`MainActivity`, `MainApplication`, `App`, `AppScaffold`).
6. **Stage 6: Project Gradle Sync & Verification**:
   - **Multi-Module**: Configure root build files (`enableFeaturePreview("TYPESAFE_PROJECT_ACCESSORS")` in `settings.gradle.kts`, plugin classpath declarations with `apply false` in root `build.gradle.kts`, and `gradle/libs.versions.toml`), register all `:core:*` and `:feature:*` modules in `settings.gradle.kts`, and verify with sequential bottom-up compilation.
   - **Single-Module**: Configure `settings.gradle.kts` with ONLY `include(":app")` (no `TYPESAFE_PROJECT_ACCESSORS`, no `:core:*` or `:feature:*` includes), configure root `build.gradle.kts` and `gradle/libs.versions.toml`, consolidate all dependencies into `app/build.gradle.kts`, and verify with `./gradlew :app:compileDebugKotlin` and `./gradlew :app:assembleDebug`.

### Architectural Invariants (Must Strictly Adhere):
1. **Triad Separation (Modules or Packages)**: Pure domain in `-api` module (`*.api` package), persistence/networking in `-data` module (`*.data` package), presentation in UI module (`*.ui` package).
2. **List and Detail Separation**: List and detail presentations MUST live in separate modules in multi-module mode (`:feature:{{$featureNameKebab}}-list` vs `:feature:{{$featureNameKebab}}-detail`) OR separate packages in single-module mode (`feature.{{$featureNameSnake}}_list.*` vs `feature.{{$featureNameSnake}}_detail.*`). NEVER bundle list and detail screens into a single flat module or package (e.g., `:feature:article` or `feature.article.ui`). Feature-scoped prompts build EITHER list OR detail; full single-module app prompts (`"Scaffold a new single-module '<Name>' app..."`) build both in separate `feature.<name>_list.*` and `feature.<name>_detail.*` packages inside `:app`.
3. **Pure Kotlin Domain**: Zero `android.*` or Compose imports in the `-api` module (multi-module) or `*.api.*` packages (single-module).
4. **Single Root Scaffold**: Do NOT place a `Scaffold` composable inside `{{$featureNamePascal}}ListScreen` or `{{$featureNamePascal}}DetailScreen`. Delegate top bar, bottom bar, and snackbar host to root `AppNav`.
5. **StateFlow Lifecycle**: ViewModels must expose `StateFlow<...UiState>` via `stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), Loading)`.
6. **Two-Tier Cache & Atomic Outbox**: Repository must provide an L1 in-memory `MutableStateFlow` (<100ms cold start) and execute local DB update + outbox insertion inside a single Room `@Transaction`.
7. **Card & Shared UI Reuse**: Reuse `:core:ui` (or `core.ui` package) components (`OfflineBanner`, `EmptyState`, `ErrorState`, `EngagementRow`) rather than creating local duplicates.
8. **Pattern Routing Guardrail (Default Pattern 1 vs Explicit Pattern 2)**:
   - **Pattern 1: Shared Item Model (Default - List)**:
     _Pattern 1: List Prompt_: `"Scaffold a new 'Article' feature with bobkt templates."` (or single-module equivalent) &rarr; Builds list feature consuming `FooItem` from list API.
   - **Pattern 1: Shared Item Model (Default - Detail)**:
     _Pattern 1: Detail Prompt_: `"Scaffold a new 'Article Detail' feature with bobkt templates."` (or single-module equivalent) &rarr; Builds detail feature consuming `FooItem` via shared `FooItemsRepository`.
   - **Pattern 2: Separate Detail Model (Explicit Opt-In)**:
     _Pattern 2: Detail Prompt_: `"Scaffold a new 'Article' detail feature using a detail item model with bobkt templates."` (or single-module equivalent) &rarr; MUST ONLY be used when the prompt explicitly requests `"detail item model"` (or `"dedicated detail model"`). Builds dedicated `FooDetail` repository/DAO/screens.
9. **AppDatabase Database Name Customization**: In `AppDatabaseHiltModule` (or `DatabaseHiltModule`), the database file name passed to `Room.databaseBuilder` MUST NOT be equal to `"fooApp-appdatabase.db"`. The placeholder `"fooApp"` MUST be replaced with the consuming project's app name (e.g., `"{{$featureNameCamel}}App-appdatabase.db"` or `"${appName}-appdatabase.db"`).
10. **Core Infrastructure Verification & Build Registration**:
    - **Multi-Module**: Verify all `:core:*` modules (`:core:concurrency`, `:core:utils`, `:core:network`, `:core:database`, `:core:outbox-dispatcher`, `:core:ui`, `:core:design-system`) possess valid `build.gradle.kts` files and are registered via `include(":core:*")` in `settings.gradle.kts`. If `:core` modules are missing, scaffold them before proceeding.
    - **Single-Module**: Verify `settings.gradle.kts` contains ONLY `include(":app")` (zero `:core:*` or `:feature:*` Gradle subprojects), all `core.*` packages exist under `app/src/main/kotlin/<rootPackage>/core/`, and `app/build.gradle.kts` declares all Compose, Hilt, Room, Retrofit, OkHttp, WorkManager, and Coil dependencies.
    - In both modes, ensure root `gradle/libs.versions.toml` and root `build.gradle.kts` declare all required plugins and dependencies with `apply false`.
11. **Project Structure Routing Guardrail (Multi-Module Default vs. Single-Module Opt-In)**:
    - Default to **Multi-Module** (`arch-multi-module-project-structure/assets/MultiModuleProjectStructureTemplate_*`) unless the user explicitly prompts for a `"single-module"` app (or `"single :app module"`).
    - When `"single-module"` is requested, create ONE Android `:app` module (`include(":app")` only) with the `arch-multi-module-project-structure` layers organized as packages (`arch-multi-module-project-structure/assets/SingleModuleProjectStructureTemplate_*`).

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
| `arch-mobile-client-unidirectional-data-flow/assets/FooListViewModelTemplate_MVVM.md` | `{{$featureNamePascal}}ListViewModel.kt` | `{{$packageRoot}}.ui` | Hilt ViewModel with `stateIn(5_000)` and guarded `.onStart` initial refresh via `RefreshFooItemsUseCase` (use `ui-viewmodel/assets/FooListPullToRefreshViewModelTemplate.md` + `FooListScreenStaleWhileRevalidateTemplate.md` for pull-to-refresh) |
| `ui-screen/assets/FooListScreenTemplate.md` | `{{$featureNamePascal}}ListScreen.kt` | `{{$packageRoot}}.ui` | Stateless screen & stateful route |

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
| `app/src/main/kotlin/.../navigation/{{$featureNamePascal}}NavGraph.kt` | Feature navigation graph extension function |
| `app/src/main/kotlin/.../navigation/AppNavHost.kt` | Root AppNavHost registering nested feature NavGraph following `app-navigation/assets/NavHostNestedNavGraphTemplate.md` |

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
agp = "8.7.3" # or 9.4.1+
kotlin = "2.0.21" # or 2.3.20 for AGP 9.x+
ksp = "2.0.21-1.0.28" # or 2.3.12 for AGP 9.x+
hilt = "2.51.1" # or 2.59.2 for AGP 9.x+
room = "2.6.1" # or 2.7.2 for AGP 9.x+
coroutines = "1.9.0"
datetime = "0.6.1"
serialization = "1.13.0"
coil = "2.7.0"
retrofit = "3.0.0"
okhttp = "5.5.1"
work = "2.10.0"
hiltWork = "1.2.0"
hiltNavigationCompose = "1.2.0"
navigation3 = "1.3.0-alpha07"
# navigationCompose = "2.10.2"
coreKtx = "1.15.0"
lifecycle = "2.8.7"
composeBom = "2024.11.00"

[libraries]
androidx-core-ktx = { group = "androidx.core", name = "core-ktx", version.ref = "coreKtx" }
kotlinx-coroutines-core = { group = "org.jetbrains.kotlinx", name = "kotlinx-coroutines-core", version.ref = "coroutines" }
kotlinx-coroutines-test = { group = "org.jetbrains.kotlinx", name = "kotlinx-coroutines-test", version.ref = "coroutines" }
kotlinx-datetime = { group = "org.jetbrains.kotlinx", name = "kotlinx-datetime", version.ref = "datetime" }
kotlinx-serialization-json = { group = "org.jetbrains.kotlinx", name = "kotlinx-serialization-json", version.ref = "serialization" }
javax-inject = { group = "javax.inject", name = "javax.inject", version = "1" }
androidx-compose-bom = { group = "androidx.compose", name = "compose-bom", version.ref = "composeBom" }
androidx-compose-material3 = { group = "androidx.compose.material3", name = "material3" }
androidx-compose-ui = { group = "androidx.compose.ui", name = "ui" }
androidx-compose-ui-tooling-preview = { group = "androidx.compose.ui", name = "ui-tooling-preview" }
androidx-lifecycle-viewmodel-compose = { group = "androidx.lifecycle", name = "lifecycle-viewmodel-compose", version.ref = "lifecycle" }
androidx-hilt-navigation-compose = { group = "androidx.hilt", name = "hilt-navigation-compose", version.ref = "hiltNavigationCompose" }
androidx-navigation3-runtime = { group = "androidx.navigation3", name = "navigation3-runtime", version.ref = "navigation3" }
androidx-navigation3-ui = { group = "androidx.navigation3", name = "navigation3-ui", version.ref = "navigation3" }
androidx-lifecycle-viewmodel-navigation3 = { group = "androidx.lifecycle", name = "lifecycle-viewmodel-navigation3", version.ref = "lifecycle" }
# androidx-navigation-compose = { group = "androidx.navigation", name = "navigation-compose", version.ref = "navigationCompose" }
coil-compose = { group = "io.coil-kt", name = "coil-compose", version.ref = "coil" }
okhttp = { group = "com.squareup.okhttp3", name = "okhttp", version.ref = "okhttp" }
mockwebserver = { group = "com.squareup.okhttp3", name = "mockwebserver", version.ref = "okhttp" }
retrofit = { group = "com.squareup.retrofit2", name = "retrofit", version.ref = "retrofit" }
retrofit-converter-kotlinx-serialization = { group = "com.squareup.retrofit2", name = "converter-kotlinx-serialization", version.ref = "retrofit" }
androidx-room-runtime = { group = "androidx.room", name = "room-runtime", version.ref = "room" }
androidx-room-ktx = { group = "androidx.room", name = "room-ktx", version.ref = "room" }
androidx-room-compiler = { group = "androidx.room", name = "room-compiler", version.ref = "room" }
androidx-work-runtime-ktx = { group = "androidx.work", name = "work-runtime-ktx", version.ref = "work" }
androidx-hilt-work = { group = "androidx.hilt", name = "hilt-work", version.ref = "hiltWork" }
androidx-hilt-compiler = { group = "androidx.hilt", name = "hilt-compiler", version.ref = "hiltWork" }
hilt-android = { group = "com.google.dagger", name = "hilt-android", version.ref = "hilt" }
hilt-compiler = { group = "com.google.dagger", name = "hilt-compiler", version.ref = "hilt" }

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
- `projectStructure`: "{{$projectStructure}}" (`"multi-module"` default | `"single-module"` opt-in)
- `featureNamePascal`: "{{$featureNamePascal}}" (e.g. `Article`)
- `featureNameKebab`: "{{$featureNameKebab}}" (e.g. `article`)
- `featureNameSnake`: "{{$featureNameSnake}}" (e.g. `article`)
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
> 1. List and detail presentations MUST be in separate modules in multi-module mode (`:feature:{{$featureNameKebab}}-list` vs `:feature:{{$featureNameKebab}}-detail`) OR separate packages in single-module mode (`feature.{{$featureNameSnake}}_list.*` vs `feature.{{$featureNameSnake}}_detail.*`). NEVER generate both screens in one module or flat package.
> 2. If the prompt does NOT contain `"detail item model"` (or `"dedicated detail model"`), the agent MUST NEVER generate the Pattern 2 files above. It must strictly adhere to the default Pattern 1 substitution table.

---

## 3. Single-Module App (`:app` Only) Prompt Extension (Explicit Opt-In)

When the user prompt explicitly requests a **"single-module"** app (e.g., *"Scaffold a new single-module 'Article' app with bobkt templates."*), the agent **MUST** activate Single-Module mode (`projectStructure = "single-module"`) and create ONE Android `:app` module where the `arch-multi-module-project-structure` layers become Kotlin packages inside `app/src/main/kotlin/<rootPackage>/`.

### Module-to-Package Mapping Table (`app/src/main/kotlin/<rootPackage>/`)

| Multi-Module Gradle Path | Single-Module `:app` Directory (`app/src/main/kotlin/<root>/...`) | Target Package (`<root>.*`) |
|:---|:---|:---|
| `:app` (`ui/`, `navigation/`, `di/`) | `ui/`, `navigation/`, `di/` | `<root>.{ui,navigation,di}` |
| `:feature:{{$featureNameKebab}}-list` | `feature/{{$featureNameSnake}}_list/ui/` | `<root>.feature.{{$featureNameSnake}}_list.ui` |
| `:feature:{{$featureNameKebab}}-list-data` | `feature/{{$featureNameSnake}}_list/data/{repository,mapper,di}/` | `<root>.feature.{{$featureNameSnake}}_list.data.*` |
| `:feature:{{$featureNameKebab}}-list-api` | `feature/{{$featureNameSnake}}_list/api/{model,repository,usecase}/` | `<root>.feature.{{$featureNameSnake}}_list.api.*` |
| `:feature:{{$featureNameKebab}}-detail` | `feature/{{$featureNameSnake}}_detail/ui/` | `<root>.feature.{{$featureNameSnake}}_detail.ui` |
| `:feature:{{$featureNameKebab}}-detail-data` | `feature/{{$featureNameSnake}}_detail/data/{repository,mapper,di}/` | `<root>.feature.{{$featureNameSnake}}_detail.data.*` |
| `:feature:{{$featureNameKebab}}-detail-api` | `feature/{{$featureNameSnake}}_detail/api/{model,repository,usecase}/` | `<root>.feature.{{$featureNameSnake}}_detail.api.*` |
| `:core:concurrency` | `core/concurrency/di/` | `<root>.core.concurrency.di` |
| `:core:outbox-dispatcher` | `core/outbox/{data,worker,di}/` | `<root>.core.outbox.*` |
| `:core:network` | `core/network/{model,client,observer,util,auth,interceptor,di}/` | `<root>.core.network.*` |
| `:core:database` | `core/database/{entity,dao,di}/` | `<root>.core.database.*` |
| `:core:image` | `core/image/` | `<root>.core.image` |
| `:core:ui` | `core/ui/{component,error,image}/` | `<root>.core.ui.*` |
| `:core:design-system` | `core/design_system/theme/` | `<root>.core.design_system.theme` |
| `:core:utils` | `core/utils/` | `<root>.core.utils` |

> [!NOTE]
> **Single-Module Android Resource (`R`) Namespace**: Because `:app` is the only Android module, all Android resources live under `app/src/main/res/` and resolve through `<root>.R` (e.g. replace `import com.example.fooapp.core.ui.R` with `import <root>.R` in `DataErrorToStringRes.kt`).

### Single-Module Gradle Configuration Reference

1. **`settings.gradle.kts`** — Include `:app` ONLY (do NOT enable `TYPESAFE_PROJECT_ACCESSORS` or include `:core:*` / `:feature:*`):
```kotlin
pluginManagement {
    repositories {
        google {
            content {
                includeGroupByRegex("com\\.android.*")
                includeGroupByRegex("com\\.google.*")
                includeGroupByRegex("androidx.*")
            }
        }
        mavenCentral()
        gradlePluginPortal()
    }
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}

rootProject.name = "App"
include(":app")
```

2. **Root `build.gradle.kts`** — Omit `android.library` and `kotlin.jvm`:
```kotlin
plugins {
    alias(libs.plugins.android.application) apply false
    alias(libs.plugins.kotlin.serialization) apply false
    alias(libs.plugins.compose) apply false
    alias(libs.plugins.hilt) apply false
    alias(libs.plugins.ksp) apply false
}
```

3. **`app/build.gradle.kts`** — Consolidate all UI, DI, database, networking, and background sync dependencies directly inside `:app` (with zero `implementation(projects.core.*)` or `implementation(projects.feature.*)` entries):
```kotlin
plugins {
    alias(libs.plugins.android.application)
    alias(libs.plugins.compose)
    alias(libs.plugins.kotlin.serialization)
    alias(libs.plugins.ksp)
    alias(libs.plugins.hilt)
}

dependencies {
    implementation(platform(libs.androidx.compose.bom))
    implementation(libs.androidx.core.ktx)
    implementation(libs.androidx.compose.material3)
    implementation(libs.androidx.compose.ui)
    implementation(libs.androidx.compose.ui.tooling.preview)
    implementation(libs.androidx.lifecycle.viewmodel.compose)
    implementation(libs.androidx.hilt.navigation.compose)
    implementation(libs.coil.compose)

    implementation(libs.kotlinx.coroutines.core)
    implementation(libs.kotlinx.datetime)
    implementation(libs.kotlinx.serialization.json)

    implementation(libs.okhttp)
    implementation(libs.retrofit)
    implementation(libs.retrofit.converter.kotlinx.serialization)

    implementation(libs.androidx.room.runtime)
    implementation(libs.androidx.room.ktx)
    ksp(libs.androidx.room.compiler)

    implementation(libs.androidx.work.runtime.ktx)
    implementation(libs.androidx.hilt.work)
    ksp(libs.androidx.hilt.compiler)

    implementation(libs.hilt.android)
    ksp(libs.hilt.compiler)

    testImplementation(libs.junit)
    testImplementation(libs.mockwebserver)
    testImplementation(libs.kotlinx.coroutines.test)
}
```
