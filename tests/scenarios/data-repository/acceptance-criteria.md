# Data Repository Acceptance Criteria

**Domain**: `data-repository`
**Purpose**: Skill testing acceptance criteria for validating offline-first Repository implementations.

---

## 1. Correct Import Patterns

### 1.1 Inversion & Coroutines Imports
#### ✅ CORRECT: Scoping & Flow
```kotlin
import javax.inject.Inject
import javax.inject.Singleton
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.flowOn
import kotlinx.coroutines.CoroutineDispatcher
```

### 1.2 Anti-Patterns (ERRORS)
#### ❌ INCORRECT: Inverted Layer Dependencies
```kotlin
// WRONG - UI layer types leaking into Repository
import androidx.lifecycle.ViewModel
import androidx.compose.runtime.State
```

---

## 2. Construction & Initialization Patterns

### 2.1 ✅ CORRECT: Singleton Injected Implementation
```kotlin
@Singleton
class OfflineFirstFooDetailRepository @Inject constructor(
    private val remoteDataSource: FooDetailRemoteDataSource,
    private val localDao: FooDetailEntityDao,
    private val ioDispatcher: CoroutineDispatcher,
) : FooDetailRepository
```

### 2.2 ❌ INCORRECT: Missing Scoping or Manual Instantiation
```kotlin
// WRONG - Unscoped repository creating DAO internally
class BadRepository {
    val dao = MyDatabase.getInstance().dao()
}
```

---

## 3. Code Generation & Idiomatic Usage Patterns

### 3.1 ✅ CORRECT: Offline-First Flow Observation & Remote Synchronization
```kotlin
override fun observeDetail(id: String): Flow<FooDetail> {
    return localDao.getDetailFlow(id).map { it?.asExternalModel() ?: FooDetail.Empty }
}

override suspend fun refreshDetail(id: String) = withContext(ioDispatcher) {
    val networkDetail = remoteDataSource.fetchDetail(id)
    localDao.upsertDetail(networkDetail.asEntity())
}
```

### 3.2 ❌ INCORRECT: Direct Remote Return Without Local Caching
```kotlin
// WRONG - In offline-first architecture, remote calls must update local DB first
override fun observeDetail(id: String): Flow<FooDetail> = flow {
    emit(remoteDataSource.fetchDetail(id).asExternalModel())
}
```
