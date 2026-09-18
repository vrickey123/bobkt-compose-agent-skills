```kotlin
val imageLoader = ImageLoader.Builder(context)
    .memoryCache { MemoryCache.Builder(context).maxSizePercent(0.125).build() }  // Allocates 1/8th of app heap budget
    .diskCache { DiskCache.Builder().maxSizeBytes(200L * 1024 * 1024).build() }  // 200 MB disk allocation
    .okHttpClient(appOkHttpClient)  // Reuses shared OkHttpClient connection pool and TLS session cache
    .build()
```