package br.casal.gastos.data

import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.flow.Flow

class TransactionRepository(private val dao: TransactionDao) {

    /**
     * Ligado pelo AppContainer ao HouseholdSync (evita dependência circular).
     * Chamado após alterar localmente uma transação CONFIRMED; deleted=true no apagar.
     */
    var onChanged: (suspend (TransactionEntity, deleted: Boolean) -> Unit)? = null

    fun observeConfirmed(fromMillis: Long, toMillis: Long): Flow<List<TransactionEntity>> =
        dao.observeConfirmed(fromMillis, toMillis)

    fun observePending(): Flow<List<TransactionEntity>> = dao.observePending()

    fun observePendingCount(): Flow<Int> = dao.countPending()

    suspend fun getById(id: String): TransactionEntity? = dao.getById(id)

    suspend fun addManual(entity: TransactionEntity) {
        dao.upsert(entity)
        notifyChanged(entity, deleted = false)
    }

    /** false se o dedupKey (ou id) já existe. Pendentes não sobem para a nuvem. */
    suspend fun addFromNotification(entity: TransactionEntity): Boolean =
        dao.insertIgnore(entity) != -1L

    suspend fun confirm(id: String) {
        val current = dao.getById(id) ?: return
        val confirmed = current.copy(status = TxStatus.CONFIRMED)
        dao.upsert(confirmed)
        notifyChanged(confirmed, deleted = false)
    }

    suspend fun update(entity: TransactionEntity) {
        dao.upsert(entity)
        notifyChanged(entity, deleted = false)
    }

    suspend fun delete(id: String) {
        val current = dao.getById(id) ?: return
        dao.deleteById(id)
        notifyChanged(current, deleted = true)
    }

    // --- usados pelo HouseholdSync (nunca disparam onChanged: evita eco) ---

    suspend fun getAllConfirmed(): List<TransactionEntity> = dao.getAllConfirmed()

    suspend fun applyRemote(entity: TransactionEntity) {
        try {
            dao.upsert(entity)
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            // dedupKey já usado por outra linha local (mesma notificação nos dois celulares)
            dao.upsert(entity.copy(dedupKey = null))
        }
    }

    suspend fun applyRemoteDelete(id: String) = dao.deleteById(id)

    private suspend fun notifyChanged(entity: TransactionEntity, deleted: Boolean) {
        if (entity.status != TxStatus.CONFIRMED) return
        try {
            onChanged?.invoke(entity, deleted)
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            // sincronização é best-effort; o dado local já foi salvo
        }
    }
}
