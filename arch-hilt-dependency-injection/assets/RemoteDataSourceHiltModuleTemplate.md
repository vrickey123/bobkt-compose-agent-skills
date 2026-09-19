```kotlin
package com.example.core.network.di

import com.example.core.network.datasource.RemoteDataSource
import com.example.core.network.datasource.RetrofitRemoteDataSource
import dagger.Binds
import dagger.Module
import dagger.hilt.InstallIn
import dagger.hilt.components.SingletonComponent
import javax.inject.Singleton

/**
 * Hilt module binding [RetrofitRemoteDataSource] implementation
 * to the canonical [RemoteDataSource] interface.
 *
 * Adheres to Dependency Inversion:
 * - Feature repositories consume the abstract [RemoteDataSource] interface.
 * - Hilt injects the concrete [RetrofitRemoteDataSource] at compile time.
 */
@Module
@InstallIn(SingletonComponent::class)
abstract class RemoteDataSourceHiltModule {

    @Binds
    @Singleton
    abstract fun bindRemoteDataSource(
        impl: RetrofitRemoteDataSource
    ): RemoteDataSource
}
```
