package br.casal.gastos.data

import android.util.Log
import br.casal.gastos.core.NotificationDedup
import br.casal.gastos.sync.Mescla
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlin.math.abs

class TransactionRepository(private val dao: TransactionDao) {

    /**
     * Ligado pelo AppContainer ao HouseholdSync (evita dependência circular).
     * Chamado depois de gravar localmente uma mudança que precisa subir (a linha já está marcada como pendente).
     */
    var onChanged: (() -> Unit)? = null

    /** Serializa escritas locais e remotas (ler-comparar-gravar não pode se intercalar). */
    private val escrita = Mutex()

    fun observeConfirmed(fromMillis: Long, toMillis: Long): Flow<List<TransactionEntity>> =
        dao.observeConfirmed(fromMillis, toMillis)

    fun observePending(): Flow<List<TransactionEntity>> = dao.observePending()

    fun observePendingCount(): Flow<Int> = dao.countPending()

    /** Lançamento apagado não aparece. */
    suspend fun getById(id: String): TransactionEntity? = dao.getById(id)?.takeUnless { it.deleted }

    suspend fun addManual(entity: TransactionEntity) {
        escrita.withLock {
            val anterior = dao.getById(entity.id)
            dao.upsert(carimbar(entity.copy(deleted = false), anterior))
        }
        notificar()
    }

    /**
     * false se este aviso já está no banco (dedupKey ou id, inclusive de lançamento apagado; ou gravado pela v26
     * com a chave antiga). Pendentes não sobem para a nuvem.
     */
    suspend fun addFromNotification(entity: TransactionEntity): Boolean {
        val novo = entity.copy(
            updatedAtMillis = System.currentTimeMillis(),
            deleted = false,
            syncPending = entity.status == TxStatus.CONFIRMED,
        )
        val inserido = escrita.withLock { !gravadoPelaV26(novo) && dao.insertIgnore(novo) != -1L }
        if (inserido && novo.syncPending) notificar()
        return inserido
    }

    /** Aviso que continua na bandeja depois da atualização não pode entrar de novo. */
    private suspend fun gravadoPelaV26(novo: TransactionEntity): Boolean {
        val (antiga, postTime) = novo.dedupKey?.let { NotificationDedup.chaveAntiga(it) } ?: return false
        val linha = dao.getByDedupKey(antiga) ?: return false
        return abs(linha.occurredAtMillis - postTime) <= NotificationDedup.MESMO_AVISO_MILLIS
    }

    suspend fun confirm(id: String) {
        val alterou = escrita.withLock {
            val current = dao.getById(id)
            if (current == null || current.deleted) {
                false
            } else {
                dao.upsert(carimbar(current.copy(status = TxStatus.CONFIRMED), current))
                true
            }
        }
        if (alterou) notificar()
    }

    /** false = foi apagado enquanto a pessoa editava (aqui ou no outro celular); nada é gravado. */
    suspend fun update(entity: TransactionEntity): Boolean {
        val gravou = escrita.withLock {
            val anterior = dao.getById(entity.id)
            if (anterior?.deleted == true) {
                false
            } else {
                dao.upsert(carimbar(entity.copy(deleted = false), anterior))
                true
            }
        }
        if (gravou) notificar()
        return gravou
    }

    /**
     * A pessoa disse o nome: os lançamentos gravados com o nome provisório passam para ele. Só chamar SEM casa: com casa,
     * o mesmo nome provisório pode ser do outro celular. Não marca envio: ao entrar numa casa tudo sobe de novo.
     */
    suspend fun trocarPessoa(de: String, para: String) = escrita.withLock { dao.trocarPessoa(de, para) }

    /** Exclusão lógica: a linha vira lápide (deleted=true, pendente) até a nuvem confirmar. */
    suspend fun delete(id: String) {
        val alterou = escrita.withLock {
            val current = dao.getById(id)
            if (current == null || current.deleted) {
                false
            } else {
                dao.upsert(carimbar(current.copy(deleted = true), current))
                true
            }
        }
        if (alterou) notificar()
    }

    /** Desfaz uma exclusão lógica ("Desfazer" do descarte). Reinserir não funcionaria: a lápide ocupa o id e o dedupKey. */
    suspend fun restore(id: String) {
        val alterou = escrita.withLock {
            val current = dao.getById(id)
            if (current == null || !current.deleted) {
                false
            } else {
                dao.upsert(carimbar(current.copy(deleted = false), current))
                true
            }
        }
        if (alterou) notificar()
    }

    /** Todos os não apagados (CONFIRMED e PENDING_REVIEW) em [fromMillis, toMillis). Para o dedup dos prints. */
    suspend fun getAtivosEntre(fromMillis: Long, toMillis: Long): List<TransactionEntity> =
        dao.getAtivosEntre(fromMillis, toMillis)

    /** Gastos grandes do próprio usuário sem motivo (até 3, mais recentes primeiro). */
    fun observeGastosSemMotivo(desdeMillis: Long, minCents: Long, pessoa: String): Flow<List<TransactionEntity>> =
        dao.observeGastosSemMotivo(desdeMillis, minCents, pessoa)

    /** dedupKeys já gravadas que começam com [prefixo] (para dar ordinal novo a um item marcado à mão). */
    suspend fun dedupKeysComPrefixo(prefixo: String): List<String> = dao.dedupKeysComPrefixo(prefixo)

    /** [entraram] gravados de fato; [jaExistiam] pulados porque o dedupKey (ou id) já estava no aparelho. */
    data class ResultadoPrint(val entraram: Int, val jaExistiam: Int)

    /** Grava como CONFIRMED/syncPending=1 com insertIgnore (dedupKey repetido é pulado). */
    suspend fun addFromPrint(entities: List<TransactionEntity>): ResultadoPrint {
        if (entities.isEmpty()) return ResultadoPrint(0, 0)
        val agora = System.currentTimeMillis()
        val entraram = escrita.withLock {
            entities.count { e ->
                val novo = e.copy(
                    status = TxStatus.CONFIRMED,
                    updatedAtMillis = agora,
                    deleted = false,
                    syncPending = true,
                )
                dao.insertIgnore(novo) != -1L
            }
        }
        if (entraram > 0) notificar()
        return ResultadoPrint(entraram, entities.size - entraram)
    }

    // --- usados pelo HouseholdSync (nunca disparam onChanged: evita eco) ---

    suspend fun getAllConfirmed(): List<TransactionEntity> = dao.getAllConfirmed()

    /** Mudanças locais (inclusive lápides) que ainda não foram confirmadas pela nuvem. */
    suspend fun getPendingSync(): List<TransactionEntity> = dao.getPendingSync()

    /** Chamado quando o set() do Firestore foi confirmado para essa versão. */
    suspend fun markSynced(id: String, updatedAtMillis: Long) = dao.markSynced(id, updatedAtMillis)

    /** Ao criar/entrar numa casa: sobe tudo que já está confirmado, uma vez. */
    suspend fun markAllConfirmedPending() {
        escrita.withLock { dao.markAllConfirmedPending() }
        notificar()
    }

    /** Nada mais fica pendente de envio. */
    suspend fun marcarTudoEnviado() = escrita.withLock { dao.marcarTudoEnviado() }

    /**
     * Aplica um documento remoto: vence a edição mais nova (updatedAtMillis), não a ordem de chegada.
     * Casa com a linha local pelo dedupKey (mesma notificação nos dois celulares) ou, sem ele, pelo id;
     * nunca grava o dedupKey como nulo.
     */
    suspend fun applyRemote(remoto: TransactionEntity) {
        escrita.withLock {
            val local = remoto.dedupKey?.let { dao.getByDedupKey(it) } ?: dao.getById(remoto.id)
            val foto = local?.let {
                Mescla.Local(it.updatedAtMillis, aguardandoRevisao = it.status == TxStatus.PENDING_REVIEW)
            }
            if (!Mescla.aplicarRemoto(foto, remoto.updatedAtMillis)) return@withLock
            dao.upsert(remoto.copy(id = local?.id ?: remoto.id, syncPending = false, nomeOriginal = local?.nomeOriginal))
        }
    }

    /** Carimba a versão nova: pendente se confirmado (só confirmados sobem) e nunca com carimbo menor que o anterior. */
    private fun carimbar(entity: TransactionEntity, anterior: TransactionEntity?): TransactionEntity =
        entity.copy(
            updatedAtMillis = Mescla.proximoCarimbo(System.currentTimeMillis(), anterior?.updatedAtMillis ?: 0L),
            syncPending = entity.status == TxStatus.CONFIRMED,
        )

    private fun notificar() {
        try {
            onChanged?.invoke()
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            // sincronização é best-effort; o dado local já foi salvo e a pendência fica marcada
            Log.w(TAG, "falha ao acionar o envio: ${e.javaClass.simpleName}")
        }
    }

    private companion object {
        const val TAG = "GastosRepo"
    }
}
