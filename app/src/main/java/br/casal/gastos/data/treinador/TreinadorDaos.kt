package br.casal.gastos.data.treinador

import androidx.room.Dao
import androidx.room.Query
import androidx.room.Upsert
import kotlinx.coroutines.flow.Flow

/*
 * Um DAO por tabela sincronizada, no formato do TransactionDao: observeAtivos (sem lápides), getById (com lápides),
 * upsert, getPendingSync, markSynced (só se a linha ainda estiver na versão enviada) e markAllPending (entrar/criar casa).
 */

@Dao
interface DividaDao {
    @Query("SELECT * FROM dividas WHERE deleted = 0")
    fun observeAtivos(): Flow<List<DividaEntity>>

    @Query("SELECT * FROM dividas WHERE id = :id LIMIT 1")
    suspend fun getById(id: String): DividaEntity?

    @Upsert
    suspend fun upsert(entity: DividaEntity)

    @Query("SELECT * FROM dividas WHERE syncPending = 1 ORDER BY updatedAtMillis ASC")
    suspend fun getPendingSync(): List<DividaEntity>

    @Query("UPDATE dividas SET syncPending = 0 WHERE id = :id AND updatedAtMillis = :updatedAtMillis")
    suspend fun markSynced(id: String, updatedAtMillis: Long)

    @Query("UPDATE dividas SET syncPending = 1 WHERE deleted = 0")
    suspend fun markAllPending()
}

@Dao
interface MetaDao {
    @Query("SELECT * FROM metas WHERE deleted = 0")
    fun observeAtivos(): Flow<List<MetaEntity>>

    @Query("SELECT * FROM metas WHERE id = :id LIMIT 1")
    suspend fun getById(id: String): MetaEntity?

    @Upsert
    suspend fun upsert(entity: MetaEntity)

    @Query("SELECT * FROM metas WHERE syncPending = 1 ORDER BY updatedAtMillis ASC")
    suspend fun getPendingSync(): List<MetaEntity>

    @Query("UPDATE metas SET syncPending = 0 WHERE id = :id AND updatedAtMillis = :updatedAtMillis")
    suspend fun markSynced(id: String, updatedAtMillis: Long)

    @Query("UPDATE metas SET syncPending = 1 WHERE deleted = 0")
    suspend fun markAllPending()
}

@Dao
interface MovimentoDao {
    @Query("SELECT * FROM movimentos WHERE deleted = 0")
    fun observeAtivos(): Flow<List<MovimentoEntity>>

    @Query("SELECT * FROM movimentos WHERE id = :id LIMIT 1")
    suspend fun getById(id: String): MovimentoEntity?

    @Upsert
    suspend fun upsert(entity: MovimentoEntity)

    @Query("SELECT * FROM movimentos WHERE syncPending = 1 ORDER BY updatedAtMillis ASC")
    suspend fun getPendingSync(): List<MovimentoEntity>

    @Query("UPDATE movimentos SET syncPending = 0 WHERE id = :id AND updatedAtMillis = :updatedAtMillis")
    suspend fun markSynced(id: String, updatedAtMillis: Long)

    @Query("UPDATE movimentos SET syncPending = 1 WHERE deleted = 0")
    suspend fun markAllPending()

    @Query("SELECT * FROM movimentos WHERE alvoId = :alvoId AND deleted = 0 ORDER BY quandoMillis ASC")
    suspend fun getAtivosDoAlvo(alvoId: String): List<MovimentoEntity>
}

@Dao
interface LimiteDao {
    @Query("SELECT * FROM limites WHERE deleted = 0")
    fun observeAtivos(): Flow<List<LimiteEntity>>

    @Query("SELECT * FROM limites WHERE id = :id LIMIT 1")
    suspend fun getById(id: String): LimiteEntity?

    @Upsert
    suspend fun upsert(entity: LimiteEntity)

    @Query("SELECT * FROM limites WHERE syncPending = 1 ORDER BY updatedAtMillis ASC")
    suspend fun getPendingSync(): List<LimiteEntity>

    @Query("UPDATE limites SET syncPending = 0 WHERE id = :id AND updatedAtMillis = :updatedAtMillis")
    suspend fun markSynced(id: String, updatedAtMillis: Long)

    @Query("UPDATE limites SET syncPending = 1 WHERE deleted = 0")
    suspend fun markAllPending()
}

@Dao
interface ContaFixaDao {
    @Query("SELECT * FROM contas_fixas WHERE deleted = 0")
    fun observeAtivos(): Flow<List<ContaFixaEntity>>

    @Query("SELECT * FROM contas_fixas WHERE deleted = 0")
    suspend fun getAtivos(): List<ContaFixaEntity>

    @Query("SELECT * FROM contas_fixas WHERE id = :id LIMIT 1")
    suspend fun getById(id: String): ContaFixaEntity?

    @Upsert
    suspend fun upsert(entity: ContaFixaEntity)

    @Query("SELECT * FROM contas_fixas WHERE syncPending = 1 ORDER BY updatedAtMillis ASC")
    suspend fun getPendingSync(): List<ContaFixaEntity>

    @Query("UPDATE contas_fixas SET syncPending = 0 WHERE id = :id AND updatedAtMillis = :updatedAtMillis")
    suspend fun markSynced(id: String, updatedAtMillis: Long)

    @Query("UPDATE contas_fixas SET syncPending = 1 WHERE deleted = 0")
    suspend fun markAllPending()
}

@Dao
interface DesejoDao {
    @Query("SELECT * FROM desejos WHERE deleted = 0")
    fun observeAtivos(): Flow<List<DesejoEntity>>

    @Query("SELECT * FROM desejos WHERE id = :id LIMIT 1")
    suspend fun getById(id: String): DesejoEntity?

    @Upsert
    suspend fun upsert(entity: DesejoEntity)

    @Query("SELECT * FROM desejos WHERE syncPending = 1 ORDER BY updatedAtMillis ASC")
    suspend fun getPendingSync(): List<DesejoEntity>

    @Query("UPDATE desejos SET syncPending = 0 WHERE id = :id AND updatedAtMillis = :updatedAtMillis")
    suspend fun markSynced(id: String, updatedAtMillis: Long)

    @Query("UPDATE desejos SET syncPending = 1 WHERE deleted = 0")
    suspend fun markAllPending()
}

@Dao
interface ConfigDao {
    @Query("SELECT * FROM config_casa WHERE deleted = 0")
    fun observeAtivos(): Flow<List<ConfigEntity>>

    @Query("SELECT * FROM config_casa WHERE id = :id LIMIT 1")
    suspend fun getById(id: String): ConfigEntity?

    @Upsert
    suspend fun upsert(entity: ConfigEntity)

    @Query("SELECT * FROM config_casa WHERE syncPending = 1 ORDER BY updatedAtMillis ASC")
    suspend fun getPendingSync(): List<ConfigEntity>

    @Query("UPDATE config_casa SET syncPending = 0 WHERE id = :id AND updatedAtMillis = :updatedAtMillis")
    suspend fun markSynced(id: String, updatedAtMillis: Long)

    @Query("UPDATE config_casa SET syncPending = 1 WHERE deleted = 0")
    suspend fun markAllPending()

    @Query("SELECT * FROM config_casa WHERE deleted = 0")
    suspend fun getAtivos(): List<ConfigEntity>
}

// ---- só no aparelho

@Dao
interface CheckinDao {
    @Query("SELECT * FROM checkins WHERE dia >= :desdeEpochDay ORDER BY dia ASC")
    fun observeDesde(desdeEpochDay: Long): Flow<List<CheckinEntity>>

    @Query("SELECT * FROM checkins WHERE dia = :dia LIMIT 1")
    suspend fun get(dia: Long): CheckinEntity?

    @Upsert
    suspend fun upsert(entity: CheckinEntity)
}

@Dao
interface TxMotivoDao {
    @Query("SELECT * FROM tx_motivos")
    fun observeTodos(): Flow<List<TxMotivoEntity>>

    @Upsert
    suspend fun upsert(entity: TxMotivoEntity)
}

@Dao
interface ConquistaDao {
    @Query("SELECT * FROM conquistas ORDER BY desbloqueadaEmMillis ASC")
    fun observeTodas(): Flow<List<ConquistaEntity>>

    @Query("SELECT codigo FROM conquistas")
    suspend fun codigos(): List<String>

    @Upsert
    suspend fun upsert(entity: ConquistaEntity)

    @Query("UPDATE conquistas SET vista = 1 WHERE vista = 0")
    suspend fun marcarTodasVistas()
}
