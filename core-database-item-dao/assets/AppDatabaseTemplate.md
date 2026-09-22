```kotlin
package com.example.core.database

import androidx.room.Database
import androidx.room.RoomDatabase
import com.example.core.database.dao.FooDetailEntityDao
import com.example.core.database.dao.FooItemEntityDao
import com.example.core.database.dao.ItemRemoteKeyDao
import com.example.core.database.dao.OutboxActionDao
import com.example.core.database.entity.ItemEntity
import com.example.core.database.entity.OutboxActionEntity

@Database(entities = [ItemEntity::class, OutboxActionEntity::class], version = 1, exportSchema = true)
abstract class AppDatabase : RoomDatabase() {
    abstract fun fooItemEntityDao(): FooItemEntityDao
    abstract fun outboxActionDao(): OutboxActionDao
    abstract fun fooDetailEntityDao(): FooDetailEntityDao // Optional: Pattern 2 separate-FooDetailItemsRepository
    abstract fun itemRemoteKeyDao(): ItemRemoteKeyDao // Optional: for FooItemsPagingDataSource
}
```