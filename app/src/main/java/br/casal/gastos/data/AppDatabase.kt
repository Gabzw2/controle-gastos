package br.casal.gastos.data

import android.content.Context
import androidx.room.Database
import androidx.room.Room
import androidx.room.RoomDatabase
import androidx.room.TypeConverters
import androidx.room.migration.Migration
import androidx.sqlite.db.SupportSQLiteDatabase

@Database(entities = [TransactionEntity::class], version = 2, exportSchema = true)
@TypeConverters(Converters::class)
abstract class AppDatabase : RoomDatabase() {
    abstract fun transactionDao(): TransactionDao

    companion object {
        /**
         * v1 -> v2: colunas de sincronização incremental e exclusão lógica. Os DEFAULTs batem com
         * @ColumnInfo(defaultValue = "0") da entidade (o Room valida isso). Nada de fallbackToDestructiveMigration:
         * apagaria os dados do casal.
         */
        val MIGRATION_1_2 = object : Migration(1, 2) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL("ALTER TABLE transactions ADD COLUMN updatedAtMillis INTEGER NOT NULL DEFAULT 0")
                db.execSQL("ALTER TABLE transactions ADD COLUMN deleted INTEGER NOT NULL DEFAULT 0")
                db.execSQL("ALTER TABLE transactions ADD COLUMN syncPending INTEGER NOT NULL DEFAULT 0")
                // carimbo inicial = criação; e sobe uma única vez o que já era confirmado (o app antigo regravava tudo)
                db.execSQL("UPDATE transactions SET updatedAtMillis = createdAtMillis")
                db.execSQL("UPDATE transactions SET syncPending = 1 WHERE status = 'CONFIRMED'")
            }
        }

        fun create(context: Context): AppDatabase =
            Room.databaseBuilder(context.applicationContext, AppDatabase::class.java, "gastos.db")
                .addMigrations(MIGRATION_1_2)
                .build()
    }
}
