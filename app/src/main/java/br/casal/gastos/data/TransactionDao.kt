package br.casal.gastos.data

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import androidx.room.Upsert
import kotlinx.coroutines.flow.Flow

@Dao
interface TransactionDao {

    /**
     * Intervalo SEMIABERTO [fromMillis, toMillis): [toMillis] fica de fora. Passe o início do mês seguinte
     * (como o MonthViewModel faz); o último milissegundo do mês entra, e o primeiro do mês seguinte não.
     * Exclui lançamentos apagados (exclusão lógica).
     */
    @Query(
        "SELECT * FROM transactions WHERE status = 'CONFIRMED' AND deleted = 0 " +
            "AND occurredAtMillis >= :fromMillis AND occurredAtMillis < :toMillis " +
            "ORDER BY occurredAtMillis DESC"
    )
    fun observeConfirmed(fromMillis: Long, toMillis: Long): Flow<List<TransactionEntity>>

    @Query("SELECT * FROM transactions WHERE status = 'PENDING_REVIEW' AND deleted = 0 ORDER BY occurredAtMillis DESC")
    fun observePending(): Flow<List<TransactionEntity>>

    @Query("SELECT COUNT(*) FROM transactions WHERE status = 'PENDING_REVIEW' AND deleted = 0")
    fun countPending(): Flow<Int>

    @Query("SELECT * FROM transactions WHERE status = 'CONFIRMED' AND deleted = 0 ORDER BY occurredAtMillis DESC")
    suspend fun getAllConfirmed(): List<TransactionEntity>

    /** Retorna o rowId, ou -1 se já existe (id ou dedupKey duplicados, inclusive de lançamento apagado). */
    @Insert(onConflict = OnConflictStrategy.IGNORE)
    suspend fun insertIgnore(entity: TransactionEntity): Long

    @Upsert
    suspend fun upsert(entity: TransactionEntity)

    /** Inclui apagados (lápides); quem expõe para a interface filtra. */
    @Query("SELECT * FROM transactions WHERE id = :id LIMIT 1")
    suspend fun getById(id: String): TransactionEntity?

    @Query("SELECT * FROM transactions WHERE dedupKey = :dedupKey LIMIT 1")
    suspend fun getByDedupKey(dedupKey: String): TransactionEntity?

    /** dedupKeys (inclusive de lápides) que começam com [prefixo]: ordinais já usados por um lançamento de print. */
    @Query("SELECT dedupKey FROM transactions WHERE dedupKey LIKE :prefixo || '%'")
    suspend fun dedupKeysComPrefixo(prefixo: String): List<String>

    /** Mudanças locais ainda não confirmadas pela nuvem (inclui lápides). */
    @Query("SELECT * FROM transactions WHERE syncPending = 1 ORDER BY updatedAtMillis ASC")
    suspend fun getPendingSync(): List<TransactionEntity>

    /** Limpa a pendência só se a linha ainda estiver na versão enviada (edição nova no meio do envio continua pendente). */
    @Query("UPDATE transactions SET syncPending = 0 WHERE id = :id AND updatedAtMillis = :updatedAtMillis")
    suspend fun markSynced(id: String, updatedAtMillis: Long)

    /** Ao entrar/criar uma casa: sobe tudo que está confirmado, uma única vez. */
    @Query("UPDATE transactions SET syncPending = 1 WHERE status = 'CONFIRMED' AND deleted = 0")
    suspend fun markAllConfirmedPending()

    @Query("UPDATE transactions SET syncPending = 0")
    suspend fun marcarTudoEnviado()

    /** Troca o nome provisório [de] pelo nome da pessoa nos lançamentos já gravados. */
    @Query("UPDATE transactions SET person = :para WHERE person = :de")
    suspend fun trocarPessoa(de: String, para: String)

    /** Todos os não apagados (CONFIRMED e PENDING_REVIEW) em [fromMillis, toMillis). Para o dedup dos prints. */
    @Query(
        "SELECT * FROM transactions WHERE deleted = 0 " +
            "AND occurredAtMillis >= :fromMillis AND occurredAtMillis < :toMillis ORDER BY occurredAtMillis DESC"
    )
    suspend fun getAtivosEntre(fromMillis: Long, toMillis: Long): List<TransactionEntity>

    /** Gastos grandes do próprio usuário ainda sem motivo respondido (pergunta do treinador). */
    @Query(
        "SELECT t.* FROM transactions t LEFT JOIN tx_motivos m ON m.txId = t.id " +
            "WHERE t.status='CONFIRMED' AND t.deleted=0 AND t.type='EXPENSE' AND t.person=:pessoa " +
            "AND t.amountCents>=:minCents AND t.occurredAtMillis>=:desdeMillis AND m.txId IS NULL " +
            "ORDER BY t.occurredAtMillis DESC LIMIT 3"
    )
    fun observeGastosSemMotivo(desdeMillis: Long, minCents: Long, pessoa: String): Flow<List<TransactionEntity>>
}
