```
project-root/
├── build.gradle.kts                                    # Root plugin declarations (apply false)
├── settings.gradle.kts                                 # Single Gradle module: include(":app") only
├── gradle/
│   └── libs.versions.toml                              # Centralized Version Catalog
└── app/                                                # Single Android :app module (arch-multi-module-project-structure as packages)
    ├── build.gradle.kts                                # Consolidated Compose, Hilt, Room, Retrofit, WorkManager, Coil dependencies
    └── src/main/kotlin/com/example/fooapp/
        ├── ui/                                         # App root UI (mirrors :app/ui)
        │   ├── MainActivity                            # Single Activity app entry point that hosts App Composable
        │   ├── MainApplication                         # @HiltAndroidApp Application entry point
        │   ├── App                                     # Root Composable that hosts the AppScaffold
        │   └── AppScaffold                             # Material3 Composable Root for App Bar, Bottom Nav, Nav Drawer, etc
        ├── navigation/                                 # App root navigation (mirrors :app/navigation)
        │   ├── AppNavHost
        │   ├── FooListNavGraph
        │   └── FooDetailNavGraph
        ├── di/                                         # App root DI (mirrors :app/di)
        │   └── AppHiltModule
        ├── feature/                                    # Feature packages (mirrors :feature:* triads)
        │   ├── foo_list/                               # Mirrors :feature:foo-list, :feature:foo-list-data, :feature:foo-list-api
        │   │   ├── ui/                                 # UI + ViewModels (imports api & core.ui; NEVER imports data)
        │   │   │   ├── FooListRoute                    # Stateful Route Composable
        │   │   │   ├── FooListScreen                   # Stateless Screen Composable
        │   │   │   ├── FooListViewModel                # Screen ViewModel
        │   │   │   ├── FooListItemCard                 # List Item Card component
        │   │   │   └── FooListUiState                  # UI state wrapper for FooList feature
        │   │   ├── data/                               # Data implementation + Hilt wiring (imports api & core.*)
        │   │   │   ├── repository/
        │   │   │   │   ├── OfflineFirstFooItemsRepository  # Implementation
        │   │   │   │   └── FooItemRemoteMediator       # Paging 3 cursor pagination mediator
        │   │   │   ├── di/
        │   │   │   │   └── FooListHiltModule           # Hilt dependency injection & lifecycle scope
        │   │   │   └── mapper/
        │   │   │       └── FooItemMapper               # Extension functions mapping NetworkItem/ItemEntity to FooItem
        │   │   └── api/                                # Pure Kotlin domain contracts (ZERO android.*, Compose, Room, or Retrofit imports)
        │   │       ├── model/
        │   │       │   ├── FooItem                     # FooItem domain model
        │   │       │   ├── FooCounters                 # FooCounters value object
        │   │       │   ├── FooActions                  # FooActions value object
        │   │       │   └── FooActionKind               # FooActionKind enum
        │   │       ├── repository/
        │   │       │   └── FooItemsRepository          # Interface (pure Kotlin)
        │   │       └── usecase/
        │   │           ├── ObserveFooItemsUseCase      # Reactive list observer UseCase (pure Kotlin)
        │   │           ├── RefreshFooItemsUseCase      # Refresh UseCase (pure Kotlin)
        │   │           └── PerformFooActionUseCase     # Public domain use case (pure Kotlin)
        │   └── foo_detail/                             # Mirrors :feature:foo-detail, :feature:foo-detail-data, :feature:foo-detail-api
        │       ├── ui/                                 # UI + ViewModels (imports feature.foo_detail.api; NEVER imports data)
        │       │   ├── FooDetailRoute                  # Stateful Route Composable
        │       │   ├── FooDetailScreen                 # Stateless Screen Composable
        │       │   ├── FooDetailViewModel              # Detail ViewModel (backed by FooDetailRepository)
        │       │   └── FooDetailUiState                # UI state wrapper for FooDetail feature
        │       ├── data/                               # Data implementation + Hilt wiring
        │       │   ├── repository/
        │       │   │   └── OfflineFirstFooDetailRepository # Implementation
        │       │   ├── di/
        │       │   │   └── FooDetailHiltModule         # Hilt dependency injection & lifecycle scope
        │       │   └── mapper/
        │       │       └── FooDetailMapper             # Extension functions mapping NetworkDetail/DetailEntity to FooDetail
        │       └── api/                                # Pure Kotlin domain contracts (ZERO android.* imports)
        │           ├── model/
        │           │   ├── FooDetail                   # Full content payload domain model
        │           │   └── DetailInsetItem             # Polymorphic rich content insets (ParagraphInset, ImageInset, VideoInset)
        │           ├── repository/
        │           │   └── FooDetailRepository         # Interface (pure Kotlin)
        │           └── usecase/
        │               ├── ObserveFooDetailUseCase     # Reactive detail observer UseCase (pure Kotlin)
        │               └── RefreshFooDetailUseCase     # Refresh detail UseCase (pure Kotlin)
        └── core/                                       # Core/Common platform packages (mirrors :core:* leaf modules; ZERO feature.* imports)
            ├── concurrency/                            # Mirrors :core:concurrency
            │   └── di/
            │       └── CoroutinesHiltModule            # Qualified CoroutineDispatcher providers (@IoDispatcher, @DefaultDispatcher, @ApplicationScope)
            ├── outbox/                                 # Mirrors :core:outbox-dispatcher
            │   ├── OutboxDispatcher                    # Public kick() API to trigger background processing
            │   ├── data/
            │   │   ├── OutboxAction                    # Domain model for user actions
            │   │   └── ActionState                     # Enum for action state (PENDING, SENT, FAILED)
            │   ├── worker/
            │   │   └── SyncWorker                      # WorkManager background orchestration worker
            │   └── di/
            │       └── OutboxHiltModule                # Hilt dependency injection module
            ├── network/                                # Mirrors :core:network (OkHttp + Retrofit)
            │   ├── model/                              # Network wire models
            │   │   ├── NetworkItem                     # Network wire model for Item metadata summary
            │   │   ├── NetworkItemsPage                # Network wire model for page of Items and cursor
            │   │   ├── NetworkDetail                   # Network wire model for Detail full content payload
            │   │   ├── NetworkDetailInset              # Network wire model for polymorphic detail insets
            │   │   ├── NetworkOutboxActionRequest      # Network wire model for OutboxAction request
            │   │   └── NetworkOutboxActionResponse     # Network wire model for OutboxAction response
            │   ├── client/
            │   │   ├── OkHttpClient                    # OkHttp client instance
            │   │   ├── RemoteDataSource                # Interface (pure Kotlin)
            │   │   └── RetrofitAppApi                  # Implementation
            │   └── di/
            │       └── NetworkHiltModule               # Hilt dependency injection & lifecycle scope
            ├── database/                               # Mirrors :core:database (Room, AppDatabase, DAOs)
            │   ├── AppDatabase                         # Room Database used by whole app
            │   ├── entity/
            │   │   ├── FooItemEntity                   # Room table for item metadata summaries
            │   │   ├── DetailEntity                    # Room table for detail full content payloads
            │   │   ├── DetailInsetEntity               # Room table for polymorphic detail content insets
            │   │   ├── ItemRemoteKeyEntity             # Room table for pagination keys
            │   │   └── OutboxActionEntity              # Room table for persistent outbox actions
            │   ├── dao/
            │   │   ├── FooItemEntityDao                # DAO to access FooItemEntity
            │   │   ├── FooDetailEntityDao              # DAO to access DetailEntity
            │   │   ├── ItemRemoteKeyDao                # DAO to access ItemRemoteKeyEntity
            │   │   └── OutboxActionDao                 # DAO for FIFO queue ordering and idempotent deletions
            │   └── di/
            │       ├── DaosModule
            │       └── DatabaseHiltModule
            ├── image/                                  # Mirrors :core:image (Coil ImageLoader & AsyncImage)
            ├── ui/                                     # Mirrors :core:ui (Shared component library for Compose UI Components)
            ├── design_system/                          # Mirrors :core:design-system (Compose theme + design tokens)
            └── utils/                                  # Mirrors :core:utils (RootError, DataError, Result, extensions)
```
