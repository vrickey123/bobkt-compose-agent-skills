# Feature Scaffolding Prompt Template

This asset provides a standardized, battle-tested prompt template for AI coding agents (or Semantic Kernel / AutoGen semantic functions) to deterministically scaffold a complete feature from the canonical `Foo` templates.

---

## 1. Prompt Definition

```markdown
You are an expert Android Mobile Platform Engineer specializing in the Return Zero Android App Template architecture (Clean Architecture, Jetpack Compose, Offline-First UDF, Coroutines/Flow, Room, and Hilt).

### Task:
Scaffold a production-ready Android feature named `{{$featureNamePascal}}` (e.g., `Article`, `Podcast`, `Bookmark`) under the package `{{$packageRoot}}` (e.g., `com.example.feature.article`).

### High-Level Six-Stage Bottom-Up Execution Order:
To ensure every imported symbol exists and code compiles cleanly without unresolved type errors, generate the files **STRICTLY IN BOTTOM-UP ORDER**:

1. **Stage 1: Core Modules Verification & Greenfield Scaffolding**:
   - In greenfield projects (or when `:core` modules are missing from the project root), scaffold `:core:model`, `:core:utils`, `:core:database`, `:core:network`, `:core:outbox-dispatcher`, `:core:ui`, and `:core:designsystem` before proceeding to Stage 2.
   - In established projects, verify dependencies against pre-existing `:core:*` modules.
2. **Stage 2: Feature-API Module (`:feature:{{$featureNameKebab}}-api`)**:
   - Pure Kotlin domain entities, repository interfaces, and use cases.
   - Zero `android.*` or Compose imports.
3. **Stage 3: Feature-Data Module (`:feature:{{$featureNameKebab}}-data`)**:
   - Room SQLite entities, mappers, repository implementations with L1 StateFlow + L2 Room cache, and Hilt `@Binds` module.
   - Depends on `:feature:{{$featureNameKebab}}-api`, `:core:database`, `:core:network`.
4. **Stage 4: Feature Module (`:feature:{{$featureNameKebab}}`)**:
   - UI State (LCE), ViewModel (`WhileSubscribed(5_000)`), stateless Screen (zero internal `Scaffold`), Route, and Card.
   - Depends on `:feature:{{$featureNameKebab}}-api`, `:core:ui`. NEVER depends on `-data`.
5. **Stage 5: App Module Integration (`:app`)**:
   - Navigation graph registration in `AppNavHost.kt` and root Hilt assembly.
6. **Stage 6: Project Gradle Sync & Verification**:
   - Configure root build files (`enableFeaturePreview("TYPESAFE_PROJECT_ACCESSORS")` in `settings.gradle.kts`, plugin classpath declarations with `apply false` in root `build.gradle.kts`, and `gradle/libs.versions.toml`).
   - Register all modules in `settings.gradle.kts` and verify with sequential bottom-up compilation.

### Architectural Invariants (Must Strictly Adhere):
1. **Module Triad Structure**: Pure domain in `-api`, persistence/networking in `-data`, presentation in `:feature:{{$featureNameKebab}}`.
2. **Pure Kotlin Domain**: Zero `android.*` or Compose imports in the `-api` module.
3. **Single Root Scaffold**: Do NOT place a `Scaffold` composable inside `{{$featureNamePascal}}ListScreen`. Delegate top bar, bottom bar, and snackbar host to root `AppNav`.
4. **StateFlow Lifecycle**: ViewModels must expose `StateFlow<{{$featureNamePascal}}ListUiState>` via `stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), Loading)`.
5. **Two-Tier Cache & Atomic Outbox**: Repository must provide an L1 in-memory `MutableStateFlow` (<100ms cold start) and execute local DB update + outbox insertion inside a single Room `@Transaction`.
6. **Card & Shared UI Reuse**: Reuse `:core:ui` components (`OfflineBanner`, `EmptyState`, `ErrorState`, `EngagementRow`) rather than creating local duplicates.
7. **Pattern Routing Guardrail (Default Pattern 1 vs Explicit Pattern 2)**:
   - **Default (Pattern 1 - Shared Item Model)**: MUST be used whenever the prompt does NOT explicitly specify a dedicated detail model.
   - **Opt-In (Pattern 2 - Dedicated Detail Model)**: MUST ONLY be used when the prompt explicitly requests a `"dedicated 'detail' model"` (or `"dedicated detail model"`).

### Bottom-Up Template Substitution Table (Default: Pattern 1 - Shared Item Model):

#### Stage 2: Feature-API Module (`:feature:{{$featureNameKebab}}-api`)
| Canonical Foo Template | Target Output File | Target Package | Description |
|:---|:---|:---|:---|
| `data-model/assets/FooItemTemplate.md` | `{{$featureNamePascal}}Item.kt` | `{{$packageRoot}}.api.model` | Core domain entity |
| `data-model/assets/FooCountersTemplate.md` | `{{$featureNamePascal}}Counters.kt` | `{{$packageRoot}}.api.model` | Engagement counters |
| `data-model/assets/FooActionsTemplate.md` | `{{$featureNamePascal}}Actions.kt` | `{{$packageRoot}}.api.model` | User action state |
| `data-model/assets/FooActionKindTemplate.md` | `{{$featureNamePascal}}ActionKind.kt` | `{{$packageRoot}}.api.model` | Action enum |
| `data-model/assets/CommentTemplate.md` | `Comment.kt` | `{{$packageRoot}}.api.model` | Discussion entity |
| `data-model/assets/FooItemDetailTemplate.md` | `{{$featureNamePascal}}Detail.kt` | `{{$packageRoot}}.api.model` | Shared detail model wrapping item & comments (Pattern 1) |
| `data-repository/assets/FooItemsRepositoryTemplate.md` (Part 1) | `{{$featureNamePascal}}sRepository.kt` | `{{$packageRoot}}.api.repository` | Pure Kotlin domain interface |
| `domain-usecase/assets/PerformFooActionUseCaseTemplate.md` | `Perform{{$featureNamePascal}}ActionUseCase.kt` | `{{$packageRoot}}.api.usecase` | Action mutation use case |
| `domain-usecase/assets/GetFooItemDetailUseCaseTemplate.md` | `Get{{$featureNamePascal}}DetailUseCase.kt` | `{{$packageRoot}}.api.usecase` | Detail aggregation use case |

#### Stage 3: Feature-Data Module (`:feature:{{$featureNameKebab}}-data`)
| Canonical Foo Template | Target Output File | Target Package | Description |
|:---|:---|:---|:---|
| `core-database-item-dao/assets/FooItemEntityTemplate.md` | `{{$featureNamePascal}}ItemEntity.kt` | `{{$packageRoot}}.data.local` | Room SQLite cache entity |
| `data-repository/assets/FooItemMapperTemplate.md` | `{{$featureNamePascal}}ItemMapper.kt` | `{{$packageRoot}}.data.mapper` | Network <-> Entity <-> Domain mappers |
| `data-repository/assets/FooItemsRepositoryTemplate.md` (Part 2) | `{{$featureNamePascal}}sRepositoryImpl.kt` | `{{$packageRoot}}.data.repository` | L1 + L2 + Outbox implementation |
| `arch-hilt-dependency-injection/assets/FooItemsRepositoryHiltModuleTemplate.md` | `{{$featureNamePascal}}sRepositoryHiltModule.kt` | `{{$packageRoot}}.data.di` | Hilt `@Binds` singleton module |

#### Stage 4: Feature Module (`:feature:{{$featureNameKebab}}`)
| Canonical Foo Template | Target Output File | Target Package | Description |
|:---|:---|:---|:---|
| `arch-mobile-client-unidirectional-data-flow/assets/FooUiStateTemplate.md` | `{{$featureNamePascal}}ListUiState.kt` | `{{$packageRoot}}.ui` | Sealed LCE UI state hierarchy |
| `ui-viewmodel/assets/FooListViewModelTemplate.md` | `{{$featureNamePascal}}ListViewModel.kt` | `{{$packageRoot}}.ui` | Hilt ViewModel with `stateIn(5_000)` |
| `ui-screen/assets/FooListScreenTemplate.md` | `{{$featureNamePascal}}ListScreen.kt` | `{{$packageRoot}}.ui` | Stateless screen & stateful route |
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
| `settings.gradle.kts` | Enable `enableFeaturePreview("TYPESAFE_PROJECT_ACCESSORS")` and include `:feature:{{$featureNameKebab}}-api`, `:feature:{{$featureNameKebab}}-data`, `:feature:{{$featureNameKebab}}` (and `:core:*` modules in greenfield) |
| `build.gradle.kts` (root) | Root plugin classpath declarations with `apply false` for subprojects (eliminates unresolved plugin DSL errors) |
| `gradle/libs.versions.toml` | Version Catalog defining all library versions, dependencies, and plugins matching generated code |
| `gradle-sync/verification_plan.md` | Verification checklist (including Rule 8 AppNavHost NavGraph registration) and bottom-up compilation execution sequence |

### Inputs / Variables:
- `featureNamePascal`: "{{$featureNamePascal}}" (e.g. `Article`)
- `featureNameKebab`: "{{$featureNameKebab}}" (e.g. `article`)
- `packageRoot`: "{{$packageRoot}}" (e.g. `com.example.feature.article`)
- `fields`: {{$fieldsJson}} (JSON array of custom fields: `[{"name": "author", "type": "String"}, {"name": "readTimeMin", "type": "Int"}]`)

### Generation Directive:
Generate each file in full with exact imports and annotations in the strict 6-stage bottom-up order. Do NOT use placeholder comments (e.g., `// TODO: implement`).
```

---

## 2. Dedicated Detail Model Prompt Extension (Pattern 2 - Explicit Opt-In)

When the user prompt explicitly requests a **"dedicated 'detail' model"** (e.g., *"Scaffold a new 'Article' feature with a dedicated 'detail' model with bobkt templates."*), the agent **MUST** activate Pattern 2 (vrickey123 specification) and substitute the following dedicated detail templates in place of the default Pattern 1 templates:

### Pattern 2 Bottom-Up Template Substitution Table:

| Compilation Stage | Pattern 2 Canonical Foo Template | Target Output File | Target Package | Role & Description |
|:---|:---|:---|:---|:---|
| **Stage 2: Feature-API** | `data-model/assets/FooDetailTemplate.md` | `{{$featureNamePascal}}Detail.kt` | `{{$packageRoot}}.api.model` | Dedicated full-content domain entity with polymorphic insets |
| **Stage 2: Feature-API** | `data-model/assets/DetailInsetItemTemplate.md` | `DetailInsetItem.kt` | `{{$packageRoot}}.api.model` | Heterogeneous polymorphic content blocks (Paragraph, Image, Video, Header, Quote) |
| **Stage 2: Feature-API** | `data-repository/assets/FooDetailRepositoryTemplate.md` (Part 1) | `{{$featureNamePascal}}DetailRepository.kt` | `{{$packageRoot}}.api.repository` | Dedicated detail repository interface |
| **Stage 2: Feature-API** | `domain-usecase/assets/GetFooDetailUseCaseTemplate.md` | `Get{{$featureNamePascal}}DetailUseCase.kt` | `{{$packageRoot}}.api.usecase` | Dedicated detail observation use case |
| **Stage 3: Feature-Data** | `core-network/assets/NetworkDetailTemplate.md` | `Network{{$featureNamePascal}}Detail.kt` | `com.example.core.network.model` | Wire model with polymorphic insets |
| **Stage 3: Feature-Data** | `core-database-item-dao/assets/DetailEntityTemplate.md` | `{{$featureNamePascal}}DetailEntity.kt` | `com.example.core.database.entity` | Room table for full detail payload |
| **Stage 3: Feature-Data** | `core-database-item-dao/assets/FooDetailEntityDaoTemplate.md` | `{{$featureNamePascal}}DetailEntityDao.kt` | `com.example.core.database.dao` | Room DAO for detail queries |
| **Stage 3: Feature-Data** | `data-repository/assets/FooDetailRepositoryTemplate.md` (Part 2) | `{{$featureNamePascal}}DetailRepositoryImpl.kt` | `{{$packageRoot}}.data.repository` | L1 StateFlow + L2 Room detail repository implementation |
| **Stage 3: Feature-Data** | `data-repository/assets/FooDetailMapperTemplate.md` | `{{$featureNamePascal}}DetailMapper.kt` | `{{$packageRoot}}.data.mapper` | Network <-> Entity <-> Domain detail mappers |
| **Stage 3: Feature-Data** | `arch-hilt-dependency-injection/assets/FooDetailHiltModuleTemplate.md` | `{{$featureNamePascal}}DetailHiltModule.kt` | `{{$packageRoot}}.data.di` | Hilt `@Binds` module for detail repository |
| **Stage 4: Feature UI** | `ui-viewmodel/assets/FooDetailViewModelTemplate_Pattern2.md` | `{{$featureNamePascal}}DetailViewModel.kt` | `{{$packageRoot}}.ui` | ViewModel exposing `FooDetailPattern2UiState` |
| **Stage 4: Feature UI** | `ui-screen/assets/FooDetailScreenTemplate_Pattern2.md` | `{{$featureNamePascal}}DetailScreen.kt` | `{{$packageRoot}}.ui` | Screen rendering polymorphic insets via `LazyColumn` |

> [!IMPORTANT]
> **Enforcement Rule**: If the prompt does NOT contain `"dedicated 'detail' model"` (or `"dedicated detail model"`), the agent MUST NEVER generate the Pattern 2 files above. It must strictly adhere to the default Pattern 1 substitution table.
