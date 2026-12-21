```kotlin
package com.example.fooapp.core.image

import android.content.Context
import coil3.ImageLoader
import coil3.disk.DiskCache
import coil3.disk.directory
import coil3.memory.MemoryCache
import coil3.network.okhttp.OkHttpNetworkFetcherFactory
import okhttp3.OkHttpClient

fun newImageLoader(context: Context, appOkHttpClient: OkHttpClient): ImageLoader {
    val imageLoader = ImageLoader.Builder(context)
        .memoryCache {
            MemoryCache.Builder()
                .maxSizePercent(context, 0.125) // Allocates 1/8th of app heap budget
                .build()
        }
        .diskCache {
            DiskCache.Builder()
                .directory(context.cacheDir.resolve("image_cache"))
                .maxSizeBytes(200L * 1024 * 1024) // 200 MB disk allocation
                .build()
        }
        .components {
            // Reuses shared OkHttpClient connection pool and TLS session cache
            add(OkHttpNetworkFetcherFactory(callFactory = { appOkHttpClient }))
        }
        .build()
    return imageLoader
}
```