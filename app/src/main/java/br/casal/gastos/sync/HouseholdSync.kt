package br.casal.gastos.sync

import android.content.Context
import android.util.Log
import br.casal.gastos.core.TransactionType
import br.casal.gastos.core.treinador.NegacaoSync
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
import kotlinx.coroutines.withTimeoutOrNull
import java.io.IOException
import java.security.SecureRandom
import java.util.Date
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.Executors
import java.util.concurrent.atomic.AtomicBoolean

/** Estouro de tempo de uma operação de rede (separado de CancellationException para não matar corrotinas por engano). */
class SyncTimeoutException : IOException("tempo esgotado")

internal const val TIMEOUT_REDE_MS = 20_000L

/** withTimeout lança TimeoutCancellationException (uma CancellationException): troca por IOException comum. */
internal suspend fun <T> comTimeout(bloco: suspend () -> T): T =
    try {
        withTimeout(TIMEOUT_REDE_MS) { bloco() }
    } catch (e: TimeoutCancellationException) {
        throw SyncTimeoutException()
    }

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

    private val _pendentes = MutableStateFlow(0)

    /** Itens deste celular que ainda não chegaram à nuvem. */
    val pendentes: StateFlow<Int> = _pendentes.asStateFlow()

    /** Lançamentos que a nuvem recusou nesta execução (continuam pendentes). */
    private val idsRecusados: MutableSet<String> = ConcurrentHashMap.newKeySet<String>()
    private val _recusados = MutableStateFlow(0)
    val recusados: StateFlow<Int> = _recusados.asStateFlow()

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
    suspend fun createHousehold(enviarHistorico: Boolean) {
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
        adotarCasa(householdId, enviarHistorico)
        try {
            generateInvite()
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            Log.w(TAG, "convite inicial não criado: ${e.javaClass.simpleName}")
        }
    }

    /** Há algo neste celular que poderia ir para uma casa nova? */
    suspend fun temHistorico(): Boolean =
        repository.getAllConfirmed().isNotEmpty() || treinador?.temDados() == true

    /**
     * Passa a sincronizar com [householdId]. Sem [enviarHistorico], o que já existe fica só no aparelho (nada é
     * apagado): as pendências saem ANTES de salvar a casa, para nenhum envio em paralelo levá-las.
     */
    private suspend fun adotarCasa(householdId: String, enviarHistorico: Boolean) {
        pararEscuta()
        flushMutex.withLock {
            if (!enviarHistorico) {
                repository.marcarTudoEnviado()
                treinador?.marcarTudoEnviado()
            }
            limparRecusados()
            prefs.householdCode = householdId
        }
        if (enviarHistorico) {
            repository.markAllConfirmedPending()
            treinador?.markAllPending()
        }
        _state.value = SyncState.CONECTANDO
        startListening()
        atualizarPendentes()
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
    suspend fun joinHousehold(codigoDigitado: String, enviarHistorico: Boolean): JoinResult {
        if (!isConfigured) return JoinResult.DESLIGADO
        val codigo = Codigos.normalizarConvite(codigoDigitado) ?: return JoinResult.CODIGO_INVALIDO
        return try {
            val uid = ensureSignedIn()
            val conviteRef = db.collection(INVITES).document(codigo)
            // Source.SERVER: sem rede falha com UNAVAILABLE em vez de responder "não existe" pelo cache
            val convite = comTimeout { conviteRef.get(Source.SERVER).await() }
            if (!convite.exists()) return JoinResult.NAO_ENCONTRADO
            val householdId = convite.getString("householdId") ?: return JoinResult.NAO_ENCONTRADO
            val usado = convite.getBoolean("used") == true
            // tentativa anterior que caiu no meio: o servidor já me pôs na casa, falta só salvar aqui
            if (!Casa.jaEntrei(usado && convite.getString("usedBy") == uid, confirmarFiliacao(householdId))) {
                if (usado) return JoinResult.JA_USADO
                val expira = convite.getTimestamp("expiresAt")?.toDate()?.time ?: 0L
                if (Codigos.expirou(expira, System.currentTimeMillis())) return JoinResult.EXPIRADO
                val casaRef = db.collection(HOUSEHOLDS).document(householdId)
                try {
                    comTimeout {
                        db.runTransaction(Transaction.Function<Any?> { tr ->
                            tr.update(casaRef, "members", FieldValue.arrayUnion(uid), "joinInvite", codigo)
                            tr.update(conviteRef, "used", true, "usedBy", uid)
                            null
                        }).await()
                    }
                } catch (e: CancellationException) {
                    throw e
                } catch (e: Exception) {
                    // a transação pode ter sido gravada mesmo sem a resposta chegar
                    if (confirmarFiliacao(householdId) != Filiacao.MEMBRO) throw e
                }
            }
            // os dois celulares podem ter cadastrado a mesma dívida/conta/meta: o treinador pede para conferir
            prefs.conferirRepetidos = true
            adotarCasa(householdId, enviarHistorico)
            JoinResult.OK
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            Log.w(TAG, "entrar na casa falhou: ${e.javaClass.simpleName}")
            when {
                semConexao(e) -> JoinResult.SEM_CONEXAO
                negado(e) -> JoinResult.RECUSADO
                else -> JoinResult.ERRO
            }
        }
    }

    /** Sai da casa (só remove a si mesmo). Precisa de internet; os lançamentos locais continuam no celular. */
    suspend fun leaveHousehold(): LeaveResult {
        val householdId = prefs.householdCode ?: return LeaveResult.OK
        if (!isConfigured) return LeaveResult.ERRO
        // o servidor já disse que não sou da casa: a saída local não pode depender dele
        if (_state.value == SyncState.FORA_DA_CASA) {
            try {
                removerMeuCelular(householdId)
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                Log.w(TAG, "saída no servidor não feita: ${e.javaClass.simpleName}")
            }
            concluirSaida()
            return LeaveResult.OK
        }
        return try {
            // tenta subir o que ficou pendente antes de largar a casa
            comTimeout { flush() }
            revogarConvite()
            removerMeuCelular(householdId)
            concluirSaida()
            LeaveResult.OK
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            Log.w(TAG, "sair da casa falhou: ${e.javaClass.simpleName}")
            if ((semConexao(e) || negado(e)) && confirmarFiliacao(householdId) == Filiacao.FORA) {
                concluirSaida()
                LeaveResult.OK
            } else if (semConexao(e)) {
                LeaveResult.SEM_CONEXAO
            } else {
                LeaveResult.ERRO
            }
        }
    }

    private suspend fun removerMeuCelular(householdId: String) {
        val uid = ensureSignedIn()
        val casaRef = db.collection(HOUSEHOLDS).document(householdId)
        comTimeout {
            db.runTransaction(Transaction.Function<Any?> { tr ->
                tr.update(casaRef, "members", FieldValue.arrayRemove(uid))
                null
            }).await()
        }
    }

    private fun concluirSaida() {
        pararEscuta()
        prefs.householdCode = null
        limparRecusados()
        _pendentes.value = 0
        _state.value = SyncState.OK
    }

    /** Apaga o convite guardado neste celular (transação: offline não fica na fila). Falha não impede nada. */
    private suspend fun revogarConvite() {
        val codigo = prefs.inviteCode ?: return
        try {
            val ref = db.collection(INVITES).document(codigo)
            comTimeout {
                db.runTransaction(Transaction.Function<Any?> { tr ->
                    tr.delete(ref)
                    null
                }).await()
            }
            prefs.inviteCode = null
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            Log.w(TAG, "convite não revogado: ${e.javaClass.simpleName}")
        }
    }

    // ---------------------------------------------------------------- trocar o outro celular

    /** Quantos celulares estão na casa; null = não deu para saber. */
    suspend fun celularesNaCasa(): Int? {
        val casa = prefs.householdCode ?: return null
        if (!isConfigured) return null
        return try {
            lerMembros(casa)?.size
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            null
        }
    }

    /** Tira o outro celular da casa (trocado, perdido ou reinstalado) e gera um convite para o novo. */
    suspend fun removeOtherPhone(): RemoveResult {
        val householdId = prefs.householdCode ?: return RemoveResult.ERRO
        if (!isConfigured) return RemoveResult.ERRO
        return try {
            val uid = ensureSignedIn()
            val outros = lerMembros(householdId).orEmpty().filter { it != uid }
            if (outros.isEmpty()) return RemoveResult.SEM_OUTRO
            revogarConvite()
            val casaRef = db.collection(HOUSEHOLDS).document(householdId)
            comTimeout {
                db.runTransaction(Transaction.Function<Any?> { tr ->
                    tr.update(casaRef, "members", FieldValue.arrayRemove(outros.first()))
                    null
                }).await()
            }
            try {
                generateInvite()
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                Log.w(TAG, "convite novo não criado: ${e.javaClass.simpleName}")
            }
            RemoveResult.OK
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            Log.w(TAG, "remover o outro celular falhou: ${e.javaClass.simpleName}")
            when {
                semConexao(e) -> RemoveResult.SEM_CONEXAO
                negado(e) -> RemoveResult.RECUSADO
                else -> RemoveResult.ERRO
            }
        }
    }

    private suspend fun lerMembros(casa: String): List<String>? {
        val doc = comTimeout { db.collection(HOUSEHOLDS).document(casa).get(Source.SERVER).await() }
        return (doc.get("members") as? List<*>)?.filterIsInstance<String>()
    }

    /** Pergunta ao servidor se este celular ainda é da casa. */
    private suspend fun confirmarFiliacao(casa: String): Filiacao =
        try {
            val uid = ensureSignedIn()
            Casa.filiacao(negado = false, membros = lerMembros(casa), uid = uid)
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            if (negado(e)) Filiacao.FORA else Filiacao.DESCONHECIDA
        }

    // ---------------------------------------------------------------- envio (só o que mudou)

    /** Pede o envio das mudanças pendentes; não bloqueia quem chamou. */
    fun requestFlush() {
        if (!isConfigured) return
        if (prefs.householdCode == null) return
        val s = scope ?: return
        s.launch {
            try {
                atualizarPendentes()
                flush()
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                Log.w(TAG, "envio falhou: ${e.javaClass.simpleName}")
            }
        }
    }

    /**
     * Envia as linhas com syncPending e limpa a marca quando o set() é confirmado (await, no máximo 20 s: sem rede a
     * escrita fica na fila do Firestore e a nova tentativa repete o mesmo conteúdo).
     * Em falha de rede/servidor agenda nova tentativa com backoff; negado pelas regras não é repetido em laço.
     */
    private suspend fun flush() {
        flushMutex.withLock {
            val casa = prefs.householdCode ?: return@withLock
            try {
                ensureSignedIn()
                var enviou = false
                for (e in repository.getPendingSync()) {
                    if (prefs.householdCode != casa) return@withLock
                    val ref = docRef(casa, DocIds.transacao(e.id, e.dedupKey))
                    try {
                        comTimeout { ref.set(toMap(e), SetOptions.merge()).await() }
                        repository.markSynced(e.id, e.updatedAtMillis)
                        marcarRecusa(e.id, false)
                        enviou = true
                    } catch (ex: CancellationException) {
                        throw ex
                    } catch (ex: FirebaseFirestoreException) {
                        if (!negado(ex)) throw ex
                        if (!resolverNegada(casa, ref, e)) return@withLock
                    }
                }
                // treinador: rede fora sobe daqui (nova tentativa com backoff); regras antigas só são logadas
                treinadorSync?.flush(db, casa)
                falhasEnvio = 0
                if (enviou && (_state.value == SyncState.ERRO || _state.value == SyncState.SEM_CONEXAO)) {
                    _state.value = SyncState.OK
                }
            } catch (ex: CancellationException) {
                throw ex
            } catch (ex: Exception) {
                Log.w(TAG, "envio falhou: ${ex.javaClass.simpleName}")
                if (prefs.householdCode == casa && _state.value != SyncState.FORA_DA_CASA) {
                    _state.value = estadoPara(ex)
                    agendarNovoEnvio()
                }
            } finally {
                atualizarPendentes()
            }
        }
    }

    /**
     * Lançamento negado: relê o doc. Nuvem mais nova = aplica a dela; senão fica pendente e conta como recusado.
     * false = nem a leitura passa (fora da casa ou regras erradas): parar o envio.
     */
    private suspend fun resolverNegada(casa: String, ref: DocumentReference, local: TransactionEntity): Boolean {
        val remoto = try {
            comTimeout { ref.get(Source.SERVER).await() }
        } catch (ex: CancellationException) {
            throw ex
        } catch (ex: FirebaseFirestoreException) {
            if (!negado(ex)) throw ex
            if (confirmarFiliacao(casa) == Filiacao.FORA) {
                _state.value = SyncState.FORA_DA_CASA
            } else {
                marcarRecusa(local.id, true)
            }
            return false
        }
        val versao = remoto.getLong("updatedAtMillis")
        val daNuvem = if (NegacaoSync.versaoVelha(remoto.exists(), versao, local.updatedAtMillis)) {
            toEntity(remoto.getString("id") ?: remoto.id, remoto)
        } else {
            null
        }
        if (daNuvem != null) {
            repository.applyRemote(daNuvem)
            repository.markSynced(local.id, local.updatedAtMillis)
            marcarRecusa(local.id, false)
        } else {
            Log.w(TAG, "escrita negada pelas regras: doc ${local.id}")
            marcarRecusa(local.id, true)
        }
        return true
    }

    private fun marcarRecusa(id: String, recusado: Boolean) {
        if (recusado) idsRecusados.add(id) else idsRecusados.remove(id)
        _recusados.value = idsRecusados.size
    }

    private fun limparRecusados() {
        idsRecusados.clear()
        _recusados.value = 0
    }

    private suspend fun atualizarPendentes() {
        _pendentes.value = if (prefs.householdCode == null) {
            0
        } else {
            repository.getPendingSync().size + (treinador?.getPendingSync()?.size ?: 0)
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
            // null = só reabrir com o cursor novo
            val erro: Throwable? = try {
                if (_state.value != SyncState.FORA_DA_CASA) _state.value = SyncState.CONECTANDO
                ensureSignedIn()
                val desde = Mescla.inicioConsulta(prefs.syncCursorMillis)
                val desdeTreinador = Mescla.inicioConsulta(prefs.syncCursorTreinadorMillis)
                registro = abrirEscuta(casa, falha, saudavel)
                registroTreinador = abrirEscutaTreinador(casa)
                requestFlush()
                aguardarQuedaOuReabertura(falha, desde, desdeTreinador)
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                e
            } finally {
                registro?.remove()
                registroTreinador?.remove()
            }
            if (erro == null) continue
            Log.w(TAG, "escuta caiu: ${erro.javaClass.simpleName}")
            val filiacao = if (negado(erro)) confirmarFiliacao(casa) else Filiacao.DESCONHECIDA
            _state.value = Casa.estadoAposQueda(_state.value, filiacao, semConexao(erro))
            if (saudavel.get()) tentativa = 0
            delay(Backoff.atrasoMs(tentativa++))
        }
    }

    /**
     * Espera a escuta cair (devolve o erro). No máximo uma vez por dia, se o cursor andou, devolve null para reabrir:
     * assim um processo longo não relê, a cada reconexão, uma janela que só cresce.
     */
    private suspend fun aguardarQuedaOuReabertura(
        falha: CompletableDeferred<Throwable>,
        desde: Long,
        desdeTreinador: Long,
    ): Throwable? {
        while (true) {
            val erro = withTimeoutOrNull(Mescla.REABRIR_ESCUTA_MS) { falha.await() }
            if (erro != null) return erro
            if (Mescla.deveReabrir(desde, prefs.syncCursorMillis) ||
                Mescla.deveReabrir(desdeTreinador, prefs.syncCursorTreinadorMillis)
            ) return null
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
        // um doc que falhou segura o cursor até a escuta ser reaberta, senão a reabertura o pularia
        val houveFalha = AtomicBoolean(false)
        return consulta.addSnapshotListener(snapshotExecutor, MetadataChanges.INCLUDE) { snapshot, error ->
            if (error != null) {
                falha.complete(error)
                return@addSnapshotListener
            }
            if (snapshot == null) return@addSnapshotListener
            try {
                runBlocking { processar(casa, snapshot, houveFalha) }
            } catch (e: Exception) {
                Log.w(TAG, "falha ao processar mudanças: ${e.javaClass.simpleName}")
            }
            if (prefs.householdCode != casa) return@addSnapshotListener
            if (snapshot.metadata.isFromCache) {
                if (_state.value != SyncState.FORA_DA_CASA) _state.value = SyncState.SEM_CONEXAO
            } else {
                saudavel.set(true)
                _state.value = SyncState.OK
            }
        }
    }

    private suspend fun processar(casa: String, snapshot: QuerySnapshot, houveFalha: AtomicBoolean) {
        // troca de casa no meio: nada da antiga pode entrar nem mexer no cursor da nova
        if (prefs.householdCode != casa) return
        val anterior = prefs.syncCursorMillis
        var maior = anterior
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
                houveFalha.set(true)
                Log.w(TAG, "falha ao aplicar doc ${doc.id}: ${e.javaClass.simpleName}")
            }
        }
        // só avança o cursor quando tudo foi aplicado (senão a próxima abertura tenta de novo)
        if (!houveFalha.get() && maior > anterior && prefs.householdCode == casa) prefs.syncCursorMillis = maior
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

    private fun negado(e: Throwable): Boolean =
        e is FirebaseFirestoreException && e.code == FirebaseFirestoreException.Code.PERMISSION_DENIED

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
        const val MAX_DESCRICAO = 500
        const val MAX_CURTO = 200
        const val MAX_NOTA = 2000
        const val MAX_DEDUP = 300
    }
}
