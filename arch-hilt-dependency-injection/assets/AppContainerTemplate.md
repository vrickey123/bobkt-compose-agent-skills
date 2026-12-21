```kotlin
package com.example.fooapp.di

import android.app.Application
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.lifecycle.viewmodel.compose.viewModel
import com.example.fooapp.core.network.client.RemoteDataSource
import com.example.fooapp.core.network.client.RetrofitRemoteDataSource
import okhttp3.OkHttpClient

/**
 * Lightweight manual DI container for single-module apps, live interviews, and
 * take-home challenges without Hilt/KSP setup overhead.
 *
 * Pairs with `core-network/assets/RemoteDataSourceTemplateWithoutHiltDI.md`.
 * Replace with Hilt (`@HiltAndroidApp`, `@Module`, `@Singleton`) when scaling.
 */
interface AppContainer {
    val remoteDataSource: RemoteDataSource
    // Add repositories as you build them:
    // val fooItemsRepository: FooItemsRepository
}

class DefaultAppContainer : AppContainer {
    // Share a single OkHttpClient instance across network clients and Coil image loaders.
    private val okHttpClient: OkHttpClient by lazy {
        RetrofitRemoteDataSource.buildOkHttpClient()
    }

    override val remoteDataSource: RemoteDataSource by lazy {
        RetrofitRemoteDataSource.build(okHttpClient = okHttpClient)
    }

    // override val fooItemsRepository: FooItemsRepository by lazy {
    //     NetworkFirstFooItemsRepository(remoteDataSource = remoteDataSource)
    // }
}

/**
 * Register `android:name=".FooApplication"` under `<application>` in `AndroidManifest.xml`.
 */
class FooApplication : Application() {
    lateinit var container: AppContainer
        private set

    override fun onCreate() {
        super.onCreate()
        container = DefaultAppContainer()
    }
}

/**
 * Instantiates plain ViewModels directly with Lifecycle 2.8+ `viewModel { ... }`
 * (requires `androidx.lifecycle:lifecycle-viewmodel-compose`, no Factory boilerplate).
 */
class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val container = (application as FooApplication).container
        enableEdgeToEdge()
        setContent {
            // AppTheme {
            //     val viewModel = viewModel { FooListViewModel(container.fooItemsRepository) }
            //     FooListRoute(viewModel = viewModel, ...)
            // }
        }
    }
}
```
