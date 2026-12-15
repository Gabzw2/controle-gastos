package br.casal.gastos.sync

import android.content.Context
import android.util.Log
import br.casal.gastos.core.TransactionType
import br.casal.gastos.data.TransactionEntity
import br.casal.gastos.data.TransactionRepository
import br.casal.gastos.data.TxSource
import br.casal.gastos.data.TxStatus
import br.casal.gastos.data.UserPrefs
import br.casal.gastos.data.treinador.TreinadorRepository
import com.google.firebase.FirebaseApp
import com.google.firebase.FirebaseNetworkException
import com.google.firebase.Timestamp
import com.google.firebase.auth.FirebaseAuth
import com.google.firebase.firestore.DocumentReference
import com.google.firebase.firestore.DocumentSnapshot
import com.google.firebase.firestore.FieldValue
import com.google.firebase.firestore.FirebaseFirestore
import com.google.firebase.firestore.FirebaseFirestoreException
import com.google.firebase.firestore.ListenerRegistration
import com.google.firebase.firestore.MetadataChanges
import com.google.firebase.firestore.Query
import com.google.firebase.firestore.QuerySnapshot
import com.google.firebase.firestore.SetOptions
import com.google.firebase.firestore.Source
import com.google.firebase.firestore.Transaction
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.CompletableDeferred
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Job
import kotlinx.coroutines.TimeoutCancellationException
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.tasks.await
import kotlinx.coroutines.withTimeout
import java.io.IOException
import java.security.SecureRandom
import java.util.Date
import java.util.concurrent.Executors
import java.util.concurrent.atomic.AtomicBoolean

/** Estouro de tempo de uma operação de rede (separado de CancellationException para não matar corrotinas por engano). */
class SyncTimeoutException : IOException("tempo esgotado")

/**
 * Sincronização do casal pelo Firestore (plano Spark, sem Cloud Functions).
 * - Sobe só o que mudou: cada escrita local marca syncPending no Room; a marca sai quando o set() é confirmado.
 * - Documento do lançamento: id derivado do dedupKey quando existe (a mesma notificação nos dois celulares = 1 doc).
 * - Conflito: vence o updatedAtMillis mais novo; exclusão é lápide (deleted=true), nunca delete físico.
 * - Sem google-services.json o Firebase não é inicializado: [isConfigured] = false e nada aqui toca no Firebase.
 */
class HouseholdSync(
    context: Context,
    private val repository: TransactionRepository,
    private val prefs: UserPrefs,
    private val treinador: TreinadorRepository? = null,
) {
    val isConfigured: Boolean = try {
        FirebaseApp.getApps(context.applicationContext).isNotEmpty()
    } catch (e: Throwable) {
        false
    }

    private val _state = MutableStateFlow(if (isConfigured) SyncState.OK else SyncState.DESLIGADO)

    /** Estado do sincronismo, para os Ajustes. */
    val state: StateFlow<SyncState> = _state.asStateFlow()

    /** Dívidas, metas, limites, contas, desejos e config (households/{casa}/treinador). */
    private val treinadorSync: TreinadorSync? = treinador?.let { TreinadorSync(it, prefs) }

    /**
     * true quando o Firestore negou o treinador: as regras publicadas no console ainda não têm `match /treinador`.
     * Os Ajustes mostram "metas e dívidas ainda não sincronizam: atualize as regras".
     */
    val regrasTreinadorDesatualizadas: StateFlow<Boolean> =
        treinadorSync?.regrasDesatualizadas ?: MutableStateFlow(false).asStateFlow()

    private val lock = Any()
    private var scope: CoroutineScope? = null
    private var listenJob: Job? = null
    private var retryJob: Job? = null
    private var falhasEnvio = 0
    private val flushMutex = Mutex()
    private val random by lazy { SecureRandom() }
    private val snapshotExecutor by lazy { Executors.newSingleThreadExecutor() }

    private val db get() = FirebaseFirestore.getInstance()
    private val auth get() = FirebaseAuth.getInstance()

    /** Idempotente. Guarda o scope para reiniciar a escuta após criar/entrar numa casa. */
    fun start(scope: CoroutineScope) {
        if (!isConfigured) return
        this.scope = scope
        startListening()
    }

    // ---------------------------------------------------------------- casa e convites

    /** Cria a casa (id longo) e um convite. Lança exceção se não conseguir criar a casa (sem rede, regras...). */
    suspend fun createHousehold() {
        check(isConfigured) { "Firebase não configurado" }
        val uid = ensureSignedIn()
        val householdId = Codigos.gerar(Codigos.TAM_CASA, random)
        val ref = db.collection(HOUSEHOLDS).document(householdId)
        val dados = mapOf("members" to listOf(uid), "createdAt" to FieldValue.serverTimestamp())
        // transação = só online; um set() offline ficaria na fila e criaria a casa depois, sem ninguém saber
        comTimeout {
            db.runTransaction(Transaction.Function<Any?> { tr ->
                tr.set(ref, dados)
                null
            }).await()
        }
        prefs.householdCode = householdId
        try {
            generateInvite()
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            Log.w(TAG, "convite inicial não criado: ${e.javaClass.simpleName}")
        }
        repository.markAllConfirmedPending()
        treinador?.markAllPending()
        startListening()
    }

    /** Gera um novo convite (10 caracteres, vale 24 h, uso único) para a casa atual. */
    suspend fun generateInvite(): String {
        check(isConfigured) { "Firebase não configurado" }
        val householdId = prefs.householdCode ?: error("Sem casa")
        val uid = ensureSignedIn()
        var tentativas = 0
        while (true) {
            val codigo = Codigos.gerar(Codigos.TAM_CONVITE, random)
            val expira = System.currentTimeMillis() + Codigos.VALIDADE_CONVITE_MS
            val ref = db.collection(INVITES).document(codigo)
            val dados = mapOf(
                "householdId" to householdId,
                "createdBy" to uid,
                "createdAt" to FieldValue.serverTimestamp(),
                "expiresAt" to Timestamp(Date(expira)),
                "used" to false,
            )
            try {
                comTimeout {
                    db.runTransaction(Transaction.Function<Any?> { tr ->
                        tr.set(ref, dados)
                        null
                    }).await()
                }
                prefs.inviteExpiresAtMillis = expira
                prefs.inviteCode = codigo
                return codigo
            } catch (e: FirebaseFirestoreException) {
                // código já existente (as regras negam sobrescrever): tenta outro
                if (e.code != FirebaseFirestoreException.Code.PERMISSION_DENIED || ++tentativas >= 5) throw e
            }
        }
    }

    /** Entra na casa com um código de convite. Distingue "sem conexão" de "código não encontrado". */
    suspend fun joinHousehold(codigoDigitado: String): JoinResult {
        if (!isConfigured) return JoinResult.DESLIGADO
        val codigo = Codigos.normalizarConvite(codigoDigitado) ?: return JoinResult.CODIGO_INVALIDO
        return try {
            val uid = ensureSignedIn()
            val conviteRef = db.collection(INVITES).document(codigo)
            // Source.SERVER: sem rede falha com UNAVAILABLE em vez de responder "não existe" pelo cache
            val convite = comTimeout { conviteRef.get(Source.SERVER).await() }
            if (!convite.exists()) return JoinResult.NAO_ENCONTRADO
            if (convite.getBoolean("used") == true) return JoinResult.JA_USADO
            val expira = convite.getTimestamp("expiresAt")?.toDate()?.time ?: 0L
            if (Codigos.expirou(expira, System.currentTimeMillis())) return JoinResult.EXPIRADO
            val householdId = convite.getString("householdId") ?: return JoinResult.NAO_ENCONTRADO
            val casaRef = db.collection(HOUSEHOLDS).document(householdId)
            comTimeout {
                db.runTransaction(Transaction.Function<Any?> { tr ->
                    tr.update(casaRef, "members", FieldValue.arrayUnion(uid), "joinInvite", codigo)
                    tr.update(conviteRef, "used", true, "usedBy", uid)
                    null
                }).await()
            }
            prefs.householdCode = householdId
            // os dois celulares podem ter cadastrado a mesma dívida/conta/meta: o treinador pede para conferir
            prefs.conferirRepetidos = true
            repository.markAllConfirmedPending()
            treinador?.markAllPending()
            startListening()
            JoinResult.OK
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            Log.w(TAG, "entrar na casa falhou: ${e.javaClass.simpleName}")
            when {
                semConexao(e) -> JoinResult.SEM_CONEXAO
                e is FirebaseFirestoreException && e.code == FirebaseFirestoreException.Code.PERMISSION_DENIED ->
                    JoinResult.RECUSADO
                else -> JoinResult.ERRO
            }
        }
    }

    /** Sai da casa (só remove a si mesmo). Precisa de internet; os lançamentos locais continuam no celular. */
    suspend fun leaveHousehold(): LeaveResult {
        val householdId = prefs.householdCode ?: return LeaveResult.OK
        if (!isConfigured) return LeaveResult.ERRO
        return try {
            val uid = ensureSignedIn()
            // tenta subir o que ficou pendente antes de largar a casa
            comTimeout { flush() }
            val casaRef = db.collection(HOUSEHOLDS).document(householdId)
            comTimeout {
                db.runTransaction(Transaction.Function<Any?> { tr ->
                    tr.update(casaRef, "members", FieldValue.arrayRemove(uid))
                    null
                }).await()
            }
            pararEscuta()
            prefs.householdCode = null
            _state.value = SyncState.OK
            LeaveResult.OK
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            Log.w(TAG, "sair da casa falhou: ${e.javaClass.simpleName}")
            if (semConexao(e)) LeaveResult.SEM_CONEXAO else LeaveResult.ERRO
        }
    }

    // ---------------------------------------------------------------- envio (só o que mudou)

    /** Pede o envio das mudanças pendentes; não bloqueia quem chamou. */
    fun requestFlush() {
        if (!isConfigured) return
        if (prefs.householdCode == null) return
        val s = scope ?: return
        s.launch {
            try {
                flush()
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                Log.w(TAG, "envio falhou: ${e.javaClass.simpleName}")
            }
        }
    }

    /**
     * Envia as linhas com syncPending e limpa a marca quando o set() é confirmado (await).
     * Em falha de rede/servidor agenda nova tentativa com backoff; negado pelas regras (versão mais velha que a da
     * nuvem, dado fora do esquema) não é repetido em laço: a escuta traz a versão mais nova.
     */
    private suspend fun flush() {
        flushMutex.withLock {
            val casa = prefs.householdCode ?: return@withLock
            try {
                ensureSignedIn()
                for (e in repository.getPendingSync()) {
                    try {
                        docRef(casa, DocIds.transacao(e.id, e.dedupKey)).set(toMap(e), SetOptions.merge()).await()
                        repository.markSynced(e.id, e.updatedAtMillis)
                    } catch (ex: CancellationException) {
                        throw ex
                    } catch (ex: FirebaseFirestoreException) {
                        if (ex.code != FirebaseFirestoreException.Code.PERMISSION_DENIED) throw ex
                        Log.w(TAG, "escrita negada pelas regras: doc ${e.id}")
                    }
                }
                // treinador: rede fora sobe daqui (nova tentativa com backoff); regras antigas só são logadas
                treinadorSync?.flush(db, casa)
                falhasEnvio = 0
            } catch (ex: CancellationException) {
                throw ex
            } catch (ex: Exception) {
                Log.w(TAG, "envio falhou: ${ex.javaClass.simpleName}")
                _state.value = estadoPara(ex)
                agendarNovoEnvio()
            }
        }
    }

    private fun agendarNovoEnvio() {
        val s = scope ?: return
        synchronized(lock) {
            if (retryJob?.isActive == true) return
            val espera = Backoff.atrasoMs(falhasEnvio++)
            retryJob = s.launch {
                delay(espera)
                try {
                    flush()
                } catch (e: CancellationException) {
                    throw e
                } catch (e: Exception) {
                    Log.w(TAG, "novo envio falhou: ${e.javaClass.simpleName}")
                }
            }
        }
    }

    // ---------------------------------------------------------------- escuta

    private fun startListening() {
        if (!isConfigured) return
        val casa = prefs.householdCode ?: return
        val s = this.scope ?: return
        synchronized(lock) {
            listenJob?.cancel()
            listenJob = s.launch { escutar(casa) }
        }
    }

    private fun pararEscuta() {
        synchronized(lock) {
            listenJob?.cancel()
            listenJob = null
            retryJob?.cancel()
            retryJob = null
        }
    }

    /** Mantém a escuta de pé: em qualquer erro remove o listener, espera (backoff até 5 min) e abre de novo. */
    private suspend fun escutar(casa: String) {
        var tentativa = 0
        while (currentCoroutineContext().isActive && prefs.householdCode == casa) {
            var registro: ListenerRegistration? = null
            var registroTreinador: ListenerRegistration? = null
            val falha = CompletableDeferred<Throwable>()
            val saudavel = AtomicBoolean(false)
            val erro: Throwable = try {
                _state.value = SyncState.CONECTANDO
                ensureSignedIn()
                registro = abrirEscuta(casa, falha, saudavel)
                registroTreinador = abrirEscutaTreinador(casa)
                requestFlush()
                falha.await()
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                e
            } finally {
                registro?.remove()
                registroTreinador?.remove()
            }
            Log.w(TAG, "escuta caiu: ${erro.javaClass.simpleName}")
            _state.value = estadoPara(erro)
            if (saudavel.get()) tentativa = 0
            delay(Backoff.atrasoMs(tentativa++))
        }
    }

    /** Falha ao abrir a escuta do treinador não derruba a dos lançamentos. */
    private fun abrirEscutaTreinador(casa: String): ListenerRegistration? =
        try {
            scope?.let { treinadorSync?.abrirEscuta(db, casa, snapshotExecutor, it) }
        } catch (e: Exception) {
            Log.w(TAG, "escuta do treinador não abriu: ${e.javaClass.simpleName}")
            null
        }

    private fun abrirEscuta(
        casa: String,
        falha: CompletableDeferred<Throwable>,
        saudavel: AtomicBoolean,
    ): ListenerRegistration {
        var consulta: Query = db.collection(HOUSEHOLDS).document(casa).collection(TRANSACTIONS)
        val desde = Mescla.inicioConsulta(prefs.syncCursorMillis)
        if (desde > 0L) consulta = consulta.whereGreaterThan("updatedAt", Timestamp(Date(desde)))
        return consulta.addSnapshotListener(snapshotExecutor, MetadataChanges.INCLUDE) { snapshot, error ->
            if (error != null) {
                falha.complete(error)
                return@addSnapshotListener
            }
            if (snapshot == null) return@addSnapshotListener
            try {
                runBlocking { processar(snapshot) }
            } catch (e: Exception) {
                Log.w(TAG, "falha ao processar mudanças: ${e.javaClass.simpleName}")
            }
            if (snapshot.metadata.isFromCache) {
                _state.value = SyncState.SEM_CONEXAO
            } else {
                saudavel.set(true)
                _state.value = SyncState.OK
            }
        }
    }

    private suspend fun processar(snapshot: QuerySnapshot) {
        val anterior = prefs.syncCursorMillis
        var maior = anterior
        var tudoCerto = true
        for (change in snapshot.documentChanges) {
            val doc = change.document
            // escrita local ainda não confirmada: o dado já está no Room
            if (doc.metadata.hasPendingWrites()) continue
            try {
                aplicarRemoto(doc)
                val ts = doc.getTimestamp("updatedAt")?.toDate()?.time
                if (ts != null && ts > maior) maior = ts
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                tudoCerto = false
                Log.w(TAG, "falha ao aplicar doc ${doc.id}: ${e.javaClass.simpleName}")
            }
        }
        // só avança o cursor quando tudo foi aplicado (senão a próxima abertura tenta de novo)
        if (tudoCerto && maior > anterior) prefs.syncCursorMillis = maior
    }

    private suspend fun aplicarRemoto(doc: DocumentSnapshot) {
        val entity = toEntity(doc.getString("id") ?: doc.id, doc)
        if (entity == null) {
            Log.w(TAG, "doc ${doc.id} fora do esquema, ignorado")
            return
        }
        repository.applyRemote(entity)
    }

    // ---------------------------------------------------------------- conversões

    private fun toEntity(id: String, doc: DocumentSnapshot): TransactionEntity? {
        val amount = doc.getLong("amountCents") ?: return null
        val type = enumOrNull<TransactionType>(doc.getString("type")) ?: return null
        val occurred = doc.getLong("occurredAtMillis") ?: return null
        val atualizado = doc.getLong("updatedAtMillis") ?: 0L
        return TransactionEntity(
            id = id,
            amountCents = amount,
            type = type,
            description = doc.getString("description").orEmpty(),
            category = doc.getString("category").orEmpty(),
            person = doc.getString("person").orEmpty(),
            bankName = doc.getString("bankName"),
            source = enumOrNull<TxSource>(doc.getString("source")) ?: TxSource.MANUAL,
            status = TxStatus.CONFIRMED,
            occurredAtMillis = occurred,
            createdAtMillis = doc.getLong("createdAtMillis") ?: occurred,
            dedupKey = doc.getString("dedupKey"),
            note = doc.getString("note"),
            updatedAtMillis = atualizado,
            deleted = doc.getBoolean("deleted") == true,
            syncPending = false,
        )
    }

    /** Textos cortados nos limites das regras (docs/firestore.rules). */
    private fun toMap(e: TransactionEntity): Map<String, Any?> = mapOf(
        "id" to e.id,
        "amountCents" to e.amountCents,
        "type" to e.type.name,
        "description" to e.description.take(MAX_DESCRICAO),
        "category" to e.category.take(MAX_CURTO),
        "person" to e.person.take(MAX_CURTO),
        "bankName" to e.bankName?.take(MAX_CURTO),
        // PRINT sobe como MANUAL: as regras publicadas só aceitam MANUAL, NOTIFICATION e BANK_SYNC
        "source" to (if (e.source == TxSource.PRINT) TxSource.MANUAL else e.source).name,
        "status" to e.status.name,
        "occurredAtMillis" to e.occurredAtMillis,
        "createdAtMillis" to e.createdAtMillis,
        "dedupKey" to e.dedupKey?.take(MAX_DEDUP),
        "note" to e.note?.take(MAX_NOTA),
        "deleted" to e.deleted,
        "updatedAtMillis" to e.updatedAtMillis,
        "updatedAt" to FieldValue.serverTimestamp(),
    )

    private fun docRef(casa: String, docId: String): DocumentReference =
        db.collection(HOUSEHOLDS).document(casa).collection(TRANSACTIONS).document(docId)

    // ---------------------------------------------------------------- utilidades

    private suspend fun ensureSignedIn(): String {
        auth.currentUser?.uid?.let { return it }
        val result = comTimeout { auth.signInAnonymously().await() }
        return result.user?.uid ?: error("Falha na autenticação anônima")
    }

    /** withTimeout lança TimeoutCancellationException (uma CancellationException): troca por IOException comum. */
    private suspend fun <T> comTimeout(bloco: suspend () -> T): T =
        try {
            withTimeout(TIMEOUT_MS) { bloco() }
        } catch (e: TimeoutCancellationException) {
            throw SyncTimeoutException()
        }

    private fun semConexao(e: Throwable): Boolean =
        e is SyncTimeoutException || e is IOException || e is FirebaseNetworkException ||
            (e is FirebaseFirestoreException && e.code == FirebaseFirestoreException.Code.UNAVAILABLE) ||
            (e is FirebaseFirestoreException && e.code == FirebaseFirestoreException.Code.DEADLINE_EXCEEDED)

    private fun estadoPara(e: Throwable): SyncState =
        if (semConexao(e)) SyncState.SEM_CONEXAO else SyncState.ERRO

    private inline fun <reified T : Enum<T>> enumOrNull(name: String?): T? =
        name?.let { n -> enumValues<T>().firstOrNull { it.name == n } }

    private companion object {
        const val TAG = "GastosSync"
        const val HOUSEHOLDS = "households"
        const val TRANSACTIONS = "transactions"
        const val INVITES = "invites"
        const val TIMEOUT_MS = 20_000L
        const val MAX_DESCRICAO = 500
        const val MAX_CURTO = 200
        const val MAX_NOTA = 2000
        const val MAX_DEDUP = 300
    }
}
