```kotlin
package com.example.core.utils

/**
 * Root marker interface for all typed domain errors across feature and core modules.
 * Every domain-specific error hierarchy ([DataError], [AuthError], etc.) must implement
 * this interface so [Result] can enforce exhaustive compile-time handling.
 */
sealed interface RootError
```
