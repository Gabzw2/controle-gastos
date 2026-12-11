package br.casal.gastos.data

import androidx.room.Dao
import androidx.room.Query
import androidx.room.Upsert
import kotlinx.coroutines.flow.Flow

@Dao
interface NameAliasDao {
    @Query("SELECT * FROM name_aliases WHERE `key` = :key LIMIT 1")
    suspend fun getByKey(key: String): NameAliasEntity?

    @Upsert
    suspend fun upsert(entity: NameAliasEntity)

    @Query("SELECT * FROM name_aliases ORDER BY displayName COLLATE NOCASE")
    fun observeAll(): Flow<List<NameAliasEntity>>
}
