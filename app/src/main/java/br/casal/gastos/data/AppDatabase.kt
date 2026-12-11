package br.casal.gastos.data

import android.content.Context
import androidx.room.Database
import androidx.room.Room
import androidx.room.RoomDatabase
import androidx.room.TypeConverters
import androidx.room.migration.Migration
import androidx.sqlite.db.SupportSQLiteDatabase

@Database(entities = [TransactionEntity::class, NameAliasEntity::class], version = 2, exportSchema = true)
@TypeConverters(Converters::class)
abstract class AppDatabase : RoomDatabase() {
    abstract fun transactionDao(): TransactionDao
    abstract fun nameAliasDao(): NameAliasDao

    companion object {
        val MIGRATION_1_2 = object : Migration(1, 2) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL("ALTER TABLE `transactions` ADD COLUMN `rawName` TEXT")
                db.execSQL("ALTER TABLE `transactions` ADD COLUMN `needsName` INTEGER NOT NULL DEFAULT 0")
                db.execSQL(
                    "CREATE TABLE IF NOT EXISTS `name_aliases` (" +
                        "`key` TEXT NOT NULL, `rawName` TEXT NOT NULL, `displayName` TEXT NOT NULL, " +
                        "`category` TEXT NOT NULL, `type` TEXT, `updatedAtMillis` INTEGER NOT NULL, " +
                        "PRIMARY KEY(`key`))"
                )
            }
        }

        fun create(context: Context): AppDatabase =
            Room.databaseBuilder(context.applicationContext, AppDatabase::class.java, "gastos.db")
                .addMigrations(MIGRATION_1_2)
                .build()
    }
}
