package br.casal.gastos.data

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import androidx.room.Upsert
import kotlinx.coroutines.flow.Flow

@Dao
interface TransactionDao {

    /** Intervalo [fromMillis, toMillis). */
    @Query(
        "SELECT * FROM transactions WHERE status = 'CONFIRMED' " +
            "AND occurredAtMillis >= :fromMillis AND occurredAtMillis < :toMillis " +
            "ORDER BY occurredAtMillis DESC"
    )
    fun observeConfirmed(fromMillis: Long, toMillis: Long): Flow<List<TransactionEntity>>

    @Query("SELECT * FROM transactions WHERE status = 'PENDING_REVIEW' ORDER BY occurredAtMillis DESC")
    fun observePending(): Flow<List<TransactionEntity>>

    @Query("SELECT COUNT(*) FROM transactions WHERE status = 'PENDING_REVIEW'")
    fun countPending(): Flow<Int>

    @Query("SELECT * FROM transactions WHERE status = 'CONFIRMED' ORDER BY occurredAtMillis DESC")
    suspend fun getAllConfirmed(): List<TransactionEntity>

    /** Retorna o rowId, ou -1 se já existe (id ou dedupKey duplicados). */
    @Insert(onConflict = OnConflictStrategy.IGNORE)
    suspend fun insertIgnore(entity: TransactionEntity): Long

    @Upsert
    suspend fun upsert(entity: TransactionEntity)

    @Query("SELECT * FROM transactions WHERE id = :id LIMIT 1")
    suspend fun getById(id: String): TransactionEntity?

    @Query("DELETE FROM transactions WHERE id = :id")
    suspend fun deleteById(id: String)
}
